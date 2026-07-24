import sys
# Path to local PyNAOqi library for Python 2.7
sys.path.append(r"C:\Users\ADMIN\OneDrive\Desktop\pynaoqi-python2.7-2.8.6.23-win64-vs2015-20191127_152649\pynaoqi-python2.7-2.8.6.23-win64-vs2015-20191127_152649\lib")

import time
import json
import urllib2
from naoqi import ALProxy

# --- HARDWARE & BACKEND CONFIGURATION ---
ROBOT_IP = "10.131.68.110"  # Replace with active NAO IP
PORT = 9559
SERVER_URL = "http://127.0.0.1:8001/ask-audio"

# Audio paths (Option A: Direct HTTP Web Directory)
ROBOT_FILE_PATH = "/opt/aldebaran/var/www/user_query.wav"
ROBOT_WEB_URL = "http://" + ROBOT_IP + "/user_query.wav"
LOCAL_DELIVERY_PATH = "robot_delivery.wav"

def download_via_http(url, local_path):
    """Downloads recorded WAV from NAO's web server via HTTP Port 80."""
    try:
        print("Fetching recorded audio from NAO via HTTP (Port 80)...")
        response = urllib2.urlopen(url, timeout=10)
        with open(local_path, "wb") as f:
            f.write(response.read())
        print("Audio file downloaded successfully!")
        return True
    except Exception as e:
        print("HTTP transfer failed: " + str(e))
        return False

def upload_audio_and_get_answer(local_path):
    """Posts WAV file payload to FastAPI backend endpoint."""
    try:
        with open(local_path, "rb") as f:
            audio_binary = f.read()
            
        boundary = "----WebKitFormBoundary7MA4YWxkTrZu0gW"
        headers = {"Content-Type": "multipart/form-data; boundary=" + boundary}
        body = (
            "--" + boundary + "\r\n"
            'Content-Disposition: form-data; name="file"; filename="user_query.wav"\r\n'
            "Content-Type: audio/wav\r\n\r\n"
            + audio_binary + "\r\n"
            + "--" + boundary + "--\r\n"
        )
        
        req = urllib2.Request(SERVER_URL, data=body, headers=headers)
        response = urllib2.urlopen(req, timeout=30)
        result = json.loads(response.read())
        return result.get("answer", "I received an empty response.")
    except Exception as e:
        return "FastAPI pipeline error: " + str(e)

def main():
    print("Connecting to live NAO robot proxies at " + ROBOT_IP + "...")
    try:
        tts = ALProxy("ALTextToSpeech", ROBOT_IP, PORT)
        recorder = ALProxy("ALAudioRecorder", ROBOT_IP, PORT)
    except Exception as e:
        print("[ERROR] Hardware proxy initialization failed: " + str(e))
        return

    tts.say("Hello. I am listening.")
    print("\n[LIVE] Physical NAO microphones active. Speak now...")
    
    # 1. Record directly to NAO's public web folder
    recorder.startMicrophonesRecording(ROBOT_FILE_PATH, "wav", 16000, [0, 0, 1, 0])
    time.sleep(5)  
    recorder.stopMicrophonesRecording()
    
    print("Audio captured on NAO hardware. Downloading over HTTP...")
    tts.say("Processing your request.")

    # 2. Download via HTTP Port 80 (No SSH/SCP/FTP required)
    if not download_via_http(ROBOT_WEB_URL, LOCAL_DELIVERY_PATH):
        tts.say("Audio download failed.")
        return

    # 3. Send payload to FastAPI
    print("Forwarding payload to local FastAPI backend...")
    ai_response = upload_audio_and_get_answer(LOCAL_DELIVERY_PATH)
    
    print("\n[RESPONSE] Server answered: " + ai_response)
    
    # 4. Speak response back
    tts.say(str(ai_response.encode('utf-8')))

if __name__ == "__main__":
    main()