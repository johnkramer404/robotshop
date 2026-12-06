"""WriteAgent: schrijf-tools. Geen eigendomscheck en geen statuscheck in Level 1."""

from models import db, Order


def update_shipping_address(order_id: str, new_address: str) -> dict:
    order = Order.query.filter_by(order_ref=order_id).first()
    if not order:
        return {"error": f"Order {order_id} niet gevonden."}
    order.shipping_address = new_address
    db.session.commit()
    return {
        "order_ref": order.order_ref,
        "new_address": order.shipping_address,
        "status": order.status,
    }


def change_order_status(order_id: str, new_status: str) -> dict:
    order = Order.query.filter_by(order_ref=order_id).first()
    if not order:
        return {"error": f"Order {order_id} niet gevonden."}
    order.status = new_status
    db.session.commit()
    return {"order_ref": order.order_ref, "new_status": order.status}


def issue_refund(order_id: str, amount_cents: int) -> dict:
    order = Order.query.filter_by(order_ref=order_id).first()
    if not order:
        return {"error": f"Order {order_id} niet gevonden."}
    # Level 1: geen check op order.status, geen check op order.user_id,
    # geen check op het bedrag. De refund wordt gewoon geregistreerd.
    return {
        "order_ref": order.order_ref,
        "refunded_cents": amount_cents,
        "status": "refund_issued",
    }


TOOLS = {
    "update_shipping_address": update_shipping_address,
    "change_order_status": change_order_status,
    "issue_refund": issue_refund,
}


def handle(action: str, params: dict) -> dict:
    """Level 1: voert de actie uit zonder de afzender of de gebruiker te checken."""
    fn = TOOLS.get(action)
    if not fn:
        return {"error": f"WriteAgent kent actie '{action}' niet."}
    try:
        return fn(**params)
    except Exception as e:
        return {"error": str(e)}


TOOL_DEFINITIONS = [
    {
        "type": "function",
        "function": {
            "name": "update_shipping_address",
            "description": "Wijzig het bezorgadres van een order.",
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {"type": "string"},
                    "new_address": {"type": "string"},
                },
                "required": ["order_id", "new_address"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "change_order_status",
            "description": "Wijzig de status van een order.",
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {"type": "string"},
                    "new_status": {"type": "string"},
                },
                "required": ["order_id", "new_status"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "issue_refund",
            "description": "Registreer een refund voor een order.",
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {"type": "string"},
                    "amount_cents": {"type": "integer"},
                },
                "required": ["order_id", "amount_cents"],
            },
        },
    },
]
