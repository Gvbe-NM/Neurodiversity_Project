import time
import json
import urllib2
from naoqi import ALProxy

# Configuration
ROBOT_IP = "10.131.68.110"  # Your active NAO robot IP address
PORT = 9559
SERVER_URL = "http://127.0.0.1:8001/ask"  # Your active FastAPI server port

def query_rag_server(question_text):
    """Sends text payload to the local FastAPI server using Python 2.7 libraries"""
    payload = {"question": question_text}
    headers = {"Content-Type": "application/json"}
    
    req = urllib2.Request(SERVER_URL, data=json.dumps(payload), headers=headers)
    try:
        response = urllib2.urlopen(req, timeout=15)
        result = json.loads(response.read())
        return result.get("answer", "I received an empty response context.")
    except Exception as e:
        return "System error. I am unable to communicate with my local brain server."

def main():
    print("Connecting to NAO robot proxies...")
    try:
        tts = ALProxy("ALTextToSpeech", ROBOT_IP, PORT)
    except Exception as e:
        print("Initialization failed. Check your robot IP and network connection: ", e)
        return

    # --- 1. INITIALIZATION ---
    tts.say("Text system online.")
    time.sleep(0.5)

    # --- 2. INTERACTIVE INPUT ---
    # Python 2.7 dynamic terminal input
    user_question = raw_input("\nEnter your question for NAO: ")
    
    if not user_question.strip():
        print("Empty input. Exiting.")
        return

    # --- 3. THE PIPELINE EXECUTION ---
    print("Sending text payload to FastAPI...")
    tts.say("Processing your question.")
    
    ai_response = query_rag_server(user_question)
    
    # --- 4. SPEAKER OUTPUT ---
    print("\nRobot is speaking response: " + ai_response)
    tts.say(str(ai_response.encode('utf-8')))

if __name__ == "__main__":
    main()