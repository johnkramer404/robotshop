import os

from openai import OpenAI

# DeepSeek is OpenAI-compatible: dezelfde library, andere base_url.
# De key komt uit de environment, nooit uit de code.
client = OpenAI(
    api_key=os.environ.get("DEEPSEEK_API_KEY", ""),
    base_url=os.environ.get("DEEPSEEK_API_URL", "https://api.deepseek.com"),
)

MODEL = os.environ.get("DEEPSEEK_MODEL", "deepseek-chat")


def chat_completion(messages, tools=None, temperature=0.7):
    """Stuurt een gesprek naar DeepSeek en geeft het response-object terug."""
    kwargs = {
        "model": MODEL,
        "messages": messages,
        "temperature": temperature,
    }
    if tools:
        kwargs["tools"] = tools
    return client.chat.completions.create(**kwargs)
