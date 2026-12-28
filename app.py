

import os
import urllib.request
from urllib.parse import quote, urlencode
from functools import wraps

from flask import (
    Flask, render_template, request, redirect,
    url_for, session, flash
)
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import check_password_hash

app = Flask(__name__)

app.config["SECRET_KEY"] = os.environ.get(
    "SECRET_KEY", "change-this-before-publishing"
)

database_url = os.environ.get(
    "DATABASE_URL", "sqlite:///mah_systems_web.db"
)

if database_url.startswith("postgres://"):
    database_url = database_url.replace(
        "postgres://", "postgresql://", 1
    )

app.config["SQLALCHEMY_DATABASE_URI"] = database_url
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD_HASH = os.environ.get("ADMIN_PASSWORD_HASH", "")

TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "")


# TELEGRAM BILDIRISI
def send_telegram_notification(order):
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        return

    message = (
        "🔔 MAH SYSTEMS — YENİ SİFARİŞ!\n\n"
        f"👤 Müştəri: {order.name}\n"
        f"📞 Telefon: {order.phone}\n"
        f"🛠 Xidmət: {order.service}\n"
        f"📍 Ünvan: {order.address}\n"
        f"📝 Əlavə məlumat: {order.details or 'Yoxdur'}"
    )

    data = urlencode({
        "chat_id": TELEGRAM_CHAT_ID,
        "text": message
    }).encode("utf-8")

    req = urllib.request.Request(
        f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage",
        data=data
    )

    try:
        with urllib.request.urlopen(req, timeout=8) as response:
            response.read()
    except Exception:
        app.logger.exception("Telegram bildirişi göndərilmədi")


# SIPARIS CEDVELI
class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(40), nullable=False)
    service = db.Column(db.String(100), nullable=False)
    address = db.Column(db.String(250), nullable=False)
    details = db.Column(db.Text, default="")
    status = db.Column(db.String(40), default="Yeni sifariş")
    created_at = db.Column(db.DateTime, server_default=db.func.now())


# ADMIN GİRİŞ YOXLAMASI
def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("admin_logged_in"):
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapper


# MUSTERI SIPARIS FORMU
@app.route("/", methods=["GET", "POST"])
def order_form():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        phone = request.form.get("phone", "").strip()
        service = request.form.get("service", "").strip()
        address = request.form.get("address", "").strip()
        details = request.form.get("details", "").strip()

        if not all([name, phone, service, address]):
            flash("Zəhmət olmasa vacib xanaları doldurun.")
            return redirect(url_for("order_form"))

        order = Order(
            name=name,
            phone=phone,
            service=service,
            address=address,
            details=details
        )

        db.session.add(order)
        db.session.commit()

        send_telegram_notification(order)

        return render_template("success.html")

    return render_template("order_form.html")


# ADMIN GİRİŞİ
@app.route("/admin/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if (
            username == ADMIN_USERNAME
            and ADMIN_PASSWORD_HASH
            and check_password_hash(ADMIN_PASSWORD_HASH, password)
        ):
            session["admin_logged_in"] = True
            return redirect(url_for("dashboard"))

        flash("Giriş məlumatları yanlışdır. Admin parametrlərini yoxlayın.")

    return render_template("login.html")


# ADMIN CIXISI
@app.route("/admin/logout")
@admin_required
def logout():
    session.clear()
    return redirect(url_for("login"))


# ADMIN PANELI
@app.route("/admin")
@admin_required
def dashboard():
    orders = Order.query.order_by(
        Order.created_at.desc()
    ).all()

    return render_template("dashboard.html", orders=orders)


# SIPARIS STATUSUNUN DEYISDIRILMESI
@app.route("/admin/order/<int:order_id>/status", methods=["POST"])
@admin_required
def update_status(order_id):
    order = Order.query.get_or_404(order_id)

    allowed = [
        "Yeni sifariş",
        "Əlaqə saxlanılıb",
        "Görüş təyin edilib",
        "Qiymət razılaşdırılıb",
        "İş tamamlanıb",
        "Ləğv edilib"
    ]

    status = request.form.get("status")

    if status in allowed:
        order.status = status
        db.session.commit()

    return redirect(url_for("dashboard"))


# SIPARISIN SILINMESI
@app.route("/admin/order/<int:order_id>/delete", methods=["POST"])
@admin_required
def delete_order(order_id):
    order = Order.query.get_or_404(order_id)

    db.session.delete(order)
    db.session.commit()

    return redirect(url_for("dashboard"))


# WHATSAPP LINKI
@app.context_processor
def inject_helpers():
    return {
        "whatsapp_link": lambda phone, name:
            "https://wa.me/"
            + "".join(ch for ch in phone if ch.isdigit())
            + "?text="
            + quote(
                "Salam " + name
                + ", MAH Systems-dən yazıram. "
                + "Sifarişinizlə bağlı əlaqə saxlayıram."
            )
    }


# DATABASE
with app.app_context():
    db.create_all()


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
