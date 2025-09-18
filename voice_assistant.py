import speech_recognition as sr
import pyttsx3
import subprocess
import os
import re
import time
import wave

# Initialize text-to-speech engine
engine = pyttsx3.init()
engine.setProperty('rate', 150)
engine.setProperty('volume', 0.9)

# Define your projects (name: path)
projects = {
    "1": "Project\\Path\\which\\you\\want\\to\\open",  # "open one" opens C project
    "2": "Project\\Path\\which\\you\\want\\to\\open"  # "open two" opens MERN project
}

# Ensure VS Code bin directory is in PATH
vscode_bin = r"Visual/code/path"
if vscode_bin not in os.environ["PATH"]:
    os.environ["PATH"] = f"{vscode_bin};{os.environ['PATH']}"
    print(f"Added {vscode_bin} to PATH")

def speak(text):
    """Speak the given text."""
    engine.say(text)
    engine.runAndWait()

def listen_for_command(save_audio=False):
    """Listen for voice input and return recognized text."""
    recognizer = sr.Recognizer()
    recognizer.energy_threshold = 200  # Sensitive for most mics
    recognizer.pause_threshold = 0.8  # Reduced for faster response
    recognizer.dynamic_energy_threshold = False  # Fixed threshold for consistency
    with sr.Microphone() as source:
        print("Listening... ")
        recognizer.adjust_for_ambient_noise(source, duration=0.5)  # Faster noise adjustment
        try:
            audio = recognizer.listen(source, timeout=3, phrase_time_limit=5)  # Reduced limits for speed
            if save_audio:
                with open(f"debug_audio_{int(time.time())}.wav", "wb") as f:
                    f.write(audio.get_wav_data())
                print("Saved audio for debugging.")
            command = recognizer.recognize_google(audio, language='en-US').lower()
            print(f"You said: '{command}'")
            return command
        except sr.WaitTimeoutError:
            print("Listening timed out. No speech detected.")
            return None
        except sr.UnknownValueError:
            speak("Sorry, I didn't catch that. Say 'open one' or 'open two' clearly.")
            print("Speech not understood. Try speaking slower or louder.")
            return None
        except sr.RequestError as e:
            speak("Speech service error. Check your internet connection.")
            print(f"API error: {e}")
            return None

def open_project(project_name):
    """Open the project in VS Code if it exists."""
    print(f"Attempting to open project: {project_name}")
    if project_name in projects:
        path = projects[project_name]
        print(f"Checking path: {path}")
        if os.path.exists(path):
            speak(f"Opening project {project_name}.")
            try:
                subprocess.run(f"code {path}", shell=True, check=True)
                print(f"Successfully opened {path} in VS Code")
            except subprocess.CalledProcessError as e:
                speak("Failed to open VS Code. Check your installation.")
                print(f"Error with 'code' command: {e}")
        else:
            speak(f"Path for project {project_name} not found.")
            print(f"Path does not exist: {path}")
    else:
        speak(f"No project found with name {project_name}. Try 'open one' or 'open two'.")
        print(f"Project not found: {project_name}")

def process_command(command):
    """Parse and act on the command."""
    if command:
        if command in ["exit", "stop"]:
            speak("Shutting down.")
            exit()
        
        number_map = {
	   //Add All the command based on the project that you had added
            "one": "1",
            "1": "1",
            "two": "2",
            "2": "2",
            "to": "2",
            "too": "2",
        }
        
        # Check if command is just "open"
        if command == "open":
            speak("Did you mean project one or two? Say 'one' or 'two'.")
            print("Detected 'open' alone. Prompting for 'one' or 'two'.")
            follow_up = listen_for_command(save_audio=False)
            if follow_up:
                follow_up = follow_up.lower()
                project_name = number_map.get(follow_up)
                if project_name:
                    open_project(project_name)
                else:
                    speak(f"Unknown project: {follow_up}. Try 'one' or 'two'.")
                    print(f"Unknown follow-up: {follow_up}")
            else:
                speak("No project specified. Say 'open one' or 'open two'.")
                print("No follow-up command received.")
        else:
            match = re.search(r"open\s+(\w+)", command)
            if match:
                spoken_word = match.group(1).lower()
                project_name = number_map.get(spoken_word)
                if project_name:
                    open_project(project_name)
                else:
                    speak(f"Unknown project: {spoken_word}. Try 'open one' or 'open two'.")
                    print(f"Unknown spoken word: {spoken_word}")
            else:
                speak("Command not recognized. Say 'open one' for C project or 'open two' for MERN project.")
                print(f"Command not recognized. Raw input: {command}")
    
    # Add 1-second delay after processing command
    time.sleep(1)

# Main loop
speak("Voice assistant ready. Say 'open one' for C project or 'open two' for MERN project.")
while True:
    command = listen_for_command(save_audio=False)
    process_command(command)