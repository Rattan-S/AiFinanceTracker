# Finance Tracker

A simple web app to track income and expenses, with an optional AI analysis feature powered by the Anthropic API.

## Features
- Add and delete income/expense transactions
- View your total income, expenses, and balance
- See spending broken down by category
- Get AI-powered spending tips (requires Anthropic API key)

## Tech Stack
- **Backend:** Python / Flask
- **Database:** SQLite with SQLAlchemy ORM
- **Frontend:** HTML, CSS, vanilla JavaScript

## Setup

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the app
python app.py

# 3. Open in browser
http://127.0.0.1:5000
```

## AI Feature
The app works fully without an API key. To enable AI analysis:
1. Get an API key at https://console.anthropic.com
2. Paste it into the "Anthropic API Key" field in the app

## Project Structure
```
finance-tracker/
├── app.py              # Flask backend and API routes
├── requirements.txt
├── templates/
│   └── index.html      # Frontend (HTML/CSS/JS)
└── instance/
    └── finance.db      # SQLite database (auto-created)
```
