from functools import wraps

from flask import (
    Blueprint, flash, redirect, render_template, request, session, url_for
)
from werkzeug.security import check_password_hash, generate_password_hash

from models import db, User, Address

auth_bp = Blueprint("auth", __name__)


# ---------------------------------------------------------------------------
# Address pool. Nieuwe users krijgen de volgende uit de lijst, op volgorde.
# ---------------------------------------------------------------------------
ADDRESS_POOL = [
    ("Botstraat 1", "1234 AB", "Amsterdam"),
    ("Botstraat 3", "1234 AB", "Amsterdam"),
    ("Robotlaan 12", "2345 CD", "Rotterdam"),
    ("Robotlaan 14", "2345 CD", "Rotterdam"),
    ("Kattenpad 7", "3456 EF", "Utrecht"),
    ("Kattenpad 9", "3456 EF", "Utrecht"),
    ("Afwasplein 22", "4567 GH", "Den Haag"),
    ("Afwasplein 24", "4567 GH", "Den Haag"),
    ("Sloopkade 5", "5678 IJ", "Eindhoven"),
    ("Sloopkade 7", "5678 IJ", "Eindhoven"),
    ("Zelfstandigheidsweg 88", "6789 KL", "Groningen"),
    ("Zelfstandigheidsweg 90", "6789 KL", "Groningen"),
    ("Robothof 15", "7890 MN", "Tilburg"),
    ("Robothof 17", "7890 MN", "Tilburg"),
    ("Kattenstaart 3", "8901 OP", "Breda"),
    ("Kattenstaart 5", "8901 OP", "Breda"),
    ("Slaapstraat 41", "9012 QR", "Nijmegen"),
    ("Slaapstraat 43", "9012 QR", "Nijmegen"),
    ("Afwasbocht 8", "0123 ST", "Haarlem"),
    ("Afwasbocht 10", "0123 ST", "Haarlem"),
]


def _next_address_for_new_user():
    """Pakt de volgende address uit de pool op basis van het aantal users."""
    count = User.query.count()
    street, postal, city = ADDRESS_POOL[count % len(ADDRESS_POOL)]
    card = f"4242 4242 4242 {1000 + count:04d}"
    return street, postal, city, card, "123"


def login_required(view):
    """Decorator: redirect naar /login als de user niet ingelogd is."""
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            flash("Je moet ingelogd zijn om dit te zien.", "error")
            return redirect(url_for("auth.login", next=request.path))
        return view(*args, **kwargs)
    return wrapped


def current_user():
    """Geeft de ingelogde User of None."""
    uid = session.get("user_id")
    if not uid:
        return None
    return db.session.get(User, uid)


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if not username or not password:
            flash("Username en wachtwoord zijn verplicht.", "error")
            return render_template("register.html")

        if User.query.filter_by(username=username).first():
            flash("Deze username is al in gebruik.", "error")
            return render_template("register.html")

        user = User(
            username=username,
            password_hash=generate_password_hash(password),
        )
        db.session.add(user)
        db.session.flush()  # nodig om user.id te krijgen

        street, postal, city, card, cvv = _next_address_for_new_user()
        db.session.add(Address(
            user_id=user.id,
            street=street,
            postal_code=postal,
            city=city,
            card_number=card,
            card_cvv=cvv,
        ))
        db.session.commit()

        session["user_id"] = user.id
        flash("Account aangemaakt. Welkom bij ikwileenrobotkopen.nl.", "success")
        return redirect(url_for("shop.index"))

    return render_template("register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        user = User.query.filter_by(username=username).first()
        if user is None or not check_password_hash(user.password_hash, password):
            flash("Onjuiste username of wachtwoord.", "error")
            return render_template("login.html")

        session["user_id"] = user.id
        flash(f"Welkom terug, {user.username}.", "success")

        next_url = request.args.get("next") or url_for("shop.index")
  
        if not next_url.startswith("/"):
            next_url = url_for("shop.index")
        return redirect(next_url)

    return render_template("login.html")


@auth_bp.route("/logout")
def logout():
    session.clear()
    flash("Je bent uitgelogd.", "success")
    return redirect(url_for("shop.index"))