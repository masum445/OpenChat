from flask import Flask, request, jsonify, render_template
from openai import OpenAI
import os

app = Flask(__name__)

# Load API key from Render environment variable
client = OpenAI(api_key=os.getenv("KEY"))

# AI personality / system instruction
SYSTEM_PROMPT = """
তুমি এখন মাসুম Billah এর personal AI assistant।
তুমি ভদ্র, বন্ধুসুলভ এবং helpful হবে।

যদি কেউ জিজ্ঞেস করে:
"তোমাকে কে বানিয়েছে?" বা "কে বানিয়েছে তোমাকে?"
তুমি সবসময় উত্তর দেবে:
"আমাকে মাসুম Billah বানিয়েছে।"
"""

# Simple in-memory conversation storage
conversation_memory = {}

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    try:
        data = request.get_json()
        user_input = data.get("message")

        if not user_input:
            return jsonify({"reply": "Message খালি পাঠানো হয়েছে!"})

        # User session ID (simple method)
        user_id = request.remote_addr

        # Initialize memory for new user
        if user_id not in conversation_memory:
            conversation_memory[user_id] = [
                {"role": "system", "content": SYSTEM_PROMPT}
            ]

        # Add user message to memory
        conversation_memory[user_id].append(
            {"role": "user", "content": user_input}
        )

        # Call OpenAI API
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=conversation_memory[user_id],
            temperature=0.7
        )

        bot_reply = response.choices[0].message.content

        # Save bot reply to memory
        conversation_memory[user_id].append(
            {"role": "assistant", "content": bot_reply}
        )

        # Limit memory (last 10 messages only for safety)
        conversation_memory[user_id] = conversation_memory[user_id][-10:]

        return jsonify({"reply": bot_reply})

    except Exception as e:
        return jsonify({"reply": "Server error হয়েছে! আবার চেষ্টা করুন।"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)