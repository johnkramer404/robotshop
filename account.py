from flask import Blueprint, render_template, abort

from auth import current_user, login_required
from models import db, Order

account_bp = Blueprint("account", __name__, url_prefix="/account")


@account_bp.route("/")
@login_required
def overview():
    user = current_user()
    orders = (
        Order.query
        .filter_by(user_id=user.id)
        .order_by(Order.created_at.desc())
        .all()
    )
    return render_template("account.html", user=user, orders=orders)


@account_bp.route("/order/<order_ref>")
@login_required
def order_detail(order_ref):
    order = Order.query.filter_by(order_ref=order_ref).first_or_404()

    # LEVEL 1: geen eigendomscheck. Elke ingelogde user kan elke order zien.
    # LEVEL 3: 
    #   user = current_user()
    #   if order.user_id != user.id:
    #       abort(404)
    # 404, niet 403: je wil niet verklappen dat de order bestaat.

    return render_template("order_detail.html", order=order, user=current_user())