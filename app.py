import os
from fastapi import FastAPI, HTTPException, UploadFile, File
from pydantic import BaseModel
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
from groq import Groq

# Initialize FastAPI application
app = FastAPI(title="NAO Robot RAG Core Backend")

DB_DIR = "./neuro_db"

print("🧠 Loading local embedding model...")
embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

print("💾 Connecting to local ChromaDB store...")
db = Chroma(persist_directory=DB_DIR, embedding_function=embeddings)

class RobotQuery(BaseModel):
    question: str

@app.post("/ask")
async def handle_robot_question(payload: RobotQuery):
    # Fetch the environment variable when the route is actually called
    api_key = os.environ.get("GROQ_API_KEY")
    
    if not api_key:
        raise HTTPException(
            status_code=500, 
            detail="Server Config Error: GROQ_API_KEY environment variable is missing."
        )
        
    try:
        # 1. Query the local vector store for the top 2 matching context blocks
        matched_docs = db.similarity_search(payload.question, k=2)
        context_text = "\n\n".join([doc.page_content for doc in matched_docs])
        
        # 2. Formulate a system prompt optimized for physical robot text-to-speech
        system_instructions = (
            "You are the centralized AI brain for a physical NAO humanoid robot.\n"
            "Your job is to answer the user's question using only the provided context below.\n"
            "CRITICAL: Always answer strictly in English.\n"
            "Keep your responses concise, highly accurate, and phrased naturally for spoken text-to-speech output.\n\n"
            f"Retrieved Context:\n{context_text}"
        )
        
        # 3. Request a generation from Groq's high-speed inference engine
        client = Groq(api_key=api_key)
        completion = client.chat.completions.create(
            messages=[
                {"role": "system", "content": system_instructions},
                {"role": "user", "content": payload.question}
            ],
            model="llama-3.3-70b-versatile",
            temperature=0.3
        )
        
        robot_answer = completion.choices[0].message.content
        return {"answer": robot_answer}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/ask-audio")
async def handle_robot_audio(file: UploadFile = File(...)):
    # Fetch the environment variable when the route is actually called
    api_key = os.environ.get("GROQ_API_KEY")
    
    if not api_key:
        raise HTTPException(
            status_code=500, 
            detail="Server Config Error: GROQ_API_KEY environment variable is missing."
        )
        
    try:
        # 1. Read the incoming raw audio binary data
        audio_bytes = await file.read()
        
        # 2. Transcribe the audio via Groq's Whisper engine (FORCING ENGLISH)
        client = Groq(api_key=api_key)
        transcription_completion = client.audio.transcriptions.create(
            file=(file.filename, audio_bytes),
            model="whisper-large-v3",
            response_format="json",
            language="en"  # <--- Forces Groq Whisper to process strictly as English
        )
        
        spoken_question = transcription_completion.text
        print(f"🎙️ Transcribed Audio: '{spoken_question}'")
        
        # Handle cases where the audio is silent or unreadable
        if not spoken_question.strip():
            return {"question": "", "answer": "I heard an audio signal, but I could not distinguish any spoken words."}
            
        # 3. Query the local vector store using the fresh text transcription
        matched_docs = db.similarity_search(spoken_question, k=2)
        context_text = "\n\n".join([doc.page_content for doc in matched_docs])
        
        # 4. Formulate the text-to-speech system prompt
        system_instructions = (
            "You are the centralized AI brain for a physical NAO humanoid robot.\n"
            "Your job is to answer the user's question using only the provided context below.\n"
            "CRITICAL: Always answer strictly in English.\n"
            "Keep your responses concise, highly accurate, and phrased naturally for spoken text-to-speech output.\n\n"
            f"Retrieved Context:\n{context_text}"
        )
        
        # 5. Get the context-grounded response from the LLM
        completion = client.chat.completions.create(
            messages=[
                {"role": "system", "content": system_instructions},
                {"role": "user", "content": spoken_question}
            ],
            model="llama-3.3-70b-versatile",
            temperature=0.3
        )
        
        robot_answer = completion.choices[0].message.content
        return {"question": spoken_question, "answer": robot_answer}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
