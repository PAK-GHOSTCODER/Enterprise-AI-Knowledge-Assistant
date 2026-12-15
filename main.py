# import os
# from google import genai
# from dotenv import load_dotenv

# # .env file se key load karna
# load_dotenv()

# # Google Gemini ka Client banana
# client = genai.Client()

# # Sawaal poochna
# response = client.models.generate_content(
#     model="gemini-3.7-flash", 
#     contents='''python full course in one week. ''')


# if response.candidates:
#     print("\n🤖 AI Ka Jawab:\n", response.candidates[0].content.parts[0].text)
# else:
#     print("\n🤖 AI Ka Jawab:\n", response.text)


# import os

# from google import genai

# from dotenv import load_dotenv
# load_dotenv()
# client=genai.Client()

# system_prompt="give answer in in sentence"

# prompt="pak vs srilanka 2026 cricket shedule"

# response=client.models.generate_content(
#     model="gemini-3.6-flash",  
#     contents={system_prompt, prompt}
# )

# print("ans of ai:\n",response.text)


# import pandas as pd  # Pandas ko short naam 'pd' se import kiya

# # df= pd.read_csv("students.csv")
# # print(df)
# # 1. CORE PYTHON: Humne aam Dictionary banayi
# raw_data = {
#     "Naam": ["Ahmad", "Ali", "Zain"],
#     "Age": [20, 22, 19],
#     "City": ["Lahore", "Karachi", "Islamabad"]
# }

# #2. PANDAS KA JADOO: Dictionary ko ek saaf table (DataFrame) mein badal diya
# df = pd.DataFrame(raw_data)

# #3. Screen par table print karna
# print("Hamari Pehli Pandas Table:")
# print(df)




# import pandas as pd

# toota ={
#     "language":["python","SQL"],
#     "role": ["proffesional programmer","LLM engineer"],
#     "salary":[30000, 50000]   
# }

# af=pd.DataFrame(toota)
# print(af)
 


# import os
# import pandas as pd
# from google import genai
# from dotenv import load_dotenv

#load_dotenv()
# client = genai.Client()

# #  STEP 1: DOCUMENT READING (CSV file read karna)
# df = pd.read_csv("students.csv")
# csv_text_data = df.to_string() 

# # STEP 3: OUTPUT PARSING WITH CORRECT COLUMNS (Age ki jagah Marks)
# prompt = f"""
# Niche diye gaye students ke data ko dekho aur har student ke naam ke sath unke marks ka
# ek saaf JSON format banao. Format aisa hona chahiye: {{"student_name": "marks"}}
# Data:
# {csv_text_data}
# """

# response = client.models.generate_content(
#     model="gemini-3.6-flash", 
#     contents=prompt,
#     config={
#         "response_mime_type": "application/json",
#         "temperature": 0.0
#     }
# )

# print("\n🤖 AI Ka Clean JSON Jawab:")
# print(response.text)
 

# import os 
# import pandas as pd
# from google import genai 
# from dotenv import load_dotenv

# load_dotenv()

# client=genai.Client()


# af=pd.read_csv("students.csv")
# student_csv=af.to_string()


# prompt=f'''see the following student data ,
# according to the marks select the top 3 students ,
# and give their names in json format like this {{"student_name":"marks"}}
# data:
# {student_csv}
# '''

# response=client.models.generate_content(
#     model="gemini-3.6-flash",
#     contents=prompt,
#     config={
#         "response_mime_type":"application/json",
#         "temperature":0.0
#     }
# )
# print("\n🤖 AI Clean JSON Answer:")
# print(response.text)




# import os
# from google import genai
# from dotenv import load_dotenv
# import pandas as pd

# load_dotenv()
# client=genai.Client()

# df=pd.read_csv("students.csv")
# csv_text_data = df.to_string() 

# user_input=input("Enter your question:")

# prompt = f"""
# You are given the following student data:

# {csv_text_data}

# Answer the user's question using only the data provided above.

# User question:
# {user_input}
# """

# response = client.models.generate_content(
#     model="gemini-3.6-flash",
#     contents=prompt,
#     config={
#         "response_mime_type": "application/json",
#         "temperature": 0.0
#     }
# )
# print("/n AI clean Answer:")
# print(response.text) 
              


















# from langchain_core.prompts import PromptTemplate

# string1= "Describe about {city} top 10 facts?"

# prompts_template=PromptTemplate(
#     input_variables=["city"],
#     template=string1
# )
# string2=prompts_template.format(city="lahore")
# print(string2)




# import os
# from dotenv import load_dotenv
# from langchain_core.prompts import PromptTemplate
# from langchain_google_genai import ChatGoogleGenerativeAI


# load_dotenv()

# LLM=ChatGoogleGenerativeAI(model="gemini-3.6-flash")

# prompts=PromptTemplate.from_template("Describe about {country} top 10 facts?")

# chain=prompts|LLM 

# ans=chain.invoke({"country":"Pakistan"})
# # print(ans.content)
# print(ans.content[0]["text"])






# import os
# from dotenv import load_dotenv
# from langchain_google_genai import ChatGoogleGenerativeAI
# from langchain_core.chat_history import InMemoryChatMessageHistory
# from langchain_core.messages import HumanMessage, AIMessage

# load_dotenv()
# LLM = ChatGoogleGenerativeAI(model="gemini-3.6-flash")

# # 1. Bilkul simple memory register (Locker)
# memory = InMemoryChatMessageHistory()

# # --- CHAT 1: AI ko naam batana ---
# print("User: Hi, my name is Ahmad")
# memory.add_user_message("Hi, my name is Ahmad") # Memory mein sawal save kiya

# # AI ko poori history (jo abhi tak memory mein hai) pass kar di
# response1 = LLM.invoke(memory.messages) 
# memory.add_ai_message(response1.content) # AI ka jawab memory mein save kiya


# # --- CHAT 2: AI se naam poochna ---
# print("\nUser: Whats my name?")
# memory.add_user_message("Whats my name?") # Naya sawal memory mein daala

# # AI ko dobara poori history di (ab isme pehle wale messages bhi shamil hain!)
# response2 = LLM.invoke(memory.messages) 
# memory.add_ai_message(response2.content)

# print("\n🤖 AI Clean Answer:")
# print(response2.content)





# import os
# from dotenv import load_dotenv
# from langchain_google_genai import ChatGoogleGenerativeAI
# from langchain_core.tools import tool
# # 🌟 NAYA TAREEQA: Naye LangChain mein ab sirf create_agent use hota hai
# from langchain.agents import create_agent 
# import wikipedia

# # 1. Environment aur LLM Setup
# load_dotenv()
# LLM = ChatGoogleGenerativeAI(model="gemini-3.6-flash", temperature=0.9)

# # 2. Wikipedia Tool Definition
# @tool
# def wikipedia_search_tool(query: str) -> str:
#     """Wikipedia par search karne ke liye yeh tool use karein."""
#     try:
#         return wikipedia.summary(query, sentences=10)
#     except Exception:
#         return "Mujhe wikipedia se jawab nahi mila."

# tools = [wikipedia_search_tool]

# # 3. Agent Create Karna (Ab yahan na prompt chahiye, na executor!)
# # Yeh background mein khud sab manage karega
# agent = create_agent(model=LLM, tools=tools)

# # 4. Sawal Run Karna
# Q = "pakistan main kitne percent log hain jo LLM( AIchat bot selling)  pr kam karte hain or in percentage or ma rare  hun jo main LLM(in intermediate)karha hun tou main rare hon kya and yar agr pori world ka dekho to kitni percentage hai iski( LLM)?"
# print(f"User ka Sawal: {Q}\n")

# # Naye agent ko messages ki format mein input dena hota hai
# response = agent.invoke({
#     "messages": [
#         {"role": "system", "content": "Aap aik madadgaar AI assistant hain. Short english mein jawab dein."},
#         {"role": "user", "content": Q}
#     ]
# })

# raw_content = response["messages"][-1].content

# # Agar jawab list ki shakal mein hai, toh pehla element uthao
# if isinstance(raw_content, list) and len(raw_content) > 0:
#     asli_jawab = raw_content[0].get('text', raw_content)
# else:
#     asli_jawab = raw_content

# print("\n🤖 AI Agent Ka Final Jawab:\n", asli_jawab)





# import os
# from dotenv import load_dotenv
# from llama_index.core import SimpleDirectoryReader, VectorStoreIndex
# # 2026 ke bilkul naye official Google GenAI connectors import karna
# from llama_index.llms.google_genai import GoogleGenAI
# from llama_index.embeddings.google_genai import GoogleGenAIEmbedding

# # 1. Locker se API Key load karna
# load_dotenv()

# # .env file se aapki key nikalna
# apni_key = os.environ.get("GEMINI_API_KEY")

# # 2. LlamaIndex ko Google Gemini ka direct dimaag dena (Naya Unified Class)
# llm_model = GoogleGenAI(model="gemini-3.6-flash", api_key=apni_key)

# # 3. PAKKA ILAAJ: LlamaIndex ko batana ke numbers (embeddings) banane ke liye bhi Gemini use karo
# # Is line ke baad yeh kabhi bhi OpenAI ki key nahi mangega!
# embed_model = GoogleGenAIEmbedding(model="models/text-embedding-004", api_key=apni_key)

# # 4. DOCUMENT READING: 'data' folder se automatic file parhna
# reader = SimpleDirectoryReader("data")
# documents = reader.load_data()

# # 5. INDEXING: Data ko searchable matrix banana (Humne LLM aur Embed dono bhej diye)
# index = VectorStoreIndex.from_documents(
#     documents, 
#     llm=llm_model, 
#     embed_model=embed_model
# )

# # 6. QUERY ENGINE: Sawal jawab ka system khara karna
# query_engine = index.as_query_engine(llm=llm_model)

# # Asli sawal poochna
# Question = "In which class Ahmad reads?"
# print(f"User Question: {Question}\n")
# print("🔄 LlamaIndex naye Google SDK ke zariye data dhoond raha hai...\n")

# response = query_engine.query(Question)

# print("🤖 LlamaIndex Ka Saaf Jawab:")
# print(response)






# import os
# from dotenv import load_dotenv
# from llama_index.embeddings.google_genai import GoogleGenAIEmbedding

# load_dotenv()
# apni_key = os.environ.get("GEMINI_API_KEY")

# # 1. Google ka official Embedding tool set kiya (Jo text ko numbers banata hai)
# embed_model = GoogleGenAIEmbedding(model="models/text-embedding-004", api_key=apni_key)

# # 2. Humne AI ko ek simple lafz bhejha
# lafz = "AHMAD"
# print(f"🧵 Hamara Asli Lafz: {lafz}\n")

# # 3. THE MAGIC LINE: Lafz ko numbers (Vector List) mein badalna
# vector_numbers = embed_model.get_text_embedding(lafz)

# # 4. Numbers ko screen par dekhna
# print("🔢 LlamaIndex Ne Is Lafz Ko Is Lambi Numbers Ki List (Vector) Mein Badla:")
# # Shuru ke sirf 10 numbers aur total length dekh rahe hain taaki screen bhar na jaye
# print(vector_numbers[:10], "... and many more!")
# print(f"\n📊 Total Numbers ki Length: {len(vector_numbers)}")









# import os
# import chromadb
# from dotenv import load_dotenv
# from llama_index.core import SimpleDirectoryReader, VectorStoreIndex, StorageContext
# from llama_index.llms.google_genai import GoogleGenAI
# from llama_index.embeddings.google_genai import GoogleGenAIEmbedding
# # ChromaDB ka LlamaIndex connector import kiya
# from llama_index.vector_stores.chroma import ChromaVectorStore

# load_dotenv()
# apni_key = os.environ.get("GEMINI_API_KEY")

# llm_model = GoogleGenAI(model="gemini-3.6-flash", api_key=apni_key)
# embed_model = GoogleGenAIEmbedding(model="models/text-embedding-004", api_key=apni_key)

# # 💾 STEP 1: COMPUTER KI HARD DRIVE PAR PERMANENT LOCKER BANANA
# # Yeh aapke project folder mein automatic 'my_chroma_db' naam ka folder bana dega
# db_client = chromadb.PersistentClient(path="./my_chroma_db")

# # 🗄️ STEP 2: TABLE (COLLECTION) BANANA
# # Database ke andar ek dabba banaya jiska naam rakha 'company_collection'
# chroma_collection = db_client.get_or_create_collection("company_collection")

# # 🔌 STEP 3: LLAMAINDEX KO DATABASE SE CONNECTOR DENA
# vector_store = ChromaVectorStore(chroma_collection=chroma_collection)
# storage_context = StorageContext.from_defaults(vector_store=vector_store)

# # 📄 STEP 4: DATA READ KARNA
# documents = SimpleDirectoryReader("Data").load_data()

# # 🎯 STEP 5: PERMANENT INDEXING (Database mein save karna)
# # Humne storage_context bhej diya, ab yeh numbers direct computer mein save ho jayenge
# index = VectorStoreIndex.from_documents(
#     documents, 
#     llm=llm_model, 
#     embed_model=embed_model,
#     storage_context=storage_context
# )

# # 🏃‍♂️ STEP 6: QUERY ENGINE CHALANA
# query_engine = index.as_query_engine(llm=llm_model)
# response = query_engine.query("what is the name of chapter 3?")

# print("\n🤖 AI Ka Jawab (Direct Database Storage Se):")
# print(response)






# import os
# from typing import TypedDict
# from dotenv import load_dotenv
# from langchain_google_genai import ChatGoogleGenerativeAI
# from langgraph.graph import StateGraph, START, END

# load_dotenv()
# llm = ChatGoogleGenerativeAI(model="gemini-3.6-flash", temperature=0.5)

# # 📦 STEP 1: STATE MANAGEMENT (Common Memory Box)
# # Yeh aik Python Dictionary hai jisme dono agents apna data rakhenge
# class TeamState(TypedDict):
#     topic: str
#     research_notes: str
#     final_article: str

# # 🧑‍💻 STEP 2: AGENT 1 (The Researcher)
# def researcher_agent(state: TeamState):
#     print("🕵️‍♂️ Researcher Agent kaam shuru kar raha hai...")
#     prompt = f"Write only 10 short bullet points (in English) on this topic: {state['topic']}"
#     response = llm.invoke(prompt)
#     # Kachra saaf kar ke sirf text nikalna
#     text = response.content[0]['text'] if isinstance(response.content, list) else response.content
#     return {"research_notes": text}

# # ✍️ STEP 3: AGENT 2 (The Writer)
# def writer_agent(state: TeamState):
#     print("✍️ Writer Agent summary likh raha hai...")
#     prompt = f"Read these points and write a short and interesting English paragraph.:\n{state['research_notes']}"
#     response = llm.invoke(prompt)
#     text = response.content[0]['text'] if isinstance(response.content, list) else response.content
#     return {"final_article": text}

# # 🗺️ STEP 4: GRAPH STRUCTURE (Flowchart Banana)
# workflow = StateGraph(TeamState)

# # Team ke members (Nodes) add karna
# workflow.add_node("researcher", researcher_agent)
# workflow.add_node("writer", writer_agent)

# # Rasta (Edges) set karna: Start -> Researcher -> Writer -> End
# workflow.add_edge(START, "researcher")
# workflow.add_edge("researcher", "writer")
# workflow.add_edge("writer", END)

# # Graph ko compile (ready) karna
# app = workflow.compile()

# # 🏃‍♂️ STEP 5: TEAM KO KAAM PAR LAGANA
# user_topic = "Some amazing facts about Pakistan"
# print(f"🎯 Topic: {user_topic}\n")

# result = app.invoke({"topic": user_topic})

# print("\n🎉 FINAL RESULT (Writer Agent Se):")
# print(result["final_article"])








# import os
# from typing import TypedDict
# from dotenv import load_dotenv
# from langchain_google_genai import ChatGoogleGenerativeAI
# from langgraph.graph import StateGraph, START, END

# load_dotenv()
# llm = ChatGoogleGenerativeAI(model="gemini-3.6-flash", temperature=0.5)

# # 📦 1. STATE (Common Whiteboard)
# class TeamState(TypedDict):
#     topic: str
#     article: str
#     attempts: int  # Yeh ginega ke Writer ne kitni baar koshish ki

# # 🧑‍💻 2. AGENT 1: WRITER (Article likhne wala)
# def writer_agent(state: TeamState):
#     attempt_num = state.get("attempts", 0) + 1
#     print(f"✍️ Writer Agent koshish #{attempt_num} kar raha hai...")
    
#     # Pehli koshish mein jan-boojh kar chota likhwayenge taaki loop test ho sake
#     if attempt_num == 1:
#         prompt = f"Is topic par sirf 5 lafzon ka bohat chota jumla likho: {state['topic']}"
#     else:
#         prompt = f"Is topic par 3 lines ka acha sa Urdu paragraph likho: {state['topic']}"
        
#     response = llm.invoke(prompt)
#     text = response.content[0]["text"] if isinstance(response.content, list) and isinstance(response.content[0], dict) else (response.content[0] if isinstance(response.content, list) else response.content)
#     return {"article": text, "attempts": attempt_num}

# # 🧐 3. CONDITIONAL LOOP FUNCTION (Reviewer / Manager ka Faisla)
# def reviewer_decision(state: TeamState):
#     print("🧐 Reviewer Manager article check kar raha hai...")
#     # Agar article 50 characters se chota hai, toh wapas Writer ko bhejo!
#     if len(state["article"]) < 50:
#         print("❌ Reviewer: Yeh bohot chota hai! Wapas Writer ke paas bhej raha hoon (LOOP)...\n")
#         return "wapas_bhejo"
#     else:
#         print("✅ Reviewer: Bilkul zabardast hai! Ab kaam khatam.\n")
#         return "mukammal"

# # 🗺️ 4. GRAPH STRUCTURE (Flowchart with Loop)
# workflow = StateGraph(TeamState)

# workflow.add_node("writer", writer_agent)

# workflow.add_edge(START, "writer")

# # 🔄 CONDITIONAL EDGE: Yahan faisla hoga ke wapas jana hai ya END karna hai
# workflow.add_conditional_edges(
#     "writer",          # Kis ke baad check karna hai
#     reviewer_decision, # Faisla karne wala function
#     {
#         "wapas_bhejo": "writer", # Agar 'wapas_bhejo' aaye toh wapas writer par jao!
#         "mukammal": END          # Agar 'mukammal' aaye toh khatam karo!
#     }
# )

# app = workflow.compile()

# # 🏃‍♂️ 5. CHALANA
# result = app.invoke({"topic": "Future of AI", "attempts": 0})
# print("🎉 FINAL APPROVED ARTICLE:\n", result["article"])





# import os
# from dotenv import load_dotenv
# from llama_index.core import SimpleDirectoryReader, VectorStoreIndex, Settings
# from llama_index.core.node_parser import TokenTextSplitter
# from llama_index.llms.google_genai import GoogleGenAI
# from llama_index.embeddings.huggingface import HuggingFaceEmbedding

# load_dotenv()
# apni_key = os.environ.get("GEMINI_API_KEY")

# # 1. Jawab dene ke liye Gemini 2.6 Flash
# Settings.llm = GoogleGenAI(model="gemini-3.5-flash-lite", api_key=apni_key, temperature=0.0)

# # 🎯 PAKKA ILAAJ: Local Embedding Model (Na koi API error, na koi internet limit!)
# Settings.embed_model = HuggingFaceEmbedding(model_name="BAAI/bge-small-en-v1.5")
# Settings.text_splitter = TokenTextSplitter(chunk_size=512, chunk_overlap=50)

# # 2. PDF ke saare panne parhna
# print("📄 PDF file parhi ja rahi hai...")
# # documents = SimpleDirectoryReader("Data").load_data()
# # print("🔍 Extracted Text:", repr(documents[0].text[:200]))
# documents = SimpleDirectoryReader("Data").load_data()
# print(f"✅ Total {len(documents)} panne load hue!")

# # 🔍 X-RAY CHECK: Dekhein ke PDF se kya text bahar nikla
# print("📄 PDF Ka Pehla Text:\n", documents[0].text[:300])

# # print(f"✅ Total {len(documents)} panne (pages) load ho gaye hain!\n")

# # 3. Searchable memory banana
# print("⏳ Notes ko memory mein save kiya ja raha hai...")
# index = VectorStoreIndex.from_documents(documents)

# print("🤖 Custom PDF Chatbot Tayyar Hai! (Band karne ke liye 'exit' likhein)\n")

# retriever = index.as_retriever(similarity_top_k=10)

# while True:
#     user_sawal = input("Aapka Sawal: ")
#     if user_sawal.lower() == "exit":
#         break

#     try:
#         nodes = retriever.retrieve(user_sawal)
#         context_text = "\n\n---\n\n".join([n.text for n in nodes])

#         final_prompt = (
#             "Answer the user's question clearly in English using ONLY the textbook excerpts below.\n"
#             "Ignore minor OCR typos in the scanned text.\n"
#             "If the excerpts truly have nothing related to the question, reply: 'Maaf kijiyega, is sawal ka jawab is PDF file mein maujood nahi hai.'\n\n"
#             f"Textbook Excerpts:\n{context_text}\n\n"
#             f"Question: {user_sawal}\n"
#             "Answer:"
#         )

#         jawab = Settings.llm.complete(final_prompt)
#         print(f"\n🤖 Bot Ka Jawab:\n{jawab}\n" + "-"*50 + "\n")
#     except Exception as e:
#         print(f"\n⚠️ Error: {e}\n")


