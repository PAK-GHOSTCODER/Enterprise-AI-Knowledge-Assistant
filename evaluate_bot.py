# import os
# from dotenv import load_dotenv
# from llama_index.llms.google_genai import GoogleGenAI

# load_dotenv()
# apni_key = os.environ.get("GEMINI_API_KEY")

# # 503 error se bachne ke liye 'gemini-2.5-flash' use kiya hai
# judge_llm = GoogleGenAI(model="gemini-3.5-flash-lite", api_key=apni_key, temperature=0.0)

# # Farz karein yeh hamari PDF ka asli text (Context) hai
# pdf_ka_text = "Ahmad AI Solutions mein har Saturday aur Sunday ko mukammal chutti hoti hai."

# # Yeh user ka sawal aur hamare chatbot ka jawab hai
# sawal = "Office mein chutti kab hoti hai?"
# bot_ka_jawab = "Office mein Saturday aur Sunday ko chutti hoti hai, aur Friday ko half day hota hai." # (Is mein 'Friday' jhooth hai!)

# # ⚖️ JUDGE PROMPT: Examiner AI ko kaam par lagana
# examiner_prompt = f"""
# Tum ek sakht AI Examiner ho. Niche diye gaye data ko check karo:
# 1. Asli PDF Text: {pdf_ka_text}
# 2. User Sawal: {sawal}
# 3. Chatbot Ka Jawab: {bot_ka_jawab}

# Check karo ke kya Chatbot ne koi aisi baat likhi hai jo Asli PDF Text mein nahi hai (Hallucination)?
# Apna faisla sirf in 2 cheezon mein do:
# - Result: PASS ya FAIL
# - Wajah: 1 line mein wajah likho.
# """

# print("⚖️ Examiner AI chatbot ka imtehaan le raha hai...\n")
# faisla = judge_llm.complete(examiner_prompt)
# print(faisla)
