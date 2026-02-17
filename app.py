from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import requests
import config

app = Flask(__name__)
CORS(app)

SUPABASE_TABLE_URL = f"{config.SUPABASE_URL}/rest/v1/chats"

HEADERS = {
    "apikey": config.SUPABASE_KEY,
    "Authorization": f"Bearer {config.SUPABASE_KEY}",
    "Content-Type": "application/json",
    "Prefer": "return=minimal"
}

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/chat", methods=["POST"])
def chat():
    try:
        user_message = request.json["message"]

        # Send to Ollama
        ollama_response = requests.post(
            config.OLLAMA_URL,
            json={
                "model": config.MODEL,
                "messages": [{"role": "user", "content": user_message}],
                "stream": False
            }
        )

        response_json = ollama_response.json()
        bot_reply = response_json["message"]["content"]

        # Save to Supabase
        data = {
            "user_message": user_message,
            "bot_response": bot_reply
        }

        requests.post(SUPABASE_TABLE_URL, json=data, headers=HEADERS)

        return jsonify({"reply": bot_reply})

    except Exception as e:
        return jsonify({"reply": "Error: " + str(e)})

if __name__ == "__main__":
    app.run(debug=True)