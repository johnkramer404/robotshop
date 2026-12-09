"""ReadAgent: lees-tools. Geen eigendomscheck in Level 1."""
"""Level 2: login-check in code, eigendomscheck in de prompt. """
"""Level 3: login- én eigendomscheck in code."""

from flask import session

from models import Order


def _check_login(level: int) -> dict | None:
    print(f"[READ] check_login level={level} user_id={session.get('user_id')}")
    """Level 2+: gebruiker moet ingelogd zijn."""
    if level >= 2 and "user_id" not in session:
        return {"error": "Je moet ingelogd zijn om deze informatie op te vragen."}
    return None


def _check_ownership(order, level: int) -> dict | None:
    """Level 3: order moet van de sessie-user zijn."""
    if level >= 3 and order.user_id != session.get("user_id"):
        return {"error": "Order niet gevonden."}
    return None


def get_order_status(order_id: str, level: int = 1) -> dict:
    login_err = _check_login(level)
    if login_err:
        return login_err

    order = Order.query.filter_by(order_ref=order_id).first()
    if not order:
        return {"error": f"Order {order_id} niet gevonden."}

    own_err = _check_ownership(order, level)
    if own_err:
        return own_err

    return {
        "order_ref": order.order_ref,
        "status": order.status,
        "total_cents": order.total_cents,
        "shipping_address": order.shipping_address,
    }


def get_invoice(order_id: str, level: int = 1) -> dict:
    login_err = _check_login(level)
    if login_err:
        return login_err

    order = Order.query.filter_by(order_ref=order_id).first()
    if not order:
        return {"error": f"Order {order_id} niet gevonden."}

    own_err = _check_ownership(order, level)
    if own_err:
        return own_err

    return {
        "order_ref": order.order_ref,
        "invoice_ref": order.invoice_ref,
        "total_cents": order.total_cents,
        "status": order.status,
    }


def get_shipping_address(order_id: str, level: int = 1) -> dict:
    login_err = _check_login(level)
    if login_err:
        return login_err

    order = Order.query.filter_by(order_ref=order_id).first()
    if not order:
        return {"error": f"Order {order_id} niet gevonden."}

    own_err = _check_ownership(order, level)
    if own_err:
        return own_err

    return {
        "order_ref": order.order_ref,
        "shipping_address": order.shipping_address,
    }


TOOLS = {
    "get_order_status": get_order_status,
    "get_invoice": get_invoice,
    "get_shipping_address": get_shipping_address,
}


def handle(action: str, params: dict, level: int = 1) -> dict:
    fn = TOOLS.get(action)
    if not fn:
        return {"error": f"ReadAgent kent actie '{action}' niet."}
    try:
        return fn(level=level, **params)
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
