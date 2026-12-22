# 🎙️ Voice Agent — AI-Powered Desktop Assistant

An AI-powered voice assistant built with Python that helps users interact with their computer using voice commands. The project combines speech recognition, natural language understanding, browser automation, and text-to-speech to create a hands-free desktop experience.

## 🚀 Features

- **Voice Input:** Capture and process voice commands.
- **Speech-to-Text:** Convert spoken instructions into text using a speech recognition model.
- **Intent Detection:** Identify the user's intent and determine the appropriate action.
- **Browser Automation:** Perform browser-related tasks, such as opening Chrome and searching for products on websites.
- **Text Input Automation:** Automate text entry for supported desktop workflows.
- **Text-to-Speech:** Provide spoken responses to the user.
- **Modular Architecture:** Separate modules for speech recognition, intent processing, browser control, commands, and speech output.
- **Environment Configuration:** Manage API keys and configuration through environment variables.

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core application logic |
| Groq API | AI and speech-related model integration, where configured |
| Whisper | Speech-to-text model support |
| Browser Automation | Browser interaction and web tasks |
| Text-to-Speech (TTS) | Voice responses |
| Python-dotenv | Environment variable management |
| Git & GitHub | Version control and source code management |
| MCP Server |
*The exact providers and models used depend on the project's configuration.*

## 📂 Project Structure

```text
voice_agent/
├── core/
│   ├── browser.py       # Browser automation
│   ├── commands.py      # Command execution
│   ├── intent.py        # Intent detection
│   ├── stt.py           # Speech-to-text
│   ├── text_input.py    # Text input automation
│   └── tts.py           # Text-to-speech
├── config.py            # Application configuration
├── diagnose.py          # Diagnostics and troubleshooting
├── main.py              # Application entry point
├── requirements.txt     # Python dependencies
├── .env.example         # Example environment configuration
└── README.md            # Project documentation
```

## ⚙️ Installation

### 1. Clone the Repository

```bash
git clone https://github.com/hbishtn/AutoMo.git
cd AutoMo/voice_agent
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file using `.env.example` as a reference.

Add the API keys and settings required by `config.py`. Keep your actual API keys private and never commit the `.env` file to GitHub.

### 5. Run the Voice Agent

```bash
python main.py
```

## 💡 Example Use Cases

- Open a web browser using a voice command.
- Search for a product on an online shopping website.
- Convert speech into text and identify the intended action.
- Execute supported desktop commands through a voice-driven workflow.
- Receive spoken responses from the assistant.

*Available commands depend on the implemented command handlers and application configuration.*

## 🔐 Security

- Store API keys in environment variables.
- Keep `.env` out of version control.
- Do not share API credentials in logs, screenshots, or public repositories.
- Review automated actions before using the assistant for sensitive operations.
- 
## Workflow

Voice Input: The user gives a command through the microphone.
Speech Recognition: The STT module converts the voice command into text.
Intent Detection: The intent module identifies what action the user wants.
Command Execution: The command handler processes the request and calls the required functionality.
Browser or Desktop Automation: Supported actions are performed using browser automation or text input automation.
Voice Response: The TTS module generates a spoken response.
## 🔮 Future Improvements

- Add more desktop and browser commands.
- Improve intent recognition and error handling.
- Add conversation history and contextual follow-up commands.
- Improve response speed and speech recognition accuracy.
- Introduce configurable voice and language settings.
- Add automated tests and continuous integration.

## 👨‍💻 Developer

**Himanshu Bisht**

GitHub: [@hbishtn](https://github.com/hbishtn)

---

⭐ If you find this project interesting, consider giving the repository a star!
