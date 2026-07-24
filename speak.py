import sys
# Path to local PyNAOqi library for Python 2.7
sys.path.append(r"C:\Users\ADMIN\OneDrive\Desktop\pynaoqi-python2.7-2.8.6.23-win64-vs2015-20191127_152649\pynaoqi-python2.7-2.8.6.23-win64-vs2015-20191127_152649\lib")

from naoqi import ALProxy

ROBOT_IP = "10.131.68.110"  # Replace with active NAO IP
PORT = 9559

def speak():
    if len(sys.argv) < 2:
        return
    text_to_say = sys.argv[1]
    try:
        tts = ALProxy("ALTextToSpeech", ROBOT_IP, PORT)
        tts.say(text_to_say)
    except Exception as e:
        print("[NAO TTS ERROR] " + str(e))

if __name__ == "__main__":
    speak()