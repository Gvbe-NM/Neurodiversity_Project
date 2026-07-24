import wave
import pyaudio
import requests
import subprocess
import sys
import time

# --- CONFIGURATION ---
FASTAPI_URL = "http://127.0.0.1:8001/ask-audio"
PYTHON2_EXEC = r"C:\Users\ADMIN\.pyenv\pyenv-win\versions\2.7.18\python.exe"
SPEAK_SCRIPT = "speak.py"
AUDIO_FILE = "laptop_query.wav"

def record_audio(filename, duration=4):
    """
    Records audio using laptop microphone via Python 3 PyAudio.
    Captures 16kHz mono audio optimized for Whisper STT.
    """
    chunk = 1024
    sample_format = pyaudio.paInt16
    channels = 1
    fs = 16000  # Standard rate for Whisper models

    p = pyaudio.PyAudio()
    
    # Brief pause to avoid capturing initial mic engagement noise/clicks
    print("\n[PREPARING] Initializing microphone...")
    time.sleep(1)
    
    print("[LIVE] Laptop microphone active. Speak now in English...")

    stream = p.open(format=sample_format,
                    channels=channels,
                    rate=fs,
                    frames_per_buffer=chunk,
                    input=True)

    frames = []
    for _ in range(0, int(fs / chunk * duration)):
        data = stream.read(chunk, exception_on_overflow=False)
        frames.append(data)

    stream.stop_stream()
    stream.close()
    p.terminate()

    print("Recording complete. Saving WAV file...")
    wf = wave.open(filename, 'wb')
    wf.setnchannels(channels)
    wf.setsampwidth(p.get_sample_size(sample_format))
    wf.setframerate(fs)
    wf.writeframes(b''.join(frames))
    wf.close()

def speak_via_nao(text):
    """Helper function to execute the Python 2.7 NAO TTS bridge."""
    try:
        subprocess.run([PYTHON2_EXEC, SPEAK_SCRIPT, text], check=True)
    except Exception as e:
        print(f"[ERROR] Failed to invoke NAO TTS: {e}")

def main():
    # 1. Prompt user via NAO TTS
    speak_via_nao("Hello. I am listening.")

    # 2. Record voice input (4 seconds)
    record_audio(AUDIO_FILE, duration=4)

    # 3. Notify user of backend processing
    speak_via_nao("Processing your question.")

    # 4. Forward WAV payload to local FastAPI backend
    print("Forwarding audio payload to local FastAPI backend...")
    try:
        with open(AUDIO_FILE, 'rb') as f:
            files = {'file': ('user_query.wav', f, 'audio/wav')}
            # Send explicitly to backend
            response = requests.post(FASTAPI_URL, files=files, timeout=30)
            
            if response.status_code == 200:
                answer = response.json().get("answer", "I received an empty response.")
            else:
                answer = f"Backend returned HTTP status code {response.status_code}."
    except Exception as e:
        answer = f"Pipeline execution error: {str(e)}"

    print(f"\n[RESPONSE] Backend output:\n{answer}\n")

    # 5. Output response through NAO speaker
    print("Triggering NAO speech output...")
    speak_via_nao(answer)

if __name__ == "__main__":
    main()