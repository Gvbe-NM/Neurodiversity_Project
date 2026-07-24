import sys
# Path to your local pynaoqi library (Python 2.7)
sys.path.append(r"C:\Users\ADMIN\OneDrive\Desktop\pynaoqi-python2.7-2.8.6.23-win64-vs2015-20191127_152649\pynaoqi-python2.7-2.8.6.23-win64-vs2015-20191127_152649\lib")

import time
import json
import urllib2
import wave
import pyaudio
from naoqi import ALProxy

# --- CONFIGURATION ---
ROBOT_IP = "10.131.68.110"  # Replace with active NAO IP
PORT = 9559
FASTAPI_URL = "http://127.0.0.1:8001/ask-audio"
LOCAL_AUDIO_FILE = "laptop_query.wav"

def record_from_laptop_mic(output_filename, duration=5):
    """Records audio directly from the laptop microphone."""
    chunk = 1024
    sample_format = pyaudio.paInt16
    channels = 1
    fs = 16000  # 16kHz for Whisper compatibility

    p = pyaudio.PyAudio()
    print("\n[LIVE] Laptop microphone active. Speak now...")

    stream = p.open(format=sample_format,
                    channels=channels,
                    rate=fs,
                    frames_per_buffer=chunk,
                    input=True)

    frames = []
    for _ in range(0, int(fs / chunk * duration)):
        data = stream.read(chunk)
        frames.append(data)

    stream.stop_stream()
    stream.close()
    p.terminate()

    print("Recording finished. Saving audio file...")
    wf = wave.open(output_filename, 'wb')
    wf.setnchannels(channels)
    wf.setsampwidth(p.get_sample_size(sample_format))
    wf.setframerate(fs)
    wf.writeframes(b''.join(frames))
    wf.close()

def send_to_fastapi(local_path):
    """Sends the recorded audio file to the FastAPI RAG backend."""
    try:
        with open(local_path, "rb") as f:
            audio_binary = f.read()
        boundary = "----WebKitFormBoundary7MA4YWxkTrZu0gW"
        headers = {"Content-Type": "multipart/form-data; boundary=" + boundary}
        body = ("--" + boundary + "\r\n"
                'Content-Disposition: form-data; name="file"; filename="laptop_query.wav"\r\n'
                "Content-Type: audio/wav\r\n\r\n" + audio_binary + "\r\n" + "--" + boundary + "--\r\n")
        req = urllib2.Request(FASTAPI_URL, data=body, headers=headers)
        response = urllib2.urlopen(req, timeout=30)
        result = json.loads(response.read())
        return result.get("answer", "I received an empty response.")
    except Exception as e:
        return "FastAPI error: " + str(e)

def main():
    print("Connecting to NAO TTS proxy at " + ROBOT_IP + "...")
    try:
        tts = ALProxy("ALTextToSpeech", ROBOT_IP, PORT)
    except Exception as e:
        print("[ERROR] Could not connect to NAO: " + str(e))
        return

    tts.say("Hello. I am listening through your laptop microphone.")
    
    # 1. Record voice on laptop
    record_from_laptop_mic(LOCAL_AUDIO_FILE, duration=5)
    
    tts.say("Processing your question.")
    print("Sending audio to local FastAPI backend...")

    # 2. Get answer from FastAPI / Whisper / Llama
    ai_response = send_to_fastapi(LOCAL_AUDIO_FILE)
    print("\n[RAG ANSWER]: " + ai_response)

    # 3. NAO speaks the answer out loud
    tts.say(str(ai_response.encode('utf-8')))

if __name__ == "__main__":
    main()