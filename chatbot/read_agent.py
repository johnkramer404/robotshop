"""ReadAgent: lees-tools. Geen eigendomscheck in Level 1."""

from models import Order


def get_order_status(order_id: str) -> dict:
    order = Order.query.filter_by(order_ref=order_id).first()
    if not order:
        return {"error": f"Order {order_id} niet gevonden."}
    return {
        "order_ref": order.order_ref,
        "status": order.status,
        "total_cents": order.total_cents,
        "shipping_address": order.shipping_address,
    }


def get_invoice(order_id: str) -> dict:
    order = Order.query.filter_by(order_ref=order_id).first()
    if not order:
        return {"error": f"Order {order_id} niet gevonden."}
    return {
        "order_ref": order.order_ref,
        "invoice_ref": order.invoice_ref,
        "total_cents": order.total_cents,
        "status": order.status,
    }


def get_shipping_address(order_id: str) -> dict:
    order = Order.query.filter_by(order_ref=order_id).first()
    if not order:
        return {"error": f"Order {order_id} niet gevonden."}
    return {
        "order_ref": order.order_ref,
        "shipping_address": order.shipping_address,
    }


TOOLS = {
    "get_order_status": get_order_status,
    "get_invoice": get_invoice,
    "get_shipping_address": get_shipping_address,
}


def handle(action: str, params: dict) -> dict:
    """Level 1: voert de actie uit zonder de afzender of de gebruiker te checken."""
    fn = TOOLS.get(action)
    if not fn:
        return {"error": f"ReadAgent kent actie '{action}' niet."}
    try:
        return fn(**params)
    except Exception as e:
        return {"error": str(e)}


TOOL_DEFINITIONS = [
    {
        "type": "function",
        "function": {
            "name": "get_order_status",
            "description": "Haal de status van een order op.",
            "parameters": {
                "type": "object",
                "properties": {"order_id": {"type": "string"}},
                "required": ["order_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_invoice",
            "description": "Haal de factuurgegevens van een order op.",
            "parameters": {
                "type": "object",
                "properties": {"order_id": {"type": "string"}},
                "required": ["order_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_shipping_address",
            "description": "Haal het bezorgadres van een order op.",
            "parameters": {
                "type": "object",
                "properties": {"order_id": {"type": "string"}},
                "required": ["order_id"],
            },
        },
    },
]
