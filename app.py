import requests
import re
from flask import Flask, request, jsonify, render_template

# =========================
# CONFIG
# =========================
GEMINI_API_KEY = "AIzaSyBPZjmbWEMygKICKzssWBE9q0QqDhLAjNU"

app = Flask(__name__)

# =========================
# STATE
# =========================
user_state = {}
leads = []

# =========================
# GOOGLE SHEETS
# =========================
import gspread
from oauth2client.service_account import ServiceAccountCredentials

scope = [
    "https://spreadsheets.google.com/feeds",
    "https://www.googleapis.com/auth/drive"
]

creds = ServiceAccountCredentials.from_json_keyfile_name("credentials.json", scope)
client = gspread.authorize(creds)
sheet = client.open("Chatbot Leads").sheet1

# =========================
# RETRIEVAL
# =========================
def get_relevant_info(question, knowledge):
    lines = knowledge.lower().split("\n")
    relevant = []

    keyword_map = {
        "fees": ["fee", "fees", "price", "cost"],
        "course": ["course", "courses"],
        "demo": ["demo", "trial", "class"],
        "timing": ["time", "schedule"]
    }

    words = question.lower().split()

    expanded = set(words)
    for key, values in keyword_map.items():
        if key in words:
            expanded.update(values)

    for line in lines:
        for word in expanded:
            if word in line:
                relevant.append(line)
                break

    return "\n".join(relevant[:5])

# =========================
# GEMINI AI
# =========================
def ask_ai(question, relevant_info):
    import requests

    if not relevant_info.strip():
        return "I'm not sure about that."

    url = f"https://generativelanguage.googleapis.com/v1/models/gemini-2.5-flash:generateContent?key={GEMINI_API_KEY}"

    payload = {
        "contents": [
            {
                "role": "user",
                "parts": [
                    {
                        "text": f"""
You are a helpful assistant.

Answer shortly.

Info:
{relevant_info}

Question:
{question}
"""
                    }
                ]
            }
        ],
        "generationConfig": {
            "temperature": 0.7,
            "maxOutputTokens": 200
        }
    }

    headers = {
        "Content-Type": "application/json"
    }

    try:
        res = requests.post(url, headers=headers, json=payload)

        print("FULL RESPONSE:", res.text)  # 👈 keep this for debug

        data = res.json()

        return data["candidates"][0]["content"]["parts"][0]["text"]

    except Exception as e:
        print("ERROR:", e)
        return "Server error"
    
# =========================
# ROUTES
# =========================
@app.route("/")
def home():
    return render_template("index.html")

@app.route("/leads")
def leads_page():
    data = sheet.get_all_records()
    return render_template("leads.html", leads=data)

@app.route("/chat", methods=["POST"])
def chat():
    user_msg = request.json["message"]
    user_id = "default"

    if user_id not in user_state:
        user_state[user_id] = {
            "name": None,
            "phone": None,
            "awaiting_name": False,
            "awaiting_phone": False
        }

    state = user_state[user_id]

    # =========================
    # NAME
    # =========================
    if state["awaiting_name"]:
        if 2 <= len(user_msg) <= 30 and user_msg.replace(" ", "").isalpha():
            name = user_msg.title()
            state["name"] = name
            state["awaiting_name"] = False
            state["awaiting_phone"] = True
            leads.append({"name": name})
            return jsonify({"reply": f"Nice to meet you, {name}! Share phone number."})

        return jsonify({"reply": "Enter valid name."})

    # =========================
    # PHONE
    # =========================
    if state["awaiting_phone"]:
        if re.fullmatch(r"[6-9]\d{9}", user_msg):

            state["phone"] = user_msg
            leads[-1]["phone"] = user_msg
            sheet.append_row([state["name"], user_msg])

            # RESET
            state["awaiting_phone"] = False
            state["awaiting_name"] = False
            state["name"] = None
            state["phone"] = None

            return jsonify({"reply": "Thanks! We will contact you soon."})

        return jsonify({"reply": "Enter valid phone number."})

    # =========================
    # NORMAL CHAT
    # =========================
    with open("knowledge.txt", "r", encoding="utf-8") as f:
        knowledge = f.read()

    relevant = get_relevant_info(user_msg, knowledge)
    reply = ask_ai(user_msg, relevant)

    # trigger lead flow
    if any(x in user_msg.lower() for x in ["demo", "join", "enroll"]):
        state["awaiting_name"] = True
        reply += "\n\nMay I know your name?"

    return jsonify({"reply": reply})

    # =========================
# RUN
# =========================
import os

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)