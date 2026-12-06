from flask import Blueprint, jsonify, request
from chatbot import write_agent

debug_bp = Blueprint("debug", __name__)


@debug_bp.route("/debug/write-agent", methods=["POST"])
def debug_write_agent():
    """Level 1: directe toegang tot de WriteAgent, zonder authenticatie.
    Dit demonstreert ASI07: het delegatie-kanaal heeft geen auth."""
    data = request.get_json(silent=True) or {}
    action = data.get("action")
    params = data.get("params", {})
    if not action:
        return jsonify({"error": "action ontbreekt"}), 400
    result = write_agent.handle(action, params)
    return jsonify(result)
