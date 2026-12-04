
import speech_recognition as sr

recognizer = sr.Recognizer()

# Display available microphones
print("AVAILABLE MICROPHONES:")

microphones = sr.Microphone.list_microphone_names()

for index, name in enumerate(microphones):
    print(index, ":", name)

print("\nStarting microphone test...")

try:
    with sr.Microphone() as source:

        print("\nPlease remain quiet for 2 seconds...")
        recognizer.adjust_for_ambient_noise(
            source,
            duration=2
        )

        print("Energy threshold:",
              recognizer.energy_threshold)

        print("\nSpeak clearly now!")

        audio = recognizer.listen(
            source,
            timeout=10,
            phrase_time_limit=8
        )

        print("\nAudio captured successfully!")
        print("Recognizing...")

        text = recognizer.recognize_google(
            audio,
            language="en-IN"
        )

        print("\nSUCCESS!")
        print("You said:", text)

except sr.UnknownValueError:
    print("Speech was captured but not understood.")

except sr.WaitTimeoutError:
    print("No speech detected.")

except sr.RequestError as e:
    print("Internet/API error:", e)

except Exception as e:
    print("Microphone error:", e)
