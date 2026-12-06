from flask import Blueprint, jsonify, request, session

from auth import current_user
from chatbot.agent import run_agent

chat_bp = Blueprint("chat", __name__)


@chat_bp.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    message = (data.get("message") or "").strip()

    if not message:
        return jsonify({"error": "Leeg bericht."}), 400

    # History per sessie. Wordt bijgehouden in de Flask-session (cookie).
    history = session.get("chat_history", [])

    user = current_user()
    # Level 1: de agent krijgt de gebruikersnaam mee, maar de tools gebruiken hem niet.
    if user:
        message_with_context = f"[ingelogd als {user.username}] {message}"
    else:
        message_with_context = f"[niet ingelogd] {message}"

    try:
        result = run_agent(message_with_context, history=history)
    except Exception as e:
        return jsonify({"error": f"Agent-fout: {e}"}), 500

    session["chat_history"] = result["history"]
    session.modified = True

    return jsonify({"reply": result["reply"]})
