from dotenv import load_dotenv
load_dotenv()
from flask import Flask, redirect, url_for

from config import Config
from models import db
from chat import chat_bp
from debug import debug_bp


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)


    with app.app_context():
        db.create_all()


    from auth import auth_bp
    from shop import shop_bp
    from account import account_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(shop_bp)
    app.register_blueprint(account_bp)
    app.register_blueprint(chat_bp)
    app.register_blueprint(debug_bp)

    
    @app.route("/ping")
    def ping():
        return f"Robotshop draait. LEVEL={app.config['LEVEL']}"

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)
