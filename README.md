# 🤖 Multi-Threaded LangGraph AI Chatbot

A conversational AI web application built with **Streamlit** and **LangGraph** featuring real-time token streaming, isolated multi-session conversation threads, and hybrid local-to-cloud model execution.

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.38%2B-FF4B4B?logo=streamlit&logoColor=white)
![LangGraph](https://img.shields.io/badge/LangGraph-Stateful_Agents-1C3C3C)
![Ollama](https://img.shields.io/badge/Ollama-Local_LLM-000000)

---

## ✨ Key Features

- **Real-Time Token Streaming:** Streams responses word-by-word directly into the chat interface using LangGraph's `stream_mode="messages"` paired with Streamlit's `st.write_stream`.
- **Multi-Threaded Session Management:** Generates a unique UUID (`thread_id`) for every conversation, allowing users to start fresh chats or switch between previous threads from the sidebar without losing context.
- **Stateful Graph Orchestration:** Uses LangGraph's `StateGraph` and `InMemorySaver` checkpointer to maintain isolated message histories across concurrent threads.
- **Hybrid Local & Cloud Inference:** Runs locally on GPU/CPU via **Ollama** (`qwen3:1.7b`) during development and automatically switches to a cloud LLM API via environment secrets when deployed on **Streamlit Community Cloud**.

---

## 🏗️ Architecture & How It Works

The application separates the user interface (`app.py`) from the graph execution engine (`backend.py`):

```text
┌───────────────────────────┐       CONFIG = {'configurable': {'thread_id': uuid}}
│      Streamlit UI         │ ────────────────────────────────────────────────────┐
│        (app.py)           │                                                     ▼
│                           │                                    ┌─────────────────────────────────┐
│ • Sidebar Thread Switcher │                                    │       LangGraph Backend         │
│ • Session State History   │                                    │         (backend.py)            │
│ • st.write_stream()       │ ◄─── AIMessageChunk stream ─────── │                                 │
└───────────────────────────┘      (stream_mode="messages")      │  START ──► chat_node ──► END    │
                                                                 │               │                 │
                                                                 │       InMemorySaver()           │
                                                                 └─────────────────────────────────┘
```

1. **State Definition:** `State` tracks conversation messages using `Annotated[list[BaseMessage], add_messages]`, ensuring new user prompts and assistant replies append cleanly to the active thread.
2. **Checkpointing:** `InMemorySaver` stores graph checkpoints keyed by `thread_id`. Clicking a thread ID in the sidebar retrieves its saved messages via `chatbot.get_state(config)` and repopulates the UI.
3. **Environment-Aware Model Routing:** At startup, `backend.py` checks for a cloud API key in `os.environ` (injected automatically by Streamlit Secrets in production). If absent, it defaults to your local Ollama server.

---

## 📁 Project Structure

```text
my-bot/
├── app.py              # Streamlit frontend UI, sidebar thread switcher, and streaming handler
├── backend.py          # LangGraph StateGraph, LLM initialization, and InMemorySaver checkpointer
├── requirements.txt    # Python package dependencies
├── .gitignore          # Excludes .env, virtual environments, and __pycache__
└── README.md           # Project documentation
```

---

## 🚀 Getting Started (Local Setup)

### 1. Prerequisites
- **Python 3.10** or higher
- **Ollama** installed locally with the `qwen3:1.7b` model pulled:
  ```bash
  ollama pull qwen3:1.7b
  ```

### 2. Clone the Repository
```bash
git clone [https://github.com/your-username/my-bot.git](https://github.com/your-username/my-bot.git)
cd my-bot
```

### 3. Create a Virtual Environment & Install Dependencies
**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 4. Run the Application
Ensure Ollama is running in the background, then launch Streamlit:
```bash
streamlit run app.py
```
The app will open in your browser at `http://localhost:8501`.

---

## ☁️ Deploying on Streamlit Community Cloud

Because Streamlit Community Cloud runs in a remote container without access to `localhost:11434`, configure a cloud LLM API key in your app settings:

1. Push your repository (`app.py`, `backend.py`, and `requirements.txt`) to GitHub.
2. Open [share.streamlit.io](https://share.streamlit.io), click **New app**, select your repository, and set the main file path to `app.py`.
3. Open **App Settings → Secrets** and add your cloud provider API key in TOML format (for example, using Groq or Google Gemini):
   ```toml
   GROQ_API_KEY = "gsk_your_api_key_here"
   ```
4. Save and reboot the app. `backend.py` will detect the secret automatically and route inference through the cloud API.

---

## 🔮 Future Enhancements

- **Persistent Database Storage:** Replace `InMemorySaver` with `SqliteSaver` or `PostgresSaver` so chat histories persist across server restarts.
- **Auto-Generated Thread Titles:** Summarize the first user prompt in each session to display readable conversation titles in the sidebar instead of raw UUID strings.
- **Document Q&A (RAG):** Add a file uploader in the sidebar to embed PDFs and query them through a dedicated retrieval node in LangGraph.
- **Tool Integration:** Extend the `StateGraph` with conditional tool-calling edges for web search and live data lookups.