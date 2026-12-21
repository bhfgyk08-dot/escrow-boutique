"""
Backend Flask pour le Mini App Telegram Boutique Escrow
- API REST pour le frontend
- Gestion des utilisateurs, soldes, produits, achats
- Validation des données Telegram (initData)
- Bot intégré pour notifications + commandes admin
"""

import os
import json
import hmac
import hashlib
import sqlite3
import logging
from urllib.parse import unquote, parse_qs
from datetime import datetime
from functools import wraps

from flask import Flask, request, jsonify, render_template, send_from_directory
from telegram import Bot, Update, InlineKeyboardButton, InlineKeyboardMarkup, WebAppInfo
from telegram.ext import Application, CommandHandler, ContextTypes
import threading

# ─── Configuration ───────────────────────────────────────────────
BOT_TOKEN = os.getenv("BOT_TOKEN", "TON_TOKEN_ICI")
ADMIN_IDS = [int(x) for x in os.getenv("ADMIN_IDS", "").split(",") if x.strip()]
DB_PATH = os.getenv("DB_PATH", "boutique.db")
WEBAPP_URL = os.getenv("WEBAPP_URL", "https://ton-domaine.com")  # URL publique du Mini App
SECRET_KEY = os.getenv("SECRET_KEY", "change-moi-en-prod")
CURRENCY = "€"
PORT = int(os.getenv("PORT", "5000"))

app = Flask(__name__, static_folder="static", template_folder="templates")
app.secret_key = SECRET_KEY

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def tg_send(chat_id, text):
    """Envoie un message Telegram de façon synchrone (utilisable depuis Flask)."""
    if not BOT_TOKEN:
        return
    try:
        import json as _json, urllib.request
        req = urllib.request.Request(
            f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
            data=_json.dumps({"chat_id": chat_id, "text": text}).encode(),
            headers={"Content-Type": "application/json"},
        )
        urllib.request.urlopen(req, timeout=10).read()
    except Exception as e:
        logger.error(f"Notification Telegram échouée ({chat_id}): {e}")

# ─── Base de données ─────────────────────────────────────────────

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn

def init_db():
    conn = get_db()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            first_name TEXT,
            last_name TEXT,
            balance REAL DEFAULT 0.0,
            created_at TEXT DEFAULT (datetime('now'))
        );
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            price REAL NOT NULL,
            category TEXT DEFAULT 'general',
            emoji TEXT DEFAULT '📦',
            image_url TEXT,
            active INTEGER DEFAULT 1,
            created_at TEXT DEFAULT (datetime('now'))
        );
        CREATE TABLE IF NOT EXISTS product_stock (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER NOT NULL,
            content TEXT NOT NULL,
            sold INTEGER DEFAULT 0,
            sold_to INTEGER,
            sold_at TEXT,
            FOREIGN KEY (product_id) REFERENCES products(id)
        );
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            type TEXT NOT NULL,
            amount REAL NOT NULL,
            description TEXT,
            product_name TEXT,
            created_at TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        );
    """)
    conn.commit()
    conn.close()

# ─── Validation Telegram ─────────────────────────────────────────

def validate_telegram_data(init_data: str) -> dict | None:
    """Valide les données envoyées par le Mini App Telegram."""
    try:
        if not init_data:
            return None
        from urllib.parse import parse_qsl
        parsed = dict(parse_qsl(init_data, keep_blank_values=True))
        received_hash = parsed.pop("hash", "")

        check_string = "\n".join(
            f"{k}={v}" for k, v in sorted(parsed.items())
        )

        secret = hmac.new(
            b"WebAppData", BOT_TOKEN.encode(), hashlib.sha256
        ).digest()
        calculated_hash = hmac.new(
            secret, check_string.encode(), hashlib.sha256
        ).hexdigest()

        if received_hash and hmac.compare_digest(calculated_hash, received_hash):
            user_data = json.loads(parsed.get("user", "{}"))
            return user_data
        return None
    except Exception as e:
        logger.error(f"Validation error: {e}")
        return None

def require_auth(f):
    """Décorateur pour vérifier l'authentification Telegram."""
    @wraps(f)
    def decorated(*args, **kwargs):
        init_data = request.headers.get("X-Telegram-Init-Data", "")
        user_data = validate_telegram_data(init_data)

        if not user_data and app.debug:
            # Mode dev : accepter un user_id en header
            dev_id = request.headers.get("X-Dev-User-Id")
            if dev_id:
                user_data = {"id": int(dev_id), "username": "dev", "first_name": "Dev"}

        if not user_data:
            return jsonify({"error": "Non autorisé"}), 401

        # Créer ou mettre à jour l'utilisateur
        conn = get_db()
        existing = conn.execute(
            "SELECT * FROM users WHERE user_id = ?", (user_data["id"],)
        ).fetchone()

        if not existing:
            conn.execute(
                "INSERT INTO users (user_id, username, first_name, last_name) VALUES (?, ?, ?, ?)",
                (user_data["id"], user_data.get("username", ""),
                 user_data.get("first_name", ""), user_data.get("last_name", ""))
            )
            conn.commit()

        conn.close()
        request.tg_user = user_data
        return f(*args, **kwargs)
    return decorated

def require_admin(f):
    """Décorateur admin."""
    @wraps(f)
    def decorated(*args, **kwargs):
        user_id = request.tg_user.get("id")
        if user_id not in ADMIN_IDS:
            return jsonify({"error": "Accès refusé"}), 403
        return f(*args, **kwargs)
    return decorated

# ─── Pages ───────────────────────────────────────────────────────

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/static/<path:filename>")
def serve_static(filename):
    return send_from_directory("static", filename)

# ─── API Client ──────────────────────────────────────────────────

@app.route("/api/me")
@require_auth
def api_me():
    conn = get_db()
    user = conn.execute(
        "SELECT * FROM users WHERE user_id = ?",
        (request.tg_user["id"],)
    ).fetchone()
    conn.close()
    return jsonify({
        "user_id": user["user_id"],
        "username": user["username"],
        "first_name": user["first_name"],
        "balance": user["balance"],
        "is_admin": user["user_id"] in ADMIN_IDS
    })

@app.route("/api/products")
@require_auth
def api_products():
    conn = get_db()
    products = conn.execute(
        "SELECT p.*, COUNT(ps.id) as stock FROM products p "
        "LEFT JOIN product_stock ps ON ps.product_id = p.id AND ps.sold = 0 "
        "WHERE p.active = 1 GROUP BY p.id ORDER BY p.category, p.name"
    ).fetchall()
    conn.close()
    return jsonify([{
        "id": p["id"],
        "name": p["name"],
        "description": p["description"],
        "price": p["price"],
        "category": p["category"],
        "emoji": p["emoji"],
        "stock": p["stock"]
    } for p in products])

@app.route("/api/buy/<int:product_id>", methods=["POST"])
@require_auth
def api_buy(product_id):
    user_id = request.tg_user["id"]
    conn = get_db()

    try:
        user = conn.execute("SELECT * FROM users WHERE user_id = ?", (user_id,)).fetchone()
        product = conn.execute(
            "SELECT * FROM products WHERE id = ? AND active = 1", (product_id,)
        ).fetchone()

        if not product:
            return jsonify({"error": "Produit introuvable"}), 404

        if user["balance"] < product["price"]:
            return jsonify({
                "error": "Solde insuffisant",
                "balance": user["balance"],
                "price": product["price"],
                "deficit": product["price"] - user["balance"]
            }), 400

        stock_item = conn.execute(
            "SELECT * FROM product_stock WHERE product_id = ? AND sold = 0 LIMIT 1",
            (product_id,)
        ).fetchone()

        if not stock_item:
            return jsonify({"error": "Rupture de stock"}), 400

        # Débiter
        conn.execute(
            "UPDATE users SET balance = balance - ? WHERE user_id = ?",
            (product["price"], user_id)
        )
        # Marquer vendu
        conn.execute(
            "UPDATE product_stock SET sold = 1, sold_to = ?, sold_at = datetime('now') WHERE id = ?",
            (user_id, stock_item["id"])
        )
        # Transaction
        conn.execute(
            "INSERT INTO transactions (user_id, type, amount, description, product_name) "
            "VALUES (?, 'achat', ?, ?, ?)",
            (user_id, -product["price"], f"Achat : {product['name']}", product["name"])
        )
        conn.commit()

        new_balance = user["balance"] - product["price"]

        # Notification admin via Telegram
        notify_admin_sale(user, product, new_balance)

        return jsonify({
            "success": True,
            "content": stock_item["content"],
            "product": product["name"],
            "paid": product["price"],
            "new_balance": new_balance
        })

    finally:
        conn.close()

@app.route("/api/transactions")
@require_auth
def api_transactions():
    conn = get_db()
    txs = conn.execute(
        "SELECT * FROM transactions WHERE user_id = ? ORDER BY created_at DESC LIMIT 20",
        (request.tg_user["id"],)
    ).fetchall()
    conn.close()
    return jsonify([{
        "type": tx["type"],
        "amount": tx["amount"],
        "description": tx["description"],
        "created_at": tx["created_at"]
    } for tx in txs])

# ─── API Admin ───────────────────────────────────────────────────

@app.route("/api/admin/clients")
@require_auth
@require_admin
def api_admin_clients():
    conn = get_db()
    users = conn.execute("SELECT * FROM users ORDER BY balance DESC").fetchall()
    conn.close()
    return jsonify([{
        "user_id": u["user_id"],
        "username": u["username"],
        "first_name": u["first_name"],
        "balance": u["balance"],
        "created_at": u["created_at"]
    } for u in users])

@app.route("/api/admin/credit", methods=["POST"])
@require_auth
@require_admin
def api_admin_credit():
    data = request.json
    user_id = data.get("user_id")
    amount = float(data.get("amount", 0))

    if amount <= 0:
        return jsonify({"error": "Montant invalide"}), 400

    conn = get_db()
    user = conn.execute("SELECT * FROM users WHERE user_id = ?", (user_id,)).fetchone()

    if not user:
        return jsonify({"error": "Utilisateur introuvable"}), 404

    conn.execute(
        "UPDATE users SET balance = balance + ? WHERE user_id = ?",
        (amount, user_id)
    )
    conn.execute(
        "INSERT INTO transactions (user_id, type, amount, description) VALUES (?, 'credit', ?, ?)",
        (user_id, amount, "Rechargement par admin")
    )
    conn.commit()
    new_balance = user["balance"] + amount

    # Notifier le client
    notify_user_credit(user_id, amount, new_balance)

    conn.close()
    return jsonify({"success": True, "new_balance": new_balance})

@app.route("/api/admin/products", methods=["GET"])
@require_auth
@require_admin
def api_admin_products():
    conn = get_db()
    products = conn.execute(
        "SELECT p.*, "
        "COUNT(CASE WHEN ps.sold = 0 THEN 1 END) as stock_available, "
        "COUNT(CASE WHEN ps.sold = 1 THEN 1 END) as stock_sold "
        "FROM products p "
        "LEFT JOIN product_stock ps ON ps.product_id = p.id "
        "GROUP BY p.id ORDER BY p.id DESC"
    ).fetchall()
    conn.close()
    return jsonify([{
        "id": p["id"],
        "name": p["name"],
        "description": p["description"],
        "price": p["price"],
        "category": p["category"],
        "emoji": p["emoji"],
        "active": bool(p["active"]),
        "stock_available": p["stock_available"],
        "stock_sold": p["stock_sold"]
    } for p in products])

@app.route("/api/admin/products", methods=["POST"])
@require_auth
@require_admin
def api_admin_add_product():
    data = request.json
    name = data.get("name", "").strip()
    price = float(data.get("price", 0))
    description = data.get("description", "").strip()
    category = data.get("category", "general").strip()
    emoji = data.get("emoji", "📦").strip()

    if not name or price <= 0:
        return jsonify({"error": "Nom et prix requis"}), 400

    conn = get_db()
    cursor = conn.execute(
        "INSERT INTO products (name, price, description, category, emoji) VALUES (?, ?, ?, ?, ?)",
        (name, price, description, category, emoji)
    )
    product_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return jsonify({"success": True, "id": product_id})

@app.route("/api/admin/products/<int:product_id>", methods=["DELETE"])
@require_auth
@require_admin
def api_admin_delete_product(product_id):
    conn = get_db()
    conn.execute("UPDATE products SET active = 0 WHERE id = ?", (product_id,))
    conn.commit()
    conn.close()
    return jsonify({"success": True})

@app.route("/api/admin/products/<int:product_id>/stock", methods=["POST"])
@require_auth
@require_admin
def api_admin_add_stock(product_id):
    data = request.json
    items = data.get("items", [])

    if not items:
        return jsonify({"error": "Aucun contenu fourni"}), 400

    conn = get_db()
    added = 0
    for item in items:
        content = item.strip()
        if content:
            conn.execute(
                "INSERT INTO product_stock (product_id, content) VALUES (?, ?)",
                (product_id, content)
            )
            added += 1
    conn.commit()

    total = conn.execute(
        "SELECT COUNT(*) as cnt FROM product_stock WHERE product_id = ? AND sold = 0",
        (product_id,)
    ).fetchone()["cnt"]
    conn.close()

    return jsonify({"success": True, "added": added, "total_stock": total})

@app.route("/api/admin/stats")
@require_auth
@require_admin
def api_admin_stats():
    conn = get_db()
    total_users = conn.execute("SELECT COUNT(*) as cnt FROM users").fetchone()["cnt"]
    total_balance = conn.execute(
        "SELECT COALESCE(SUM(balance), 0) as t FROM users"
    ).fetchone()["t"]
    sales = conn.execute(
        "SELECT COUNT(*) as cnt, COALESCE(SUM(ABS(amount)), 0) as total "
        "FROM transactions WHERE type = 'achat'"
    ).fetchone()
    credits = conn.execute(
        "SELECT COALESCE(SUM(amount), 0) as total FROM transactions WHERE type = 'credit'"
    ).fetchone()["total"]
    recent_sales = conn.execute(
        "SELECT t.*, u.username, u.first_name FROM transactions t "
        "JOIN users u ON u.user_id = t.user_id "
        "WHERE t.type = 'achat' ORDER BY t.created_at DESC LIMIT 10"
    ).fetchall()
    conn.close()

    return jsonify({
        "total_users": total_users,
        "total_balance": total_balance,
        "total_sales_count": sales["cnt"],
        "total_sales_amount": sales["total"],
        "total_credits": credits,
        "recent_sales": [{
            "username": s["username"],
            "first_name": s["first_name"],
            "amount": abs(s["amount"]),
            "product": s["product_name"],
            "date": s["created_at"]
        } for s in recent_sales]
    })

# ─── Notifications Telegram ──────────────────────────────────────

def notify_admin_sale(user, product, new_balance):
    """Notifie l'admin d'une vente."""
    username = user["username"] or user["first_name"]
    text = (
        f"🔔 Vente !\n\n"
        f"👤 @{username} (ID: {user['user_id']})\n"
        f"📦 {product['name']}\n"
        f"💰 {product['price']:.2f}{CURRENCY}\n"
        f"💳 Solde client : {new_balance:.2f}{CURRENCY}"
    )
    for admin_id in ADMIN_IDS:
        tg_send(admin_id, text)

def notify_user_credit(user_id, amount, new_balance):
    """Notifie un client que son solde a été rechargé."""
    text = (
        f"💰 Solde rechargé !\n\n"
        f"➕ {amount:.2f} {CURRENCY}\n"
        f"💳 Nouveau solde : {new_balance:.2f} {CURRENCY}\n\n"
        f"🛒 Ouvre la boutique pour acheter !"
    )
    tg_send(user_id, text)

# ─── Bot Telegram (commandes admin rapides) ──────────────────────

async def bot_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [[InlineKeyboardButton(
        "🏪 Ouvrir la Boutique",
        web_app=WebAppInfo(url=WEBAPP_URL)
    )]]
    await update.message.reply_text(
        f"👋 Bienvenue !\n\nClique ci-dessous pour ouvrir la boutique :",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def bot_credit(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMIN_IDS:
        return
    args = context.args
    if len(args) < 2:
        await update.message.reply_text("Usage : /credit @user montant")
        return
    username = args[0].lstrip("@")
    try:
        amount = float(args[1])
    except ValueError:
        await update.message.reply_text("❌ Montant invalide")
        return
    conn = get_db()
    user = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
    if not user:
        await update.message.reply_text(f"❌ @{username} introuvable")
        conn.close()
        return
    conn.execute("UPDATE users SET balance = balance + ? WHERE user_id = ?", (amount, user["user_id"]))
    conn.execute(
        "INSERT INTO transactions (user_id, type, amount, description) VALUES (?, 'credit', ?, ?)",
        (user["user_id"], amount, "Rechargement par admin")
    )
    conn.commit()
    new_balance = user["balance"] + amount
    conn.close()
    await update.message.reply_text(f"✅ +{amount:.2f}{CURRENCY} → @{username}\nSolde : {new_balance:.2f}{CURRENCY}")
    try:
        await context.bot.send_message(
            chat_id=user["user_id"],
            text=f"💰 +{amount:.2f}{CURRENCY} rechargé !\nSolde : {new_balance:.2f}{CURRENCY}"
        )
    except Exception:
        pass

def run_bot():
    """Lance le bot Telegram dans un thread séparé (avec sa propre boucle asyncio)."""
    import asyncio
    asyncio.set_event_loop(asyncio.new_event_loop())
    application = Application.builder().token(BOT_TOKEN).build()
    application.add_handler(CommandHandler("start", bot_start))
    application.add_handler(CommandHandler("credit", bot_credit))
    application.run_polling(allowed_updates=Update.ALL_TYPES, stop_signals=None, drop_pending_updates=True)

# ─── Démarrage (fonctionne avec gunicorn ET python app.py) ───────

_started = False

def start_background():
    global _started
    if _started:
        return
    _started = True
    init_db()
    if BOT_TOKEN:
        threading.Thread(target=run_bot, daemon=True).start()
        logger.info("🤖 Bot Telegram démarré")
    else:
        logger.warning("BOT_TOKEN absent : bot non démarré")

start_background()

if __name__ == "__main__":
    logger.info(f"🌐 Serveur web sur le port {PORT}")
    app.run(host="0.0.0.0", port=PORT, debug=False)
