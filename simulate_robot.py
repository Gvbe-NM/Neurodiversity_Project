import requests

# Targets your active FastAPI server on port 8001
SERVER_URL = "http://127.0.0.1:8001/ask"

def main():
    print("🤖 --- NAO RAG SYSTEM SIMULATION ACTIVE ---")
    print("Press CTRL+C at any time to exit.\n")
    
    while True:
        # 1. MOCK MICROPHONE: Take keyboard input instead of raw audio
        user_query = input("🎙️ [Simulated Mic] Speak your question: ")
        
        if not user_query.strip():
            continue
            
        print("⏳ Processing speech and querying local RAG server...")
        
        # 2. THE PIPELINE EXECUTION: Send the HTTP POST request
        try:
            payload = {"question": user_query}
            response = requests.post(SERVER_URL, json=payload, timeout=15)
            
            if response.status_code == 200:
                ai_answer = response.json().get("answer")
                
                # 3. MOCK SPEAKER: Print the response cleanly to the console
                print(f"\n🔊 [Simulated Speaker] NAO says:\n\"{ai_answer}\"\n")
                print("-" * 50)
            else:
                print(f"❌ Server Error ({response.status_code}): {response.text}\n")
                
        except Exception as e:
            print(f"💥 Failed to reach the FastAPI server: {e}\n")

if __name__ == "__main__":
    main()