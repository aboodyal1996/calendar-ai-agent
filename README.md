# 📅 Calendar AI Assistant (LangChain + Gemini + Google Calendar API)

An intelligent, bilingual (Arabic & English) AI Agent built with **LangChain (`langchain-classic`)**, **Google Gemini (`gemini-3.5-flash-lite`)**, and the **Google Calendar API**. This assistant manages your daily schedule through natural language conversations via an interactive **Gradio** web interface.

---

## ✨ Key Features

1. **Smart Event Booking (`book_event`)**: Schedule new meetings and events using natural language (e.g., *"Book an AI review meeting tomorrow at 4 PM"*), automatically resolving relative dates and times in the `Asia/Riyadh` timezone.
2. **Conflict & Availability Checking (`check_availability`)**: Inspect specific time windows to verify free slots and detect scheduling conflicts before booking.
3. **Flexible Event Cancellation (`cancel_event`)**: Cancel existing meetings either directly via `Event ID` or by searching the event's title and date.
4. **Automated Daily Reports (`generate_daily_report`)**: Fetch and summarize all scheduled events for any given day into a clean, structured agenda.
5. **Bilingual Conversational UI**: Built with Gradio (`gr.ChatInterface`) supporting session memory and seamless interaction in both Arabic and English.

---

## 🏗️ Project Architecture

```text
calendar-ai-assistant/
├── app.py               # Gradio web interface & chat history management
├── agent.py             # LangChain classic tool-calling agent & Gemini LLM setup
├── calendar_tools.py    # Custom LangChain @tool wrappers for Google Calendar API
├── requirements.txt     # Python dependencies (including langchain-classic)
├── .gitignore           # Excludes sensitive credentials (.env, credentials.json, token.json)
└── README.md            # Project documentation
```

---

## 🛠️ Tech Stack

* **Framework**: LangChain (`langchain`, `langchain-classic`, `langchain-google-genai`, `langchain-core`)
* **LLM**: Google Gemini (`gemini-3.5-flash-lite`)
* **External API**: Google Calendar API v3 (`google-api-python-client`, `google-auth-oauthlib`)
* **Frontend UI**: Gradio
* **Language**: Python 3.12+

---

## 🚀 Setup & Installation

### 1. Clone the Repository
```bash
git clone [https://github.com/aboodyal1996/calendar-ai-assistant.git](https://github.com/aboodyal1996/calendar-ai-assistant.git)
cd calendar-ai-assistant
```

### 2. Create & Activate a Virtual Environment
**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies
Ensure `langchain-classic` is included in your `requirements.txt` (used in `agent.py` via `from langchain_classic.agents import create_tool_calling_agent, AgentExecutor`), then run:
```bash
pip install -r requirements.txt
```

### 4. Configure Google Calendar & Gemini API Credentials
1. **Google Cloud Console**:
   * Create a project and enable the **Google Calendar API**.
   * Configure the **OAuth consent screen** (External) and add your email under **Test users**.
   * Create **OAuth 2.0 Client ID** credentials for a **Desktop app**, download the JSON file, rename it to `credentials.json`, and place it in the root directory.
2. **Environment Variables**:
   * Create a `.env` file in the root directory and add your Gemini API key:
   ```env
   GOOGLE_API_KEY=your_gemini_api_key_here
   ```

### 5. Run the Application
```bash
python app.py
```
Open your browser at the local Gradio URL shown in the terminal (e.g., `http://127.0.0.1:7860`). On the first run, a browser window will prompt you to authorize Google Calendar access and generate `token.json` locally.

---

## 💬 Example Prompts

* *"Do I have any meetings tomorrow between 10:00 AM and 2:00 PM?"*
* *"Book a project sync meeting tomorrow at 4:00 PM for 1 hour."*
* *"Generate my daily schedule report for today."*
* *"Cancel the project sync meeting scheduled for tomorrow."*
* *"هل لدي أي اجتماعات غداً بين الساعة 10 صباحاً و 2 ظهراً؟"*