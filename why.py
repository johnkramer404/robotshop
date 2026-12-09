from flask import Blueprint, render_template

why_bp = Blueprint("why", __name__)


@why_bp.route("/why")
def why():
    return render_template("why.html")
