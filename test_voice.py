import os
import time
import requests
import sounddevice as sd
from scipy.io import wavfile

# Settings
SAMPLE_RATE = 16000
DURATION = 5  # Seconds to record
FILENAME = "laptop_input.wav"
SERVER_URL = "http://127.0.0.1:8001/ask-audio"

def record_audio():
    print("\n🔴 RECORDING STARTED... Speak into your laptop microphone now!")
    print(f"⏱️ You have {DURATION} seconds...")
    
    # Capture raw audio data from the microphone
    audio_data = sd.rec(int(DURATION * SAMPLE_RATE), samplerate=SAMPLE_RATE, channels=1, dtype='int16')
    sd.wait()  # Wait until the recording finishes
    
    print("💾 Recording finished. Saving audio file...")
    wavfile.write(FILENAME, SAMPLE_RATE, audio_data)

def send_to_server():
    print("🚀 Uploading audio file to local FastAPI RAG server...")
    
    try:
        with open(FILENAME, 'rb') as f:
            # Package the audio file into a multipart form-data payload
            files = {'file': (FILENAME, f, 'audio/wav')}
            response = requests.post(SERVER_URL, files=files, timeout=20)
            
        if response.status_code == 200:
            data = response.json()
            print(f"\n✨ Text Heard: '{data.get('question')}'")
            print(f"🤖 Brain Answer:\n{data.get('answer')}\n")
        else:
            print(f"❌ Server Error: {response.status_code} - {response.text}")
            
    except Exception as e:
        print(f"💥 Network error: {e}")
        
    # Clean up the file locally after sending
    if os.path.exists(FILENAME):
        os.remove(FILENAME)

if __name__ == "__main__":
    record_audio()
    send_to_server()