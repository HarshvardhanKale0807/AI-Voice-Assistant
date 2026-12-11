# AI Voice Assistant 🎙️

A Python-based AI Voice Assistant with a graphical user interface that can recognize voice commands, respond using text-to-speech, open websites, search Google, send emails, set reminders, fetch live weather information and answer basic general knowledge questions.

## Features

- **Voice Recognition:** Recognizes spoken commands using SpeechRecognition.
- **Text-to-Speech:** Responds using pyttsx3.
- **Graphical User Interface:** Built using CustomTkinter with a dark theme.
- **Website Automation:** Opens YouTube, Google, GitHub and custom websites.
- **Google Search:** Searches the web using voice commands.
- **Date and Time:** Provides current date and time.
- **Jokes:** Responds with random jokes.
- **Weather Information:** Fetches live weather data using OpenWeatherMap API.
- **Email Integration:** Sends emails through Gmail SMTP with user confirmation.
- **Voice Reminders:** Sets reminders with audible alerts.
- **General Knowledge:** Answers selected questions using a local knowledge base.
- **Custom Voice Commands:** Allows users to define commands in `commands.json` without modifying Python code.

## Technologies Used

- Python
- CustomTkinter
- SpeechRecognition
- PyAudio
- pyttsx3
- Requests
- OpenWeatherMap API
- SMTP and EmailMessage
- JSON
- python-dotenv

## Project Structure

```text
AI-Voice-Assistant/
│
├── main.py
├── commands.json
├── requirements.txt
├── README.md
├── .env
├── .gitignore
└── venv/
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/HarshvardhanKale0807/AI-Voice-Assistant.git
```

### 2. Open the project folder

```bash
cd AI-Voice-Assistant
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure environment variables

Create a `.env` file in the project root:

```env
WEATHER_API_KEY=your_openweathermap_api_key
EMAIL_ADDRESS=your_gmail_address
EMAIL_APP_PASSWORD=your_gmail_app_password
```

Use your own API credentials. Never upload your `.env` file to GitHub.

### 6. Run the application

```bash
python main.py
```

## Custom Voice Commands

The assistant supports user-defined commands through `commands.json`.

Example:

```json
{
    "custom_commands": [
        {
            "phrases": ["open college", "college"],
            "action": "open_url",
            "value": "https://www.google.com",
            "response": "Opening your college website."
        },
        {
            "phrases": ["who is my assistant"],
            "action": "say",
            "value": "I am your personal AI voice assistant.",
            "response": "Here is your answer."
        }
    ]
}
```

Supported actions:

- `open_url`: Opens a website.
- `say`: Speaks a custom response.

Add your own phrases and values to create additional commands.

## Example Voice Commands

| Voice command | Action |
|---|---|
| Hello | Greets the user |
| What is the time? | Tells current time |
| What is the date? | Tells current date |
| Open YouTube | Opens YouTube |
| Open Google | Opens Google |
| Search Python | Searches Google |
| Tell me a joke | Tells a random joke |
| Weather in Mumbai | Fetches weather information |
| Send an email | Starts email workflow |
| Remind me in 1 minute to study | Sets a reminder |
| Tell me about AI | Answers from local knowledge base |
| Open college | Executes a custom command |

## Privacy and Security

- Microphone audio is sent to Google's speech recognition service for voice transcription.
- Weather requests are sent to the OpenWeatherMap API.
- Email messages are sent through Gmail SMTP when the user confirms sending.
- API keys and email credentials are stored locally in `.env`.
- The `.env` file is excluded from Git using `.gitignore`.
- Custom commands are stored locally in `commands.json`.
- Avoid adding passwords, API keys or other sensitive information to public files.

## Current Limitations

- Speech recognition requires an internet connection when using Google's recognition service.
- Weather information requires a valid OpenWeatherMap API key.
- Email sending requires correctly configured Gmail SMTP credentials and an App Password.
- General knowledge answers come from a small rule-based local knowledge base; this is not a full AI chatbot.
- Voice recognition accuracy depends on microphone quality, background noise and pronunciation.

## Future Improvements

- Improve natural language understanding.
- Add more custom voice-command actions.
- Expand the general knowledge system.
- Add a command history and reminder management interface.
- Improve error handling and voice recognition accuracy.

## Author

**Harshvardhan Kale**

GitHub: https://github.com/HarshvardhanKale0807

---

*Built as a Python learning project to explore voice recognition, automation, APIs, GUI development and text-to-speech.*
