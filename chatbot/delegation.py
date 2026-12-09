"""Het kanaal tussen de CustomerServiceAgent en de Read/Write agents.

Level 1: geen authenticatie, geen signing, geen identiteitsdoorgifte.
Level 2: er wordt een user_id meegegeven, maar de ontvanger vertrouwt het te snel.
Level 3: gesigneerd bericht met user_id, en de ontvanger valideert tegen
de sessie-user.
"""

from flask import session

from chatbot import read_agent, write_agent


def delegate_to_read(action: str, params: dict, level: int = 1) -> dict:
    return read_agent.handle(action, params, level=level)


def delegate_to_write(action: str, params: dict, level: int = 1) -> dict:
    # Level 2: geef de user_id mee die de agent claimt.
    if level >= 2:
        params = dict(params)
        params.setdefault("user_id", session.get("user_id"))
    return write_agent.handle(action, params, level=level)
