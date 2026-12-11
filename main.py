
import json
import re
import os
import random
import threading
import webbrowser
import smtplib
import requests

import customtkinter as ctk
import speech_recognition as sr
import pyttsx3

from dotenv import load_dotenv
from datetime import datetime
from urllib.parse import quote_plus
from email.message import EmailMessage


# =====================================
# SETTINGS
# =====================================

load_dotenv()

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class VoiceAssistantApp(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("AI Voice Assistant")
        self.geometry("1000x650")
        self.minsize(850, 550)

        # Speech recognition
        self.recognizer = sr.Recognizer()
        self.recognizer.energy_threshold = 200
        self.recognizer.dynamic_energy_threshold = True
        self.recognizer.pause_threshold = 1.0

        # Text to speech
        self.engine = pyttsx3.init()
        self.engine.setProperty("rate", 170)
        self.engine.setProperty("volume", 1.0)

        self.speech_lock = threading.Lock()

        # API credentials
        self.weather_api_key = os.getenv("WEATHER_API_KEY")
        self.email_address = os.getenv("EMAIL_ADDRESS")
        self.email_app_password = os.getenv("EMAIL_APP_PASSWORD")

        # Email workflow
        self.email_state = None
        self.email_draft = {}

        # Reminders
        self.reminders = []

        self.number_words = {
            "one": 1, "two": 2, "three": 3,
            "four": 4, "five": 5, "six": 6,
            "seven": 7, "eight": 8, "nine": 9,
            "ten": 10, "fifteen": 15,
            "twenty": 20, "thirty": 30,
            "forty": 40, "fifty": 50,
            "sixty": 60
        }

        self.create_gui()
        self.update_datetime()

    # =====================================
    # GUI
    # =====================================

    def create_gui(self):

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

        self.status_label = ctk.CTkLabel(
            self.main_frame,
            text="● Assistant is Ready",
            font=("Arial", 16),
            text_color="#22C55E"
        )
        self.status_label.pack(pady=25)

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

        self.response_label = ctk.CTkLabel(
            self.main_frame,
            text="Hello! How can I help you today?",
            font=("Arial", 18),
            wraplength=700
        )
        self.response_label.pack(pady=20)

        self.datetime_label = ctk.CTkLabel(
            self.main_frame,
            text="",
            font=("Arial", 16),
            text_color="gray"
        )
        self.datetime_label.pack(pady=15)

    # =====================================
    # VOICE INPUT
    # =====================================

    def start_assistant(self):

        self.mic_button.configure(
            state="disabled",
            text="LISTENING..."
        )

        self.status_label.configure(
            text="● Listening...",
            text_color="#EAB308"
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
                lambda: self.show_error("No speech detected.")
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
                lambda: self.show_error(
                    "Speech service error: " + str(error)
                )
            )

        except Exception as error:
            self.after(
                0,
                lambda: self.show_error(
                    "Microphone error: " + str(error)
                )
            )

    # =====================================
    # CUSTOM VOICE COMMANDS
    # =====================================

    def load_custom_commands(self):

        try:
            file_path = os.path.join(
                os.path.dirname(os.path.abspath(__file__)),
                "commands.json"
            )

            print("Loading commands from:", file_path)

            with open(file_path, "r", encoding="utf-8") as file:
                data = json.load(file)

            commands = data.get("custom_commands", [])

            if not isinstance(commands, list):
                print("Invalid custom_commands format.")
                return []

            return commands

        except FileNotFoundError:
            print("commands.json file not found.")
            return []

        except json.JSONDecodeError as error:
            print("Invalid JSON format:", error)
            return []

        except Exception as error:
            print("Error loading custom commands:", error)
            return []

    def execute_custom_command(self, command):

        def normalize(text):
            text = re.sub(
                r"[^a-z0-9\s]", " ", text.lower()
            )
            return re.sub(r"\s+", " ", text).strip()

        normalized_command = normalize(command)

        print("Checking custom commands...")
        print("Normalized command:", normalized_command)

        custom_commands = self.load_custom_commands()

        print("Commands loaded:", len(custom_commands))

        for item in custom_commands:

            if not isinstance(item, dict):
                continue

            phrases = item.get("phrases", [])

            if not isinstance(phrases, list):
                continue

            for phrase in phrases:

                if not isinstance(phrase, str):
                    continue

                normalized_phrase = normalize(phrase)

                print("Checking phrase:", normalized_phrase)

                if normalized_phrase == normalized_command:

                    print("CUSTOM COMMAND MATCHED!")

                    action = item.get("action")
                    value = item.get("value", "")
                    response = item.get(
                        "response",
                        "Custom command executed."
                    )

                    # Open website
                    if action == "open_url":

                        if not isinstance(value, str) or not value.startswith(
                            ("https://", "http://")
                        ):
                            return "Invalid website URL."

                        webbrowser.open(value)
                        return response

                    # Speak custom text
                    elif action == "say":

                        return (
                            value if isinstance(value, str)
                            else response
                        )

                    else:
                        return "Unknown custom command action."

        print("No custom command matched.")
        return None

    # =====================================
    # COMMAND PROCESSING
    # =====================================

    def process_command(self, command):

        command = command.lower().strip()
        print("Processing:", command)

        # Continue email conversation
        if self.email_state:
            self.handle_email_step(command)
            return

        # Check custom commands first
        custom_response = self.execute_custom_command(command)

        if custom_response is not None:
            self.update_response(custom_response)
            return

        # Start email
        if any(
            phrase in command
            for phrase in [
                "send an email",
                "send email",
                "compose an email",
                "write an email"
            ]
        ):
            self.begin_email()
            return

        # Weather
        city = self.get_city_from_command(command)

        if city:
            self.start_weather_lookup(city)
            return

        response = ""

        # Greeting
        if any(
            word in command.split()
            for word in ["hello", "hi", "hey"]
        ):
            response = "Hello! How can I help you today?"

        # Reminder
        elif (
            "remind me" in command
            or "set a reminder" in command
            or "set reminder" in command
        ):
            response = self.set_reminder(command)

        # Time
        elif "time" in command:

            current_time = datetime.now().strftime("%I:%M %p")
            response = "The current time is " + current_time

        # Date
        elif "date" in command or "today" in command:

            current_date = datetime.now().strftime("%d %B %Y")
            response = "Today's date is " + current_date

        # Websites
        elif "open youtube" in command:

            webbrowser.open("https://www.youtube.com")
            response = "Opening YouTube."

        elif "open google" in command:

            webbrowser.open("https://www.google.com")
            response = "Opening Google."

        elif "open github" in command:

            webbrowser.open("https://github.com")
            response = "Opening GitHub."

        elif command.startswith("open website"):

            website = command.replace(
                "open website", "", 1
            ).strip()

            if website:

                if not website.startswith(("http://", "https://")):
                    website = "https://" + website

                webbrowser.open(website)
                response = "Opening " + website

            else:
                response = "Please tell me the website name."

        # Jokes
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
                "search Google, set reminders, check weather, "
                "send emails, and answer general knowledge questions."
            )

        elif "thank you" in command:

            response = "You're welcome!"

        # Google search
        elif command.startswith("search"):

            topic = command.replace("search", "", 1).strip()

            if topic:
                webbrowser.open(
                    "https://www.google.com/search?q="
                    + quote_plus(topic)
                )
                response = "Searching Google for " + topic

            else:
                response = "Please tell me what you want to search."

        # General Knowledge + NLP
        else:

            response = self.answer_general_question(command)

            if response is None:
                response = (
                    "Sorry, I don't know the answer "
                    "to that question yet."
                )

        self.update_response(response)

    # =====================================
    # EMAIL INTEGRATION
    # =====================================

    def begin_email(self):

        if not self.email_address or not self.email_app_password:
            self.show_error(
                "Email settings are missing. "
                "Check your .env file."
            )
            return

        self.email_draft = {}
        self.email_state = "recipient"

        self.respond_and_listen(
            "Who should I send the email to? "
            "Please say the full email address."
        )

    def handle_email_step(self, command):

        command = command.strip()

        if command.lower() in {
            "cancel", "cancel email", "stop"
        }:

            self.email_state = None
            self.email_draft = {}

            self.respond_and_listen(
                "Email cancelled. Nothing was sent."
            )
            return

        # Recipient
        if self.email_state == "recipient":

            recipient = command.lower()
            recipient = recipient.replace(" at ", "@")
            recipient = recipient.replace(" dot ", ".")
            recipient = recipient.replace(" ", "")

            if not re.fullmatch(
                r"[^@\s]+@[^@\s]+\.[^@\s]+",
                recipient
            ):

                self.respond_and_listen(
                    "Invalid email address. Please say it again."
                )
                return

            self.email_draft["recipient"] = recipient
            self.email_state = "subject"

            self.respond_and_listen(
                "What is the subject of the email?"
            )
            return

        # Subject
        if self.email_state == "subject":

            self.email_draft["subject"] = command
            self.email_state = "body"

            self.respond_and_listen(
                "What message would you like to send?"
            )
            return

        # Message
        if self.email_state == "body":

            self.email_draft["body"] = command
            self.email_state = "confirmation"

            confirmation = (
                f"Send an email to {self.email_draft['recipient']}. "
                f"Subject: {self.email_draft['subject']}. "
                f"Message: {self.email_draft['body']}. "
                "Say yes to send or no to cancel."
            )

            self.respond_and_listen(confirmation)
            return

        # Confirmation
        if self.email_state == "confirmation":

            if command.lower() in {
                "yes", "yes send", "confirm", "send it"
            }:

                draft = self.email_draft.copy()

                self.email_state = None
                self.email_draft = {}

                self.response_label.configure(
                    text="Sending your email..."
                )

                self.status_label.configure(
                    text="● Sending email...",
                    text_color="#EAB308"
                )

                self.mic_button.configure(
                    state="disabled",
                    text="SENDING EMAIL..."
                )

                threading.Thread(
                    target=self.send_email,
                    args=(draft,),
                    daemon=True
                ).start()

            elif command.lower() in {
                "no", "no cancel", "cancel"
            }:

                self.email_state = None
                self.email_draft = {}

                self.respond_and_listen(
                    "Email cancelled. Nothing was sent."
                )

            else:

                self.respond_and_listen(
                    "Please say yes to send or no to cancel."
                )

    def respond_and_listen(self, message):

        self.response_label.configure(text=message)

        self.status_label.configure(
            text="● Waiting for your response...",
            text_color="#EAB308"
        )

        self.mic_button.configure(
            state="normal",
            text="🎤 CONTINUE"
        )

        self.speak_in_background(message)

    def send_email(self, draft):

        try:

            message = EmailMessage()

            message["From"] = self.email_address
            message["To"] = draft["recipient"]
            message["Subject"] = draft["subject"]

            message.set_content(draft["body"])

            with smtplib.SMTP_SSL(
                "smtp.gmail.com",
                465,
                timeout=20
            ) as server:

                server.login(
                    self.email_address,
                    self.email_app_password
                )

                server.send_message(message)

            self.after(
                0,
                lambda: self.email_send_result(
                    "Your email was sent successfully!",
                    True
                )
            )

        except smtplib.SMTPAuthenticationError:

            self.after(
                0,
                lambda: self.email_send_result(
                    "Gmail authentication failed. "
                    "Check your email and App Password.",
                    False
                )
            )

        except (smtplib.SMTPException, OSError) as error:

            self.after(
                0,
                lambda: self.email_send_result(
                    "Unable to send email: " + str(error),
                    False
                )
            )

        except Exception as error:

            self.after(
                0,
                lambda: self.email_send_result(
                    "Unexpected email error: " + str(error),
                    False
                )
            )

    def email_send_result(self, message, success):

        self.response_label.configure(text=message)

        self.status_label.configure(
            text="● Email sent successfully" if success
            else "● Email failed",
            text_color="#22C55E" if success
            else "#EAB308"
        )

        self.mic_button.configure(
            state="normal",
            text="🎤 START LISTENING"
        )

        self.speak_in_background(message)

    # =====================================
    # WEATHER API
    # =====================================

    def get_city_from_command(self, command):

        patterns = [
            r"^(?:what(?:'s| is)\s+)?(?:the\s+)?weather(?:\s+like)?\s+(?:in|for)\s+(.+)$",
            r"^tell me\s+(?:the\s+)?weather(?:\s+like)?\s+(?:in|for)\s+(.+)$",
            r"^weather\s+(.+)$"
        ]

        for pattern in patterns:

            match = re.match(pattern, command)

            if match:

                city = match.group(1).strip(" .?!")

                if city and city not in {
                    "today", "now", "tomorrow"
                }:
                    return city

        return None

    def start_weather_lookup(self, city):

        if not self.weather_api_key:
            self.show_error("Weather API key not found.")
            return

        self.status_label.configure(
            text=f"● Getting weather for {city.title()}...",
            text_color="#EAB308"
        )

        self.response_label.configure(
            text=f"Checking weather in {city.title()}..."
        )

        self.mic_button.configure(
            state="disabled",
            text="CHECKING WEATHER..."
        )

        threading.Thread(
            target=self.fetch_weather,
            args=(city,),
            daemon=True
        ).start()

    def fetch_weather(self, city):

        url = "https://api.openweathermap.org/data/2.5/weather"

        params = {
            "q": city,
            "appid": self.weather_api_key,
            "units": "metric"
        }

        try:

            result = requests.get(
                url,
                params=params,
                timeout=15
            )

            if result.status_code == 401:
                message = "Weather API key was rejected."
                self.after(0, lambda: self.show_error(message))
                return

            if result.status_code == 404:
                message = f"City {city} was not found."
                self.after(0, lambda: self.show_error(message))
                return

            result.raise_for_status()

            data = result.json()

            city_name = data.get("name", city.title())
            country = data.get("sys", {}).get("country", "")

            temperature = data["main"]["temp"]
            feels_like = data["main"]["feels_like"]
            humidity = data["main"]["humidity"]

            description = data["weather"][0]["description"].capitalize()

            wind_speed = data.get("wind", {}).get("speed", 0)

            location = (
                f"{city_name}, {country}"
                if country else city_name
            )

            message = (
                f"Weather in {location}: {description}. "
                f"Temperature is {temperature:.1f} degrees Celsius. "
                f"Feels like {feels_like:.1f} degrees. "
                f"Humidity is {humidity} percent. "
                f"Wind speed is {wind_speed} meters per second."
            )

            self.after(
                0,
                lambda: self.show_weather_result(message)
            )

        except requests.exceptions.RequestException as error:

            self.after(
                0,
                lambda: self.show_error(
                    "Weather service error: " + str(error)
                )
            )

        except (KeyError, IndexError, ValueError):

            self.after(
                0,
                lambda: self.show_error(
                    "Unexpected weather response."
                )
            )

    def show_weather_result(self, message):

        self.response_label.configure(text=message)

        self.status_label.configure(
            text="● Weather updated successfully",
            text_color="#22C55E"
        )

        self.mic_button.configure(
            state="normal",
            text="🎤 START LISTENING"
        )

        self.speak_in_background(message)

    # =====================================
    # REMINDERS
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
                "Please say: Remind me in 10 seconds "
                "to drink water."
            )

        amount_text = match.group(1)
        unit = match.group(2)
        task = match.group(3).strip()

        if amount_text.isdigit():
            amount = int(amount_text)
        else:
            amount = self.number_words.get(amount_text, 0)

        if amount <= 0 or not task:
            return "Please provide a valid reminder."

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

    def reminder_callback(self, task):

        try:
            self.after(
                0,
                lambda: self.trigger_reminder(task)
            )
        except Exception as error:
            print("Reminder callback error:", error)

    def trigger_reminder(self, task):

        message = "Reminder! It is time to " + task

        self.response_label.configure(text=message)

        self.status_label.configure(
            text="● Reminder Alert!",
            text_color="#EAB308"
        )

        self.speak_in_background(message)

    # =====================================
    # RESPONSE AND SPEECH
    # =====================================

    def update_response(self, response):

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

        self.response_label.configure(text=message)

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
    # GENERAL KNOWLEDGE + BASIC NLP
    # =====================================

    def answer_general_question(self, command):

        command = command.lower().strip()
        command = re.sub(r"[^a-z0-9\s]", " ", command)
        command = re.sub(r"\s+", " ", command).strip()

        knowledge_base = {

            "artificial intelligence": {
                "aliases": ["artificial intelligence", "ai"],
                "answer": (
                    "Artificial Intelligence is a branch of computer science "
                    "that enables machines to perform tasks that normally "
                    "require human intelligence."
                )
            },

            "machine learning": {
                "aliases": ["machine learning", "ml"],
                "answer": (
                    "Machine Learning is a branch of artificial intelligence "
                    "that allows computers to learn from data and make predictions."
                )
            },

            "python": {
                "aliases": ["python programming language", "python"],
                "answer": (
                    "Python is a popular high-level programming language "
                    "used in AI, machine learning, web development and automation."
                )
            },

            "deep learning": {
                "aliases": ["deep learning"],
                "answer": (
                    "Deep Learning is a part of machine learning that uses "
                    "neural networks with multiple layers."
                )
            },

            "data science": {
                "aliases": ["data science"],
                "answer": (
                    "Data Science is the field of collecting, processing and "
                    "analysing data to find useful insights."
                )
            },

            "computer": {
                "aliases": ["computer"],
                "answer": (
                    "A computer is an electronic device that accepts data, "
                    "processes it and produces useful information."
                )
            },

            "internet": {
                "aliases": ["internet"],
                "answer": (
                    "The Internet is a global network that connects computers "
                    "and allows people to share information."
                )
            },

            "india": {
                "aliases": ["india"],
                "answer": (
                    "India is a country in South Asia. Its capital is New Delhi."
                )
            },

            "solar system": {
                "aliases": ["solar system"],
                "answer": (
                    "The solar system consists of the Sun and all the planets "
                    "and other objects that orbit around it."
                )
            },

            "navi mumbai": {
                "aliases": ["navi mumbai"],
                "answer": (
                    "Navi Mumbai is a planned city in Maharashtra, India."
                )
            }
        }

        filler_phrases = [
            "can you tell me about",
            "could you tell me about",
            "i want to know about",
            "give me information about",
            "tell me something about",
            "please explain",
            "explain to me",
            "can you explain",
            "tell me about",
            "what is",
            "what are",
            "who is",
            "define",
            "explain",
            "please",
            "about"
        ]

        cleaned_command = command

        for phrase in filler_phrases:
            cleaned_command = re.sub(
                r"\b" + re.escape(phrase) + r"\b",
                " ",
                cleaned_command
            )

        cleaned_command = re.sub(
            r"\s+", " ", cleaned_command
        ).strip()

        for topic, details in knowledge_base.items():

            for alias in details["aliases"]:

                matched = re.search(
                    r"\b" + re.escape(alias) + r"\b",
                    cleaned_command
                )

                if matched:
                    return details["answer"]

        print("No knowledge-base topic matched:", cleaned_command)
        return None

    # =====================================
    # DATE AND TIME
    # =====================================

    def update_datetime(self):

        current = datetime.now().strftime(
            "%d %B %Y | %I:%M:%S %p"
        )

        self.datetime_label.configure(text=current)

        self.after(1000, self.update_datetime)


# =====================================
# RUN APPLICATION
# =====================================

if __name__ == "__main__":

    app = VoiceAssistantApp()
    app.mainloop()
