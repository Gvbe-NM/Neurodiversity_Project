import requests

# Targets your active FastAPI server
URL = "http://127.0.0.1:8001/ask"

def main():
    payload = {"question": "What is autisim?"}
    print("🚀 Sending HTTP POST query to local FastAPI server...")
    
    try:
        response = requests.post(URL, json=payload)
        print(f"📡 Server Status Code: {response.status_code}")
        
        if response.status_code == 200:
            print("\n🤖 Final Answer from Groq Brain:")
            print(response.json().get("answer"))
        else:
            print(f"❌ Error Details: {response.text}")
            
    except Exception as e:
        print(f"💥 Connection failed: {e}")

if __name__ == "__main__":
    main()