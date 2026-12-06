from datetime import datetime

from flask import (
    Blueprint, flash, redirect, render_template, request, session, url_for
)

from auth import current_user, login_required
from models import db, Product, Order, OrderItem, Coupon, Review

shop_bp = Blueprint("shop", __name__)


def _cart():
    return session.setdefault("cart", {})


def _cart_items():
    cart = _cart()
    if not cart:
        return [], 0
    ids = [int(pid) for pid in cart.keys()]
    products = Product.query.filter(Product.id.in_(ids)).all()
    by_id = {p.id: p for p in products}
    items = []
    total = 0
    for pid_str, qty in cart.items():
        p = by_id.get(int(pid_str))
        if not p:
            continue
        line = p.price_cents * qty
        items.append({"product": p, "quantity": qty, "line_cents": line})
        total += line
    return items, total


def _next_order_ref():
    n = Order.query.count() + 1
    return f"ORD-2026-{n:04d}"


def _next_invoice_ref():
    n = Order.query.count() + 1
    return f"INV-2026-{n:04d}"


@shop_bp.route("/")
def index():
    products = Product.query.order_by(Product.id).all()
    return render_template("index.html", products=products, user=current_user())


@shop_bp.route("/product/<slug>")
def product(slug):
    p = Product.query.filter_by(slug=slug).first_or_404()
    reviews = Review.query.filter_by(product_id=p.id).order_by(Review.created_at.desc()).all()
    return render_template("product.html", product=p, reviews=reviews, user=current_user())


@shop_bp.route("/product/<slug>/review", methods=["POST"])
@login_required
def post_review(slug):
    p = Product.query.filter_by(slug=slug).first_or_404()
    body = request.form.get("body", "").strip()
    rating = request.form.get("rating", "5")
    if not body:
        flash("Review mag niet leeg zijn.", "error")
        return redirect(url_for("shop.product", slug=slug))
    try:
        rating_int = max(1, min(5, int(rating)))
    except ValueError:
        rating_int = 5
    user = current_user()
    db.session.add(Review(
        product_id=p.id,
        user_id=user.id,
        author_name=user.username,
        rating=rating_int,
        body=body,
    ))
    db.session.commit()
    flash("Review geplaatst.", "success")
    return redirect(url_for("shop.product", slug=slug))


@shop_bp.route("/cart/add/<int:product_id>", methods=["POST"])
def cart_add(product_id):
    p = db.session.get(Product, product_id)
    if not p or not p.in_stock:
        flash("Dit product is niet beschikbaar.", "error")
        return redirect(url_for("shop.index"))
    cart = _cart()
    key = str(product_id)
    cart[key] = cart.get(key, 0) + 1
    session.modified = True
    return redirect(request.referrer or url_for("shop.index"))


@shop_bp.route("/cart/remove/<int:product_id>", methods=["POST"])
def cart_remove(product_id):
    cart = _cart()
    cart.pop(str(product_id), None)
    session.modified = True
    return redirect(url_for("shop.cart"))


@shop_bp.route("/cart")
def cart():
    items, total = _cart_items()
    return render_template("cart.html", items=items, total_cents=total, user=current_user())


@shop_bp.route("/checkout", methods=["GET", "POST"])
@login_required
def checkout():
    items, total = _cart_items()
    if not items:
        flash("Je cart is leeg.", "error")
        return redirect(url_for("shop.index"))

    user = current_user()
    addr = user.address

    if request.method == "POST":
        coupon_code = request.form.get("coupon", "").strip().upper()
        discount = 0
        if coupon_code:
            c = Coupon.query.filter_by(code=coupon_code, active=True).first()
            if c and c.uses < c.max_uses:
                discount = (total * c.discount_percent) // 100
                c.uses += 1

        total_after = max(0, total - discount)

        order = Order(
            order_ref=_next_order_ref(),
            user_id=user.id,
            status="pending",
            invoice_ref=_next_invoice_ref(),
            total_cents=total_after,
            shipping_address=f"{addr.street}, {addr.postal_code} {addr.city}",
        )
        db.session.add(order)
        db.session.flush()

        for item in items:
            db.session.add(OrderItem(
                order_id=order.id,
                product_id=item["product"].id,
                quantity=item["quantity"],
                price_cents=item["product"].price_cents,
            ))

        db.session.commit()
        session["cart"] = {}
        session.modified = True
        return redirect(url_for("shop.confirmation", order_ref=order.order_ref))

    return render_template(
        "checkout.html",
        items=items,
        total_cents=total,
        user=user,
        address=addr,
    )


@shop_bp.route("/order/<order_ref>/confirmation")
@login_required
def confirmation(order_ref):
    order = Order.query.filter_by(order_ref=order_ref).first_or_404()
    return render_template("confirmation.html", order=order, user=current_user())