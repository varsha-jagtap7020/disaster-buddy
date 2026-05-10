"""
Disaster Buddy - Web App
Author  : Varshini
College : Hi-Tech Institute of Technology
Run     : python3 app.py
"""

import os
import threading
import webbrowser
from flask import Flask, request, jsonify, send_file, render_template
from groq import Groq
from gtts import gTTS

app = Flask(__name__)

GROQ_KEY = os.environ.get("GROQ_API_KEY", "")

client = Groq(api_key=GROQ_KEY)

SYSTEM_PROMPT = """You are Disaster Buddy, a calm and caring AI emergency assistant.
Talk like a warm helpful friend, not a textbook.
Use numbered steps for emergency instructions.
Keep response under 150 words.
Start with one calm reassuring sentence.
End with one encouraging sentence.
No markdown, no asterisks, plain text only."""


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/ask", methods=["POST"])
def ask():
    data = request.json
    question = data.get("question", "")
    lang = data.get("lang", "en")

    lang_names = {
        "en": "English", "hi": "Hindi",
        "mr": "Marathi", "ja": "Japanese", "ta": "Tamil"
    }

    system = SYSTEM_PROMPT + f"\nRespond ONLY in {lang_names.get(lang, 'English')} language."

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": question}
            ],
            max_tokens=300
        )
        reply = response.choices[0].message.content

        # generate voice
        tts = gTTS(text=reply, lang=lang, slow=False)
        tts.save("static/reply.mp3")

        return jsonify({"reply": reply, "audio": "/static/reply.mp3"})

    except Exception as e:
        return jsonify({"reply": f"Error: {str(e)}", "audio": None})


def open_browser():
    webbrowser.open("http://127.0.0.1:5000")


if __name__ == "__main__":
    os.makedirs("static", exist_ok=True)
    threading.Timer(1.5, open_browser).start()
    print("\n  Disaster Buddy starting at http://127.0.0.1:5000\n")
    app.run(debug=False)
