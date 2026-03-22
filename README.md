# 🤖 Mini-RAG Telegram Bot

A lightweight GenAI bot that answers user questions over **Telegram** using **Retrieval-Augmented Generation (RAG)**.

---

## 🏗️ System Architecture

```
User (Telegram)
      │
      ▼
Telegram Bot API  (python-telegram-bot)
      │
      ▼
app.py  ──► /ask, /help, /start, /history handlers
      │
      ▼
rag_engine.py
  ├── SentenceTransformer (all-MiniLM-L6-v2) → Embed query & chunks
  ├── SQLite DB (db/embeddings.db)            → Store & search embeddings
  └── Ollama / llama3.2:1b (local LLM)            → Generate grounded answer
      │
      ▼
Reply sent back to Telegram user
```

---

## 🚀 How to Run Locally

### Prerequisites
- Python 3.10+
- [Ollama](https://ollama.com/download) installed

### 1. Pull the LLM model (once)
```bash
ollama pull llama3.2:1b
```

### 2. Install Python dependencies
```bash
pip install -r requirements.txt
```

### 3. Set your Telegram Bot Token
- Open Telegram → search **@BotFather** → `/newbot`
- Copy the token and paste it in `app.py`:
```python
BOT_TOKEN = "7xxxxxxxxx:AAH..."
```

### 4. Start Ollama (in a separate terminal)
```bash
ollama serve
```

### 5. Run the bot
```bash
python app.py
```

### 6. Test on Telegram
Search your bot's username → press Start → try the commands below!

---

## 🤖 Bot Commands

| Command | Description |
|---|---|
| `/start` | Welcome message |
| `/ask <question>` | Ask a question from the knowledge base |
| `/history` | See your last 3 questions |
| `/help` | Show usage help |

**Example:**
```
/ask What is the annual leave policy?
/ask How do I make pasta aglio e olio?
/ask What is overfitting in machine learning?
```

---

## 🧠 Models Used

| Component | Model | Size |
|---|---|---|
| Embeddings | `all-MiniLM-L6-v2` (sentence-transformers) | ~80 MB |
| LLM | `llama3.2:1b` via Ollama (runs locally) | ~4 GB |

> No OpenAI API key required — 100% local!

---

## 📂 Knowledge Base Topics

| File | Topic |
|---|---|
| `company_policy.md` | Work hours, leave, remote work, conduct |
| `tech_faq.md` | Python, ML, APIs, Docker, RAG |
| `recipes.md` | Scrambled eggs, pasta, smoothie, avocado toast |
| `python_tips.md` | List comprehensions, f-strings, venvs, etc. |
| `data_science.md` | Preprocessing, overfitting, metrics, CV |

---

## ✨ Features Implemented

- [x] Full RAG pipeline (chunk → embed → retrieve → generate)
- [x] SQLite vector storage (no external vector DB needed)
- [x] Cosine similarity retrieval
- [x] Query caching (avoid re-computing seen queries) ⭐ Bonus
- [x] Per-user message history (last 3 queries) ⭐ Bonus
- [x] Source document attribution in every reply ⭐ Bonus
- [x] Graceful error handling (Ollama not running, empty query, etc.)

---

## 📁 Project Structure

```
MiniChatbot/
├── app.py                  ← Telegram bot + command handlers
├── rag_engine.py           ← RAG pipeline (embed, retrieve, answer)
├── requirements.txt        ← Python dependencies
├── README.md               ← This file
├── knowledge_base/
│   ├── company_policy.md
│   ├── tech_faq.md
│   ├── recipes.md
│   ├── python_tips.md
│   └── data_science.md
└── db/
    └── embeddings.db       ← Auto-created SQLite DB
```
