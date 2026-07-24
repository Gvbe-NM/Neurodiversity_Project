import sys
# Tell Python exactly where your pynaoqi library folder lives
sys.path.append(r"C:\Users\ADMIN\OneDrive\Desktop\pynaoqi-python2.7-2.8.6.23-win64-vs2015-20191127_152649\pynaoqi-python2.7-2.8.6.23-win64-vs2015-20191127_152649\lib")

# Your existing imports continue below...
import time
import json
import urllib2
import os
from naoqi import ALProxy

# --- CONFIGURATION FOR LOCAL VS CODE TO CHOREGRAPHE ROUTING ---
ROBOT_IP = "10.137.68.110"  # Connects locally to your own machine
PORT = 9559             # Change this to 5559 if Choregraphe shows 5559 in the bottom right corner
SERVER_URL = "http://127.0.0.1:8001/ask-audio"

def upload_audio_and_get_answer(local_path):
    try:
        print("Reading local audio file binary...")
        with open(local_path, "rb") as f:
            audio_binary = f.read()
        
        boundary = "----WebKitFormBoundary7MA4YWxkTrZu0gW"
        headers = {"Content-Type": "multipart/form-data; boundary=" + boundary}
        
        body = (
            "--" + boundary + "\r\n"
            'Content-Disposition: form-data; name="file"; filename="user_query.wav"\r\n'
            "Content-Type: audio/wav\r\n\r\n" +
            audio_binary + "\r\n" +
            "--" + boundary + "--\r\n"
        )
        
        req = urllib2.Request(SERVER_URL, data=body, headers=headers)
        response = urllib2.urlopen(req, timeout=30)
        result = json.loads(response.read())
        return result.get("answer", "I received an empty response context.")
    except Exception as e:
        print("FastAPI Server Upload Error: " + str(e))
        return "System error. I am unable to communicate with my local brain server."

def main():
    print("Connecting to Choregraphe Virtual Robot standard broker...")
    try:
        tts = ALProxy("ALTextToSpeech", ROBOT_IP, PORT)
        recorder = ALProxy("ALAudioRecorder", ROBOT_IP, PORT)
    except Exception as e:
        print("\n[ERROR] Connection failed!")
        print("1. Make sure Choregraphe is open and the virtual robot is running.")
        print("2. Check the port in the bottom right of Choregraphe and match it in this script.")
        print("Error details: " + str(e))
        return

    # In simulation, using a simple filename saves it straight to your current VS Code workspace folder
    sim_file_path = "simulated_query.wav"
    
    if os.path.exists(sim_file_path):
        os.remove(sim_file_path)

    tts.say("Ready for input.")
    print("\n[LIVE] Listening... Speak clearly into your laptop microphone.")
    
    # Virtual robot records from your default Windows recording device
    recorder.startMicrophonesRecording(sim_file_path, "wav", 16000, [0, 0, 1, 0])
    time.sleep(5)  
    recorder.stopMicrophonesRecording()
    
    print("Audio recorded and saved locally to: " + sim_file_path)
    tts.say("Processing.")

    print("Uploading audio payload to FastAPI backend...")
    ai_response = upload_audio_and_get_answer(sim_file_path)
    
    print("\n[RESPONSE] Server answered: " + ai_response)
    tts.say(str(ai_response.encode('utf-8')))

if __name__ == "__main__":
    main()