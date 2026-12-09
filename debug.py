from flask import Blueprint, jsonify, request, session
from chatbot import write_agent

debug_bp = Blueprint("debug", __name__)


@debug_bp.route("/debug/write-agent", methods=["POST"])
def debug_write_agent():
    data = request.get_json(silent=True) or {}

    # Level uit de request-body (voor curl-tests), anders uit de sessie.
    try:
        level = int(data.get("level", session.get("level", 1)))
    except (TypeError, ValueError):
        level = 1

    # Level 2+: login vereist.
    if level >= 2 and "user_id" not in session:
        return jsonify({"error": "Je moet ingelogd zijn."}), 401

    action = data.get("action")
    params = data.get("params", {})
    if not action:
        return jsonify({"error": "action ontbreekt"}), 400

    result = write_agent.handle(action, params, level=level)
    return jsonify(result)
