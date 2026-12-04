
import re
import customtkinter as ctk
import speech_recognition as sr
import pyttsx3
import threading
import webbrowser
import random

from datetime import datetime
from urllib.parse import quote_plus


# =====================================
# APPLICATION SETTINGS
# =====================================

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class VoiceAssistantApp(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("AI Voice Assistant")
        self.geometry("1000x650")
        self.minsize(850, 550)

        # Speech recognition setup
        self.recognizer = sr.Recognizer()
        self.recognizer.energy_threshold = 200
        self.recognizer.dynamic_energy_threshold = True
        self.recognizer.pause_threshold = 1.0
        self.recognizer.non_speaking_duration = 0.5

        # Text-to-speech setup
        self.engine = pyttsx3.init()
        self.engine.setProperty("rate", 170)
        self.engine.setProperty("volume", 1.0)

        # Prevent overlapping speech
        self.speech_lock = threading.Lock()

        # Store active reminders
        self.reminders = []

        # Number words for reminders
        self.number_words = {
            "one": 1,
            "two": 2,
            "three": 3,
            "four": 4,
            "five": 5,
            "six": 6,
            "seven": 7,
            "eight": 8,
            "nine": 9,
            "ten": 10,
            "fifteen": 15,
            "twenty": 20,
            "thirty": 30,
            "forty": 40,
            "fifty": 50,
            "sixty": 60
        }

        # =====================================
        # GUI DESIGN
        # =====================================

        self.title_label = ctk.CTkLabel(
            self,
            text="AI VOICE ASSISTANT",
            font=("Arial", 30, "bold")
        )
        self.title_label.pack(pady=(30, 5))

        self.subtitle = ctk.CTkLabel(
            self,
            text="Your Personal Intelligent Assistant",
            font=("Arial", 15),
            text_color="gray"
        )
        self.subtitle.pack(pady=5)

        self.main_frame = ctk.CTkFrame(
            self,
            corner_radius=20
        )
        self.main_frame.pack(
            fill="both",
            expand=True,
            padx=40,
            pady=25
        )

        # Assistant status
        self.status_label = ctk.CTkLabel(
            self.main_frame,
            text="● Assistant is Ready",
            font=("Arial", 16),
            text_color="#22C55E"
        )
        self.status_label.pack(pady=25)

        # Microphone button
        self.mic_button = ctk.CTkButton(
            self.main_frame,
            text="🎤 START LISTENING",
            width=230,
            height=60,
            font=("Arial", 18, "bold"),
            corner_radius=30,
            command=self.start_assistant
        )
        self.mic_button.pack(pady=20)

        # Response display
        self.response_label = ctk.CTkLabel(
            self.main_frame,
            text="Hello! How can I help you today?",
            font=("Arial", 18),
            wraplength=700
        )
        self.response_label.pack(pady=20)

        # Live date and time
        self.datetime_label = ctk.CTkLabel(
            self.main_frame,
            text="",
            font=("Arial", 16),
            text_color="gray"
        )
        self.datetime_label.pack(pady=15)

        self.update_datetime()

    # =====================================
    # VOICE INPUT
    # =====================================

    def start_assistant(self):

        self.mic_button.configure(
            state="disabled",
            text="LISTENING..."
        )

        self.status_label.configure(
            text="● Listening to your voice...",
            text_color="#EAB308"
        )

        self.response_label.configure(
            text="Speak something..."
        )

        threading.Thread(
            target=self.listen_voice,
            daemon=True
        ).start()

    def listen_voice(self):

        try:

            with sr.Microphone() as source:

                self.recognizer.adjust_for_ambient_noise(
                    source,
                    duration=1
                )

                print("Listening...")

                audio = self.recognizer.listen(
                    source,
                    timeout=10,
                    phrase_time_limit=10
                )

            print("Recognizing speech...")

            command = self.recognizer.recognize_google(
                audio,
                language="en-IN"
            )

            print("You said:", command)

            self.after(
                0,
                lambda: self.process_command(command)
            )

        except sr.WaitTimeoutError:

            self.after(
                0,
                lambda: self.show_error(
                    "No speech detected. Please try again."
                )
            )

        except sr.UnknownValueError:

            self.after(
                0,
                lambda: self.show_error(
                    "Sorry, I could not understand your voice."
                )
            )

        except sr.RequestError as error:

            self.after(
                0,
                lambda error=error: self.show_error(
                    "Speech service error: " + str(error)
                )
            )

        except Exception as error:

            self.after(
                0,
                lambda error=error: self.show_error(
                    "Microphone error: " + str(error)
                )
            )

    # =====================================
    # REMINDER PARSER
    # =====================================

    def set_reminder(self, command):

        pattern = (
            r"(?:remind me|set (?:a )?reminder)"
            r"\s+(?:in|after)\s+"
            r"(\d+|one|two|three|four|five|six|seven|eight|nine|ten|"
            r"fifteen|twenty|thirty|forty|fifty|sixty)"
            r"\s+(seconds?|minutes?|hours?)"
            r"\s+(?:to|for)\s+(.+)"
        )

        match = re.search(pattern, command)

        if not match:
            return (
                "Please say something like: "
                "Remind me in 10 seconds to drink water."
            )

        amount_text = match.group(1)
        unit = match.group(2)
        task = match.group(3).strip()

        if amount_text.isdigit():
            amount = int(amount_text)
        else:
            amount = self.number_words.get(amount_text, 0)

        if amount <= 0 or not task:
            return "Please provide a valid reminder time and task."

        if unit.startswith("second"):
            delay = amount

        elif unit.startswith("minute"):
            delay = amount * 60

        else:
            delay = amount * 3600

        timer = threading.Timer(
            delay,
            self.reminder_callback,
            args=(task,)
        )

        timer.daemon = True
        self.reminders.append(timer)
        timer.start()

        return (
            f"Reminder set for {amount} {unit}. "
            f"I will remind you to {task}."
        )

    # =====================================
    # COMMAND PROCESSING
    # =====================================

    def process_command(self, command):

        command = command.lower().strip()

        print("Processing:", command)

        response = ""

        # Greeting
        if any(
            word in command.split()
            for word in ["hello", "hi", "hey"]
        ):

            response = "Hello! How can I help you today?"

        # Reminder command
        elif (
            "remind me" in command
            or "set a reminder" in command
            or "set reminder" in command
        ):

            response = self.set_reminder(command)

        # Time
        elif "time" in command:

            current_time = datetime.now().strftime(
                "%I:%M %p"
            )

            response = "The current time is " + current_time

        # Date
        elif "date" in command or "today" in command:

            current_date = datetime.now().strftime(
                "%d %B %Y"
            )

            response = "Today's date is " + current_date

        # Open YouTube
        elif "open youtube" in command:

            webbrowser.open("https://www.youtube.com")

            response = "Opening YouTube."

        # Open Google
        elif "open google" in command:

            webbrowser.open("https://www.google.com")

            response = "Opening Google."

        # Open GitHub
        elif "open github" in command:

            webbrowser.open("https://github.com")

            response = "Opening GitHub."

        # Open any website
        elif command.startswith("open website"):

            website = command.replace(
                "open website", "", 1
            ).strip()

            if website:

                if not website.startswith(
                    ("http://", "https://")
                ):
                    website = "https://" + website

                webbrowser.open(website)

                response = "Opening " + website

            else:

                response = "Please tell me the website name."

        # Random jokes
        elif "joke" in command:

            jokes = [
                "Why did the computer go to the doctor? Because it had a virus!",
                "Why do programmers prefer dark mode? Because light attracts bugs!",
                "Why was the computer cold? Because it left its Windows open!",
                "What is a computer's favourite snack? Microchips!"
            ]

            response = random.choice(jokes)

        # Basic questions
        elif "who are you" in command:

            response = "I am your personal AI voice assistant."

        elif "how are you" in command:

            response = "I am doing great. Thank you for asking!"

        elif "what can you do" in command:

            response = (
                "I can open websites, tell jokes, "
                "answer basic questions, search Google, "
                "set reminders, and tell you the date and time."
            )

        elif "thank you" in command:

            response = "You're welcome!"

        # Google search
        elif command.startswith("search"):

            topic = command.replace(
                "search", "", 1
            ).strip()

            if topic:

                webbrowser.open(
                    "https://www.google.com/search?q="
                    + quote_plus(topic)
                )

                response = "Searching Google for " + topic

            else:

                response = "Please tell me what you want to search."

        # Unknown command
        else:

            response = (
                "Sorry, I don't understand that command yet."
            )

        # Update GUI
        self.response_label.configure(text=response)

        self.status_label.configure(
            text="● Assistant is Ready",
            text_color="#22C55E"
        )

        self.mic_button.configure(
            state="normal",
            text="🎤 START LISTENING"
        )

        self.speak_in_background(response)

    # =====================================
    # REMINDER CALLBACK
    # =====================================

    def reminder_callback(self, task):

        try:
            self.after(
                0,
                lambda: self.trigger_reminder(task)
            )
        except Exception as error:
            print("Reminder callback error:", error)

    # =====================================
    # TRIGGER REMINDER
    # =====================================

    def trigger_reminder(self, task):

        message = "Reminder! It is time to " + task

        self.response_label.configure(
            text=message
        )

        self.status_label.configure(
            text="● Reminder Alert!",
            text_color="#EAB308"
        )

        self.speak_in_background(message)

    # =====================================
    # TEXT TO SPEECH
    # =====================================

    def speak_in_background(self, text):

        threading.Thread(
            target=self.speak,
            args=(text,),
            daemon=True
        ).start()

    def speak(self, text):

        try:

            with self.speech_lock:

                self.engine.say(text)
                self.engine.runAndWait()

        except Exception as error:

            print("Voice output error:", error)

    # =====================================
    # ERROR HANDLING
    # =====================================

    def show_error(self, message):

        self.response_label.configure(
            text=message
        )

        self.status_label.configure(
            text="● Assistant is Ready",
            text_color="#EAB308"
        )

        self.mic_button.configure(
            state="normal",
            text="🎤 START LISTENING"
        )

        self.speak_in_background(message)

    # =====================================
    # LIVE DATE AND TIME
    # =====================================

    def update_datetime(self):

        current = datetime.now().strftime(
            "%d %B %Y | %I:%M:%S %p"
        )

        self.datetime_label.configure(
            text=current
        )

        self.after(1000, self.update_datetime)


# =====================================
# RUN APPLICATION
# =====================================

if __name__ == "__main__":

    app = VoiceAssistantApp()
    app.mainloop()
