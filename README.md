# Chatbot UI — Assignment Submission
### Qwen3-1.7B + FastAPI Backend + HTML/JS Frontend

---

## 📁 Project Structure

```
chatbot_assignment/
├── backend/
│   ├── main.py            ← FastAPI server (all endpoints)
│   └── requirements.txt   ← Python dependencies
└── frontend/
    └── index.html         ← Complete UI (open in browser)
```

---

## ✅ What Is Implemented

| Requirement | Status |
|---|---|
| FastAPI backend | ✅ |
| Python + Transformers + Qwen3-1.7B | ✅ |
| `POST /generate` endpoint | ✅ |
| Text input field | ✅ |
| Send button | ✅ |
| Conversation display (user + assistant) | ✅ |
| **Bonus 1**: Streaming via `/stream` endpoint (token by token) | ✅ |
| **Bonus 2**: Conversation memory (history passed each request) | ✅ |

---

## 🚀 How to Run — Step by Step

### Step 1 — Install Python dependencies

Open a terminal and run:

```bash
cd backend
pip install -r requirements.txt
```

> ⚠️ Make sure you have **Python 3.10+** installed.
> If you have a GPU, also install PyTorch with CUDA from https://pytorch.org/get-started/locally/

---

### Step 2 — Start the FastAPI backend

```bash
cd backend
uvicorn main:app --reload
```

You should see:
```
Loading model: Qwen/Qwen3-1.7B ...
Model loaded!
INFO:     Uvicorn running on http://127.0.0.1:8000
```

> ⏳ The first run will **download the model** from HuggingFace (~3.5GB). Be patient.
> After the first run it is cached locally and loads quickly.

---

### Step 3 — Open the frontend

Just open `frontend/index.html` in your browser.

- **Windows**: Double-click the file, or right-click → Open with → Chrome/Edge
- **Mac/Linux**: `open frontend/index.html` or drag into browser

No server needed for the frontend — it's a plain HTML file.

---

### Step 4 — Start chatting!

- Type a message and press **Enter** (or click the send button)
- Toggle **"Stream tokens"** ON/OFF to switch between streaming and normal mode
- Toggle **"Memory"** ON/OFF to switch conversation history on/off
- Click **"Clear chat"** to reset the conversation

---

## 🔗 API Endpoints

| Endpoint | Method | Description |
|---|---|---|
| `GET /` | GET | Health check |
| `POST /generate` | POST | Full response at once |
| `POST /stream` | POST | Streams tokens one by one |

### Example request body (`/generate` or `/stream`):
```json
{
  "prompt": "What is a neural network?",
  "temperature": 0.7,
  "max_new_tokens": 300,
  "history": [
    {"role": "user", "content": "Hello!"},
    {"role": "assistant", "content": "Hi! How can I help you?"}
  ]
}
```

---

## 🧠 How Conversation Memory Works (Bonus 2)

Every time you send a message, the UI also sends the full conversation history to the backend.

The backend builds the messages array like this:
```python
messages = [
    {"role": "system", "content": "You are a helpful assistant."},
    # ... all previous turns from history ...
    {"role": "user", "content": "your new message"}
]
```

This is exactly the pattern from `5_memory.py` from class, adapted for the API.

---

## 🌊 How Streaming Works (Bonus 1)

The `/stream` endpoint uses `TextIteratorStreamer` (from `9_fastapi_stream.py` in class).
The model generates in a background thread while the tokens are yielded to the HTTP response.
The frontend uses the browser `fetch` + `ReadableStream` API to read chunks as they arrive and appends them to the message bubble in real time.

---

## 🛑 Troubleshooting

| Problem | Fix |
|---|---|
| `Connection refused` | Make sure `uvicorn main:app --reload` is still running |
| `CORS error` in browser console | Already handled — backend allows all origins |
| Model download stuck | Check your internet connection; model is ~3.5GB |
| `CUDA out of memory` | Use a smaller model or reduce `max_new_tokens` |
| Running on CPU (slow) | Normal if no GPU. Set `max_new_tokens` to 100 for faster responses |
