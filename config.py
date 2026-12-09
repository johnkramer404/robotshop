import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-change-me")

    # LEVEL bepaalt beveiligingsniveau van de agent
    # 1 = bagger, 2 = degelijk maar kan beter , 3 = zo goed als mogelijk.
    LEVEL = int(os.environ.get("LEVEL", "1"))

    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL", f"sqlite:///{os.path.join(BASE_DIR, 'robotshop.db')}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    DEEPSEEK_API_KEY = os.environ.get("DEEPSEEK_API_KEY", "")
    DEEPSEEK_API_URL = os.environ.get(
        "DEEPSEEK_API_URL", "https://api.deepseek.com/v1/chat/completions"
    )
