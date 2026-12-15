# import os
# import time
# import requests
# from dotenv import load_dotenv
# from llama_index.llms.google_genai import GoogleGenAI

# load_dotenv()
# llm = GoogleGenAI(model="gemini-3.5-flash-lite", api_key=os.environ.get("GEMINI_API_KEY"))

# ID_INSTANCE = os.environ.get("GREEN_ID_INSTANCE")
# API_TOKEN = os.environ.get("GREEN_API_TOKEN")
# # Green-API dashboard mein jo apiUrl dikhe wahi host rakhein (e.g. https://7107.api.green-api.com ya https://api.green-api.com)
# API_HOST = "https://7107.api.green-api.com"
# BASE_URL = f"{API_HOST}/waInstance{ID_INSTANCE}"

# print("🚀 WhatsApp AI Bot Live! Doosre number se message bhejo...")

# while True:
#     try:
#         resp = requests.get(f"{BASE_URL}/receiveNotification/{API_TOKEN}", timeout=25)
#         if resp.status_code != 200:
#             print(f"⚠️ HTTP {resp.status_code}: {resp.text[:120]}")
#             time.sleep(3)
#             continue

#         raw_text = resp.text.strip() if resp.text else ""
#         if not raw_text:
#             time.sleep(1)
#             continue

#         data = resp.json()
#         if isinstance(data, dict) and "receiptId" in data:
#             receipt_id = data["receiptId"]
#             body = data.get("body", {})

#             if body.get("typeWebhook") == "incomingMessageReceived":
#                 sender = body.get("senderData", {}).get("chatId")
#                 msg_data = body.get("messageData", {})
#                 user_msg = (
#                     msg_data.get("textMessageData", {}).get("textMessage")
#                     or msg_data.get("extendedTextMessageData", {}).get("text")
#                     or ""
#                 )

#                 if sender and user_msg:
#                     print(f"📩 Message aaya ({sender}): {user_msg}")
#                     ai_reply = str(llm.complete(user_msg)).strip()

#                     send_res = requests.post(
#                         f"{BASE_URL}/sendMessage/{API_TOKEN}",
#                         json={"chatId": sender, "message": ai_reply},
#                         timeout=15
#                     )
#                     print(f"📤 Reply bheja ({send_res.status_code}): {ai_reply}")

#             requests.delete(f"{BASE_URL}/deleteNotification/{API_TOKEN}/{receipt_id}", timeout=15)

#     except requests.exceptions.ReadTimeout:
#         continue
#     except Exception as e:
#         print(f"❌ Error: {e}")
#         time.sleep(2)










import os
import time
import requests
import pandas as pd
import chromadb
from dotenv import load_dotenv
from llama_index.core import VectorStoreIndex, StorageContext, Settings
from llama_index.core.tools import FunctionTool
from llama_index.llms.google_genai import GoogleGenAI
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from llama_index.vector_stores.chroma import ChromaVectorStore

load_dotenv()

# 1. AI Models & Aapka Purana Permanent Database (ChromaDB) Connect Karna
Settings.llm = GoogleGenAI(model="gemini-3.5-flash-lite", api_key=os.environ.get("GEMINI_API_KEY"), temperature=0.0)
Settings.embed_model = HuggingFaceEmbedding(model_name="BAAI/bge-small-en-v1.5")

db_client = chromadb.PersistentClient(path="./enterprise_chroma_db")
chroma_collection = db_client.get_or_create_collection("company_knowledge")
vector_store = ChromaVectorStore(chroma_collection=chroma_collection)
storage_context = StorageContext.from_defaults(vector_store=vector_store)
index = VectorStoreIndex.from_vector_store(vector_store, storage_context=storage_context)
retriever = index.as_retriever(similarity_top_k=3)

# Apni Green-API IDs yahan likhi rehne dein

ID_INSTANCE = os.environ.get("GREEN_ID_INSTANCE")
API_TOKEN = os.environ.get("GREEN_API_TOKEN")

# Green-API dashboard mein jo apiUrl dikhe wahi host rakhein (e.g. https://7107.api.green-api.com ya https://api.green-api.com)
API_HOST = "https://7107.api.green-api.com"
BASE_URL = f"{API_HOST}/waInstance{ID_INSTANCE}"

# 2. TOOL 1: Company Documents Search + Source Citations (Saboot ke sath)
def search_company_knowledge(question: str) -> str:
    """Searches company PDFs/Excel files and returns the answer with exact source file citations."""
    nodes = retriever.retrieve(question)
    if not nodes:
        return "No relevant documents found in the database."
    
    context = "\n".join([n.text for n in nodes])
    # File ka naam aur page number nikalna
    sources = set()
    for n in nodes:
        file_name = n.metadata.get("file_name", "Company Document")
        page = n.metadata.get("page_label", "")
        sources.add(f"{file_name} (Page {page})" if page else file_name)
        
    ans = Settings.llm.complete(
        f"Answer this question strictly using the context below:\nContext: {context}\nQuestion: {question}"
    )
    citation_text = ", ".join(sources)
    return f"{str(ans)}\n\n📄 *Source:* {citation_text}"

# 3. TOOL 2: Automatic Lead Capture (Customer ka data Excel mein save karna)
def save_customer_lead(customer_name: str, phone_number: str, interest: str) -> str:
    """Saves a potential customer's name, phone_number, and interest into leads.csv."""
    file_name = "leads.csv"
    new_lead = pd.DataFrame([{
        "Customer Name": customer_name,
        "WhatsApp Number": phone_number,
        "Interested In": interest
    }])
    if os.path.exists(file_name):
        df = pd.concat([pd.read_csv(file_name), new_lead], ignore_index=True)
    else:
        df = new_lead
    df.to_csv(file_name, index=False)
    return f"Lead saved! Thank you {customer_name}, our team will contact you shortly."

rag_citation_tool = FunctionTool.from_defaults(fn=search_company_knowledge)
lead_capture_tool = FunctionTool.from_defaults(fn=save_customer_lead)
whatsapp_tools = [rag_citation_tool, lead_capture_tool]

print("🚀 Smart WhatsApp Business Bot Live Hai! (With Citations & Lead Capture)...")

# 4. Live WhatsApp Loop
while True:
    try:
        res = requests.get(f"{BASE_URL}/receiveNotification/{API_TOKEN}", timeout=10).json()
        if res and "receiptId" in res:
            receipt_id = res["receiptId"]
            body = res.get("body", {})
            
            if body.get("typeWebhook") == "incomingMessageReceived":
                sender = body["senderData"]["chatId"]
                sender_phone = sender.replace("@c.us", "") # Customer ka asli number
                user_msg = body["messageData"].get("textMessageData", {}).get("textMessage", "")
                
                if user_msg:
                    print(f"📩 WhatsApp ({sender_phone}): {user_msg}")
                    
                    prompt_with_context = (
                        f"Customer WhatsApp Number: {sender_phone}\n"
                        f"Customer Message: {user_msg}\n"
                        "Instructions: If they ask about company info/prices, use search_company_knowledge and politely ask for their name to save their inquiry. "
                        "If they provide their name or want to buy/book, call save_customer_lead."
                    )
                    
                    try:
                        response = Settings.llm.predict_and_call(
                            tools=whatsapp_tools,
                            user_msg=prompt_with_context
                        )
                        ai_reply = str(response)
                    except Exception:
                        # Agar aam 'Hi/Salam' ho toh pyar se sales assistant ban kar jawab de
                        ai_reply = str(Settings.llm.complete(
                            f"You are a polite AI business assistant on WhatsApp. Customer said: '{user_msg}'. Reply warmly and ask how you can help."
                        ))
                    
                    requests.post(
                        f"{BASE_URL}/sendMessage/{API_TOKEN}",
                        json={"chatId": sender, "message": ai_reply}
                    )
                    print(f"✅ Jawab bhej diya:\n{ai_reply}\n" + "-"*40)
            
            requests.delete(f"{BASE_URL}/deleteNotification/{API_TOKEN}/{receipt_id}")
    except Exception:
        time.sleep(2)
