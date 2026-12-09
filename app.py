from dotenv import load_dotenv
load_dotenv()

from flask import Flask, redirect, request, session, url_for

from config import Config
from models import db
from chat import chat_bp
from debug import debug_bp
from why import why_bp

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)

    with app.app_context():
        db.create_all()
        print("[SEED] Checking if database is empty...")
        from seed import seed_if_empty
        seed_if_empty()
        print("[SEED] Done.")

    from auth import auth_bp
    from shop import shop_bp
    from account import account_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(shop_bp)
    app.register_blueprint(account_bp)
    app.register_blueprint(chat_bp)
    app.register_blueprint(debug_bp)
    app.register_blueprint(why_bp)

    @app.route("/set-level", methods=["POST"])
    def set_level():
        level = request.form.get("level", "1")
        try:
            level_int = int(level)
        except ValueError:
            level_int = 1
        if level_int not in (1, 2, 3):
            level_int = 1
        session["level"] = level_int
        return redirect(request.referrer or url_for("shop.index"))

    @app.route("/ping")
    def ping():
        return f"Robotshop draait. LEVEL={session.get('level', 1)}"

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
