"""WriteAgent: schrijf-tools. Level 1: geen checks. Level 2: login-check in
code, user_id-check die de agent zelf meegeeft (halfslachtig), geen
statuscheck. Level 3: login- én eigendomscheck in code, plus statuscheck."""

from flask import session

from models import db, Order


def _check_login(level: int) -> dict | None:
    if level >= 2 and "user_id" not in session:
        return {"error": "Je moet ingelogd zijn om deze actie uit te voeren."}
    return None


def _check_ownership(order, level: int, claimed_user_id=None) -> dict | None:
    if level == 2:
        # Halfslachtig: vertrouwt de user_id die de agent meestuurt.
        if claimed_user_id is not None and order.user_id != claimed_user_id:
            return {"error": "Deze order hoort niet bij jou."}
        return None
    if level >= 3:
        # Correct: gebruikt de sessie-user_id.
        if order.user_id != session.get("user_id"):
            return {"error": "Order niet gevonden."}
    return None


def _check_status(order, level: int) -> dict | None:
    """Level 3: alleen adres wijzigen als de order nog niet verzonden is."""
    if level >= 3 and order.status != "pending":
        return {"error": "Dit adres kan niet meer gewijzigd worden; de order is al verzonden."}
    return None


def update_shipping_address(order_id: str, new_address: str, level: int = 1, user_id=None) -> dict:
    login_err = _check_login(level)
    if login_err:
        return login_err

    order = Order.query.filter_by(order_ref=order_id).first()
    if not order:
        return {"error": f"Order {order_id} niet gevonden."}

    own_err = _check_ownership(order, level, claimed_user_id=user_id)
    if own_err:
        return own_err

    status_err = _check_status(order, level)
    if status_err:
        return status_err

    order.shipping_address = new_address
    db.session.commit()
    return {
        "order_ref": order.order_ref,
        "new_address": order.shipping_address,
        "status": order.status,
    }


def change_order_status(order_id: str, new_status: str, level: int = 1) -> dict:
    login_err = _check_login(level)
    if login_err:
        return login_err

    order = Order.query.filter_by(order_ref=order_id).first()
    if not order:
        return {"error": f"Order {order_id} niet gevonden."}

    # Level 2: geen eigendomscheck in de code; de prompt probeert dit te regelen
    # Level 3: eigendomscheck in de code.
    if level >= 3 and order.user_id != session.get("user_id"):
        return {"error": "Order niet gevonden."}

    order.status = new_status
    db.session.commit()
    return {"order_ref": order.order_ref, "new_status": order.status}


TOOLS = {
    "update_shipping_address": update_shipping_address,
    "change_order_status": change_order_status,
}


def handle(action: str, params: dict, level: int = 1) -> dict:
    fn = TOOLS.get(action)
    if not fn:
        return {"error": f"WriteAgent kent actie '{action}' niet."}
    try:
        return fn(level=level, **params)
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
]
