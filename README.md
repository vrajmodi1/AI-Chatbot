# AI Chatbot (Flask + Gemini)

Web chat UI built with Flask. User messages are grounded with simple keyword retrieval from `knowledge.txt`, then answered with the Google Gemini API. Saying things like “demo”, “join”, or “enroll” starts a short flow to collect name and phone; leads can be appended to Google Sheets and viewed under `/leads`.

## Features

- Chat UI (`/`)
- Gemini-powered replies grounded on local knowledge file
- Lead capture (name, Indian 10-digit mobile) after demo/join/enroll intents
- Optional Google Sheets logging via service account
- Health/config summary at `/status`

## Requirements

- Python 3
- Dependencies: see `requirements.txt`

## Setup

1. Clone the repo and create a virtual environment (recommended).
2. Copy `.env.example` to `.env` if you add one, or set variables directly:
   - `GEMINI_API_KEY` — required for AI replies
   - `GOOGLE_SHEET_NAME` — spreadsheet name (default: `Chatbot Leads`)
   - `GOOGLE_CREDENTIALS_FILE` — path to service account JSON (default: `credentials.json`)
   - `APP_TIMEZONE` — e.g. `Asia/Kolkata`
   - `PORT` — optional (default `5000`)
3. Place `credentials.json` locally for Sheets (do **not** commit it).
4. Edit `knowledge.txt` with your FAQs/info.
5. Run: `python app.py`

## Security note

Keep API keys and `credentials.json` out of git. Add `credentials.json` to `.gitignore` if it isn’t already.

## License

Add a license if you want others to reuse the code.
