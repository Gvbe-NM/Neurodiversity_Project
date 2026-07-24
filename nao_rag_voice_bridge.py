import time
import json
import urllib2
from naoqi import ALProxy

# Configuration
ROBOT_IP = "10.131.68.110"  # Your physical NAO robot IP address
PORT = 9559
SERVER_URL = "http://127.0.0.1:8001/ask-audio"
ROBOT_WEB_URL = "http://" + ROBOT_IP + ":8080/user_query.wav"

def download_audio_from_robot(local_path):
    """Downloads the WAV file from NAO's temporary HTTP server without using SSH"""
    try:
        print("Downloading audio from NAO web server...")
        response = urllib2.urlopen(ROBOT_WEB_URL, timeout=10)
        with open(local_path, "wb") as f:
            f.write(response.read())
        print("Audio successfully downloaded locally.")
        return True
    except Exception as e:
        print("HTTP Download failed: " + str(e))
        print("Make sure 'python -m SimpleHTTPServer 8080' is running on NAO via Telnet.")
        return False

def upload_audio_and_get_answer(local_path):
    """Transmits the WAV file to the FastAPI backend"""
    try:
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
    print("Connecting to NAO robot proxies...")
    try:
        tts = ALProxy("ALTextToSpeech", ROBOT_IP, PORT)
        recorder = ALProxy("ALAudioRecorder", ROBOT_IP, PORT)
    except Exception as e:
        print("Initialization failed: " + str(e))
        return

    # --- 1. MICROPHONE CAPTURE ---
    # The file path on the robot MUST match the folder where you started the HTTP server
    robot_file_path = "/home/nao/recordings/user_query.wav"
    local_file_path = "robot_delivery.wav"
    
    tts.say("I am listening. Please speak now.")
    print("\n[LIVE] Physical NAO is recording your voice...")
    
    recorder.startMicrophonesRecording(robot_file_path, "wav", 16000, [0, 0, 1, 0])
    time.sleep(5)  
    recorder.stopMicrophonesRecording()
    
    print("Audio captured on robot hardware.")
    tts.say("Processing voice context.")

    # --- 2. HTTP FILE TRANSFER (NO PASSWORD REQUIRED) ---
    if not download_audio_from_robot(local_file_path):
        tts.say("Network transfer failed.")
        return

    # --- 3. PIPELINE TRANSMISSION & OUTPUT ---
    print("Uploading audio payload to FastAPI backend...")
    ai_response = upload_audio_and_get_answer(local_file_path)
    
    print("\n[RESPONSE] Robot speaking: " + ai_response)
    tts.say(str(ai_response.encode('utf-8')))

if __name__ == "__main__":
    main()