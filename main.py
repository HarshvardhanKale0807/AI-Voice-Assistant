
import pyttsx3
import customtkinter as ctk
import speech_recognition as sr
import threading
from datetime import datetime


# Application theme
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class VoiceAssistantApp(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("AI Voice Assistant")
        self.geometry("1000x650")
        self.minsize(850, 550)

        # Initialize speech recognizer
        self.recognizer = sr.Recognizer()

        # Initialize text-to-speech
        self.engine = pyttsx3.init()
        self.engine.setProperty("rate", 170)
        self.engine.setProperty("volume", 1.0)

        # Heading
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

        # Main frame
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

        # Status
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

        # Recognized speech
        self.response_label = ctk.CTkLabel(
            self.main_frame,
            text="Hello! How can I help you today?",
            font=("Arial", 18),
            wraplength=700
        )
        self.response_label.pack(pady=20)

        # Date and time
        self.datetime_label = ctk.CTkLabel(
            self.main_frame,
            text="",
            font=("Arial", 16),
            text_color="gray"
        )
        self.datetime_label.pack(pady=15)

        self.update_datetime()

    # Start voice recognition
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

    # Capture and recognize voice
    def listen_voice(self):

        try:
            with sr.Microphone() as source:

                self.recognizer.adjust_for_ambient_noise(
                    source,
                    duration=1
                )

                audio = self.recognizer.listen(
                    source,
                    timeout=10,
                    phrase_time_limit=8
                )

            command = self.recognizer.recognize_google(
                audio,
                language="en-IN"
            )

            self.after(
                0,
                lambda: self.show_result(command)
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
                    "Error: " + str(error)
                )
            )

    # Display recognized speech
    def show_result(self, command):

        self.response_label.configure(
            text="You said: " + command
        )

        self.status_label.configure(
            text="● Voice recognized successfully",
            text_color="#22C55E"
        )

        self.mic_button.configure(
            state="normal",
            text="🎤 START LISTENING"
        )

        self.speak("I heard you say " + command)

    # Display errors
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

        self.speak(message)

    # Text to speech
    def speak(self, text):

        self.engine.say(text)
        self.engine.runAndWait()

    # Live date and time
    def update_datetime(self):

        current = datetime.now().strftime(
            "%d %B %Y | %I:%M:%S %p"
        )

        self.datetime_label.configure(
            text=current
        )

        self.after(1000, self.update_datetime)


if __name__ == "__main__":

    app = VoiceAssistantApp()
    app.mainloop()
