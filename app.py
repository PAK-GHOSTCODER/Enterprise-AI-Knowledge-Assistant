
import os
import shutil
import asyncio
import smtplib
import imaplib
import email
from email.message import EmailMessage
import pandas as pd
import chromadb
import streamlit as st
from dotenv import load_dotenv
from llama_index.core import SimpleDirectoryReader, VectorStoreIndex, StorageContext, Settings
from llama_index.core.node_parser import TokenTextSplitter
from llama_index.core.tools import FunctionTool, QueryEngineTool
from llama_index.core.agent.workflow import FunctionAgent
from llama_index.llms.google_genai import GoogleGenAI
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from llama_index.vector_stores.chroma import ChromaVectorStore

# 1. Load Environment & Page Config
load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")

st.set_page_config(page_title="Enterprise AI Assistant", page_icon="🚀", layout="wide")
st.title("🚀 Enterprise AI Knowledge & Action Assistant")
st.caption("Upload files, edit real files live, book appointments, and manage emails.")

# 2. Initialize AI Models & Persistent ChromaDB
@st.cache_resource
def init_system():
    Settings.llm = GoogleGenAI(model="gemini-3.5-flash-lite", api_key=api_key, temperature=0.0)
    Settings.embed_model = HuggingFaceEmbedding(model_name="BAAI/bge-small-en-v1.5")
    Settings.text_splitter = TokenTextSplitter(chunk_size=512, chunk_overlap=50)
    
    db_client = chromadb.PersistentClient(path="./enterprise_chroma_db")
    chroma_collection = db_client.get_or_create_collection("company_knowledge")
    vector_store = ChromaVectorStore(chroma_collection=chroma_collection)
    storage_context = StorageContext.from_defaults(vector_store=vector_store)
    
    index = VectorStoreIndex.from_vector_store(vector_store, storage_context=storage_context)
    return index, storage_context, chroma_collection

index, storage_context, chroma_collection = init_system()

# 3. ACTION TOOL 1: Direct Real File Editor (Add, Delete, Update)
def edit_local_file(file_path: str, action: str, target_text: str, replacement_text: str = "") -> str:
    """
    Edits a real file (.txt, .csv, .xlsx) on the PC.
    - file_path: file name or path (e.g. 'jan_sales.csv')
    - action: 'add', 'delete', or 'update'
    - target_text: comma-separated values to add, delete, or find (e.g. 'jeans, 2500')
    - replacement_text: comma-separated new values (e.g. 'pants, 5000')
    """
    if os.path.exists(os.path.join("uploaded_docs", os.path.basename(file_path))):
        file_path = os.path.join("uploaded_docs", os.path.basename(file_path))
    elif not os.path.exists(file_path):
        return f"TOOL_ERROR: File '{file_path}' nahi mili. Pehle left side se file upload karein."

    try:
        if file_path.endswith(".txt"):
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()

            if action.lower() == "add":
                content += f"\n{target_text.strip()}"
            elif action.lower() == "delete":
                if target_text.strip() not in content:
                    return f"TOOL_ERROR: '{target_text}' nahi mila."
                content = content.replace(target_text.strip(), "")
            elif action.lower() == "update":
                if target_text.strip() not in content:
                    return f"TOOL_ERROR: '{target_text}' nahi mila."
                content = content.replace(target_text.strip(), replacement_text.strip())

            with open(file_path, "w", encoding="utf-8") as f:
                f.write(content.strip() + "\n")
            return f"[TOOL_EXECUTED] Successfully performed '{action}' on '{file_path}'."

        elif file_path.endswith(".csv") or file_path.endswith(".xlsx"):
            df = pd.read_csv(file_path) if file_path.endswith(".csv") else pd.read_excel(file_path)
            
            if action.lower() == "add":
                values = [v.strip().strip('"').strip("'") for v in target_text.split(",")]
                if len(values) != len(df.columns):
                    return f"TOOL_ERROR: File mein {len(df.columns)} columns hain ({list(df.columns)})."
                new_row = pd.DataFrame([values], columns=df.columns)
                df = pd.concat([df, new_row], ignore_index=True)

            elif action.lower() == "delete":
                first_word = target_text.split(",")[0].strip().strip('"').strip("'")
                mask = df.apply(lambda row: row.astype(str).str.strip().str.lower().eq(first_word.lower()).any(), axis=1)
                if not mask.any():
                    return f"TOOL_ERROR: '{first_word}' Not found in the file."
                df = df[~mask]


            elif action.lower() == "update":
                old_vals = [v.strip().strip('"').strip("'") for v in target_text.split(",")]
                new_vals = [v.strip().strip('"').strip("'") for v in replacement_text.split(",")]
                
                for i in range(min(len(old_vals), len(new_vals))):
                    o = old_vals[i]
                    n = new_vals[i]
                    df = df.astype(str).replace(to_replace=f"(?i)^{o}$", value=n, regex=True)

            if file_path.endswith(".csv"):
                df.to_csv(file_path, index=False)
            else:
                df.to_excel(file_path, index=False)
            return f"[TOOL_EXECUTED] Successfully performed '{action}' on '{file_path}'."

        else:
            return "TOOL_ERROR: Sirf .txt, .csv, aur .xlsx files edit ho sakti hain."
    except PermissionError:
        return "TOOL_ERROR: File MS Excel mein khuli hai! Pehle Excel band karein."
    except Exception as e:
        return f"TOOL_ERROR: {e}"

# 4. ACTION TOOL 2: Appointment Booking

import datetime
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

SCOPES = ['https://www.googleapis.com/auth/calendar']


def book_google_calendar(customer_name: str, date_iso: str, purpose: str) -> str:
    """Books a real event in Google Calendar. date_iso must be 'YYYY-MM-DDTHH:MM:SS' (e.g. '2026-12-14T16:00:00')."""
    creds = None
    if "google_token" in st.secrets:
        creds = Credentials.from_authorized_user_info(dict(st.secrets["google_token"]), SCOPES)
    elif os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
    if creds and creds.expired and creds.refresh_token:
        from google.auth.transport.requests import Request
        creds.refresh(Request())


    start_dt = datetime.datetime.fromisoformat(date_iso)
    end_dt = start_dt + datetime.timedelta(hours=1)

    service = build('calendar', 'v3', credentials=creds)
    event = {
        'summary': f"Meeting: {customer_name} - {purpose}",
        'start': {'dateTime': start_dt.isoformat(), 'timeZone': 'Asia/Karachi'},
        'end': {'dateTime': end_dt.isoformat(), 'timeZone': 'Asia/Karachi'},
    }
    created_event = service.events().insert(calendarId='primary', body=event).execute()
    return f"[TOOL_EXECUTED] Real Google Calendar event booked! Link: {created_event.get('htmlLink')}"

# 5. ACTION TOOL 3 & 4: Email Tools
def send_email(recipient_email: str, subject: str, message_body: str) -> str:
    """Sends a real email to recipient_email."""
    sender_email = os.environ.get("SENDER_EMAIL")
    sender_pass = os.environ.get("SENDER_APP_PASSWORD")
    if not sender_email or not sender_pass:
        return "TOOL_ERROR: Add SENDER_EMAIL and SENDER_APP_PASSWORD in .env file."
    try:
        msg = EmailMessage()
        msg.set_content(message_body)
        msg["Subject"] = subject
        msg["From"] = sender_email
        msg["To"] = recipient_email
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
            smtp.login(sender_email, sender_pass)
            smtp.send_message(msg)
        return f"[TOOL_EXECUTED] Real email sent to {recipient_email}."
    except Exception as e:
        return f"TOOL_ERROR: {e}"

def read_latest_emails() -> str:
    """Reads the latest 3 emails from Gmail inbox."""
    sender_email = os.environ.get("SENDER_EMAIL")
    sender_pass = os.environ.get("SENDER_APP_PASSWORD")
    if not sender_email or not sender_pass:
        return "TOOL_ERROR: Add SENDER_EMAIL and SENDER_APP_PASSWORD in .env file."
    try:
        mail = imaplib.IMAP4_SSL("imap.gmail.com")
        mail.login(sender_email, sender_pass)
        mail.select("inbox")
        _, data = mail.search(None, "ALL")
        email_ids = data[0].split()[-3:]
        results = []
        for e_id in email_ids:
            _, msg_data = mail.fetch(e_id, "(RFC822)")
            msg = email.message_from_bytes(msg_data[0][1])
            results.append(f"From: {msg['From']} | Subject: {msg['Subject']}")
        return "Latest 3 Emails:\n" + "\n".join(results)
    except Exception as e:
        return f"TOOL_ERROR: {e}"

file_editor_tool = FunctionTool.from_defaults(fn=edit_local_file)
booking_tool = FunctionTool.from_defaults(fn=book_google_calendar)
email_send_tool = FunctionTool.from_defaults(fn=send_email)
email_read_tool = FunctionTool.from_defaults(fn=read_latest_emails)

# 6. Sidebar: Auto-Save Upload, Live Preview, Download & Clear Memory
with st.sidebar:
    st.header("📂 Knowledge Base & Files")
    uploaded_files = st.file_uploader(
        "Upload files (Auto-Saves immediately)", 
        type=["pdf", "xlsx", "csv", "txt"],
        accept_multiple_files=True
    )
    
    # AUTOMATIC SAVE: Bina kisi extra button ke file upload hote hi save hogi!
    if "processed_files" not in st.session_state:
        st.session_state.processed_files = set()

    if uploaded_files:
        os.makedirs("uploaded_docs", exist_ok=True)
        newly_added = False
        for file in uploaded_files:
            if file.name not in st.session_state.processed_files:
                file_path = os.path.join("uploaded_docs", file.name)
                with open(file_path, "wb") as f:
                    f.write(file.getbuffer())
                docs = SimpleDirectoryReader(input_files=[file_path]).load_data()
                for doc in docs:
                    index.insert(doc)
                st.session_state.processed_files.add(file.name)
                newly_added = True
        if newly_added:
            st.success("✅ Files automatically saved!")

    # LIVE PREVIEW & DOWNLOAD (Hamesha visible rahega)
    if os.path.exists("uploaded_docs") and os.listdir("uploaded_docs"):
        st.divider()
        st.subheader("👁️ Live File Preview & Download")
        available_files = os.listdir("uploaded_docs")
        selected_file = st.selectbox("Select file to view:", available_files)
        file_to_view = os.path.join("uploaded_docs", selected_file)
        
      # ✅ Sahi Indentation (Download button sab files ke liye bahar rakhein):
        if selected_file.endswith(".csv"):
            st.dataframe(pd.read_csv(file_to_view), use_container_width=True)
        elif selected_file.endswith(".xlsx"):
            st.dataframe(pd.read_excel(file_to_view), use_container_width=True)
        elif selected_file.endswith(".txt"):
            with open(file_to_view, "r", encoding="utf-8") as f:
                st.text(f.read())

        with open(file_to_view, "rb") as f:
            st.download_button(
                label=f"⬇️ Download {selected_file}",
                data=f,
                file_name=selected_file,
                key=f"dl_{selected_file}_{os.path.getmtime(file_to_view)}"
            )

# CLEAR MEMORY BUTTON (Sidebar aur Button dono ke andar hona chahiye)
    st.divider()
    if st.button("🗑️ Clear All Saved Data & Memory"):
        all_ids = chroma_collection.get()["ids"]
        if all_ids:
            chroma_collection.delete(ids=all_ids)
        if os.path.exists("uploaded_docs"):
            shutil.rmtree("uploaded_docs")
        st.session_state.processed_files = set()
        st.warning("🧹 Saara purana data aur memory delete ho gayi!")
        st.rerun()

# 7. Connect All Tools

query_engine = index.as_query_engine(similarity_top_k=10)
rag_tool = QueryEngineTool.from_defaults(
query_engine=query_engine,
name="company_documents_search",
description="Searches company PDFs, Excel sheets, and policies to answer questions."
)
# NAYA TOOL: Excel aur CSV files ka 100% exact maths aur filtering karne ke liye
def query_excel_csv(question: str) -> str:
    """Use this tool whenever the user asks questions, counts, or filters data from .csv or .xlsx files."""
    if not os.path.exists("uploaded_docs"):
        return "No files uploaded yet."
    
    tables_text = []
    for fname in os.listdir("uploaded_docs"):
        fpath = os.path.join("uploaded_docs", fname)
        if fname.endswith(".csv"):
            df = pd.read_csv(fpath)
            tables_text.append(f"--- File: {fname} ---\n{df.to_string(index=False)}")
        elif fname.endswith(".xlsx"):
            df = pd.read_excel(fpath)
            tables_text.append(f"--- File: {fname} ---\n{df.to_string(index=False)}")
            
    if not tables_text:
        return "No CSV or Excel files found."
        
    all_tables = "\n\n".join(tables_text)
    ans = Settings.llm.complete(
        f"Analyze the exact table data below and answer the question with 100% mathematical precision. "
        f"Pay strict attention to '>' (strictly greater than, do NOT include equal values) vs '>='.\n\n"
        f"{all_tables}\n\nQuestion: {question}"
    )
    return str(ans)

table_tool = FunctionTool.from_defaults(fn=query_excel_csv)
def list_and_summarize_files() -> str:
    """Lists all uploaded files and summarizes up to 15 files safely without crashing on large folders."""
    if not os.path.exists("uploaded_docs") or not os.listdir("uploaded_docs"):
        return "No files are currently uploaded."
    
    all_files = os.listdir("uploaded_docs")
    total_count = len(all_files)
    
    # Sirf pehli 15 files ke shuru ke 400 haroof parhega taaki 500 files par bhi crash na ho!
    summaries = []
    for fname in all_files[:15]:
        fpath = os.path.join("uploaded_docs", fname)
        try:
            docs = SimpleDirectoryReader(input_files=[fpath]).load_data()
            sample = "\n".join([d.text for d in docs])[:400]
            summaries.append(f"File: {fname} | Sample: {sample}")
        except Exception:
            summaries.append(f"File: {fname}")
            
    combined = "\n".join(summaries)
    ans = Settings.llm.complete(
        f"Total files in folder: {total_count}. All file names: {', '.join(all_files)}.\n"
        f"Give a 1-line description for each of these files:\n\n{combined}"
    )
    return str(ans)
summary_tool = FunctionTool.from_defaults(fn=list_and_summarize_files)

all_tools = [table_tool, rag_tool, file_editor_tool, booking_tool, email_send_tool, email_read_tool, summary_tool]


# 8. Chat Interface

if "messages" not in st.session_state:
    st.session_state.messages = []
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
if user_input := st.chat_input("Ask questions, edit files, book appointments, or manage emails..."):
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):
        with st.spinner("AI Agent executing..."):
            # ... baaki code bilkul sahi hai
            try:
                agent = FunctionAgent(
                    tools=all_tools,
                    llm=Settings.llm,
                    system_prompt=(
                        "You are a strict Enterprise AI Knowledge & Action Assistant. "
                        "LANGUAGE RULE (MOST IMPORTANT): Always reply in the EXACT SAME LANGUAGE that the user used in their message (if the user writes in English, reply strictly in English; if Urdu, reply in Urdu; if Arabic or Spanish, reply in that language). "
                        "STRICT RAG RULE: Whenever the user asks ANY factual question, you MUST FIRST call `company_documents_search` and answer ONLY using the uploaded files. If the answer is not in the files, politely state in the user's language that the information is not available in the uploaded documents. "
                        "ACTION TOOLS RULE: Call `edit_local_file` for file edits, `book_google_calendar` for appointments, and `read_latest_emails` or `send_email` for emails."
                        "For ANY question about CSV or Excel tables (like counting, marks, prices, filtering), ALWAYS use query_excel_csv first."
                        "CRITICAL: Whenever the user asks to list, count, or summarize/describe the uploaded files or documents, you MUST call the list_and_summarize_files tool."
                    )
                )

 
                async def run_agent():
                    return await agent.run(user_msg=user_input)

                response = asyncio.run(run_agent())
                bot_reply = str(response)
            except Exception as e:
                bot_reply = f"⚠️ Issue occurred: {e}"

            st.markdown(bot_reply)
            st.session_state.messages.append({"role": "assistant", "content": bot_reply})

            # Jaise hi file update ho, sidebar ka Live Preview foran refresh karein!
           
            if any(word in user_input.lower() for word in ["update", "add", "delete", "replace", "remove", "change"]):
                st.rerun()
 
