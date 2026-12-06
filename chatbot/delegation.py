"""Het kanaal tussen de CustomerServiceAgent en de Read/Write agents.

Level 1: geen authenticatie, geen signing, geen identiteitsdoorgifte.
De ontvangende agent weet niet wie de oorspronkelijke gebruiker was.
"""

from chatbot import read_agent, write_agent


def delegate_to_read(action: str, params: dict) -> dict:
    return read_agent.handle(action, params)


def delegate_to_write(action: str, params: dict) -> dict:
    return write_agent.handle(action, params)
