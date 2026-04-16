# ⚡ IntelliReview — AI Code Quality & Bug Detection Tool

A local web app that uses Claude AI to review your code, detect bugs, suggest improvements, and rate quality.

## 🚀 Quick Start

### 1. Get an Anthropic API Key
Sign up at https://console.anthropic.com and create an API key.

### 2. Set Your API Key
```bash
# Mac/Linux
export ANTHROPIC_API_KEY=sk-ant-...

# Windows (PowerShell)
$env:ANTHROPIC_API_KEY="sk-ant-..."
```

### 3. Run the App
```bash
# Make script executable (Mac/Linux)
chmod +x start.sh
./start.sh

# Or manually:
pip install -r requirements.txt
uvicorn app:app --reload --port 8000
```

### 4. Open in Browser
Visit: http://localhost:8000

---

## 🔍 Features

- **AI Bug Detection** — Finds logic errors, security vulnerabilities, bad practices
- **Code Improvement Suggestions** — Performance, readability, architecture advice
- **Quality Score** — 0–100 score + A–F grade
- **Static Analysis** — Built-in Python analyzer (no external tools needed)
- **Multi-Language** — Python, JavaScript, TypeScript, Java
- **Sample Code** — Load buggy or good sample code to try it out

## 🛠 Tech Stack

- **Backend**: FastAPI + Python
- **AI**: Anthropic Claude (claude-sonnet-4)
- **Frontend**: Vanilla HTML/CSS/JS (no build step)
- **Static Analysis**: Built-in AST + regex patterns

## 📁 Project Structure

```
intellireview/
├── app.py              # FastAPI backend + API routes
├── requirements.txt    # Python dependencies
├── start.sh            # Easy startup script
├── README.md           # This file
└── templates/
    └── index.html      # Frontend UI
```

## ⌨️ Keyboard Shortcuts

- `Ctrl+Enter` (or `Cmd+Enter`) — Run review without clicking

---

Built as a junior developer project 🧑‍💻
