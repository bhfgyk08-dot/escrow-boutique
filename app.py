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
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes
import threading

# ─── Configuration ───────────────────────────────────────────────
BOT_TOKEN = os.getenv("BOT_TOKEN", "TON_TOKEN_ICI")
ADMIN_IDS = [int(x) for x in os.getenv("ADMIN_IDS", "").split(",") if x.strip()]
DB_PATH = os.getenv("DB_PATH", "boutique.db")
WEBAPP_URL = os.getenv("WEBAPP_URL", "https://ton-domaine.com")  # URL publique du Mini App
SECRET_KEY = os.getenv("SECRET_KEY", "change-moi-en-prod")
CURRENCY = os.getenv("CURRENCY", "$")
SHOP_NAME = os.getenv("SHOP_NAME", "Escrow Boutique")
REG_BONUS = float(os.getenv("REG_BONUS", "0"))          # bonus offert après vérification
CHAT_URL = os.getenv("CHAT_URL", "")                     # ex : https://t.me/mon_groupe
NEWS_URL = os.getenv("NEWS_URL", "")                     # ex : https://t.me/ma_chaine
SUPPORT_URL = os.getenv("SUPPORT_URL", "")               # ex : https://t.me/mon_pseudo
ESCROW_FEE = float(os.getenv("ESCROW_FEE", "0"))         # commission escrow en %, payée par le vendeur
MIN_WITHDRAW = float(os.getenv("MIN_WITHDRAW", "1"))     # retrait minimum
PORT = int(os.getenv("PORT", "5000"))

app = Flask(__name__, static_folder="static", template_folder="templates")
app.secret_key = SECRET_KEY

logging.basicConfig(level=logging.INFO)
logging.getLogger("httpx").setLevel(logging.WARNING)  # sinon le jeton du bot apparaît dans les logs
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
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS deals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            buyer_id INTEGER NOT NULL,
            seller_id INTEGER NOT NULL,
            creator_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            description TEXT,
            amount REAL NOT NULL,
            fee_percent REAL NOT NULL DEFAULT 0,
            status TEXT NOT NULL DEFAULT 'attente_acceptation',
            dispute_reason TEXT,
            dispute_by INTEGER,
            created_at TEXT DEFAULT (datetime('now')),
            updated_at TEXT DEFAULT (datetime('now'))
        );
        CREATE TABLE IF NOT EXISTS withdrawals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            amount REAL NOT NULL,
            method TEXT NOT NULL,
            address TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'en_attente',
            created_at TEXT DEFAULT (datetime('now')),
            processed_at TEXT
        );
    """)
    # Migrations (colonnes ajoutées après la 1re version)
    for col in ("verified INTEGER DEFAULT 0", "discount REAL DEFAULT 0"):
        try:
            conn.execute(f"ALTER TABLE users ADD COLUMN {col}")
        except sqlite3.OperationalError:
            pass
    conn.commit()
    conn.close()

def upsert_user(u: dict):
    """Crée l'utilisateur s'il n'existe pas, sinon met à jour son @ et son nom."""
    conn = get_db()
    conn.execute(
        "INSERT INTO users (user_id, username, first_name, last_name) VALUES (?, ?, ?, ?) "
        "ON CONFLICT(user_id) DO UPDATE SET username=excluded.username, "
        "first_name=excluded.first_name, last_name=excluded.last_name",
        (u["id"], u.get("username") or "", u.get("first_name") or "", u.get("last_name") or ""),
    )
    conn.commit()
    conn.close()

def user_profile(user_id: int) -> dict | None:
    conn = get_db()
    u = conn.execute("SELECT * FROM users WHERE user_id = ?", (user_id,)).fetchone()
    if not u:
        conn.close()
        return None
    n = conn.execute(
        "SELECT COUNT(*) FROM transactions WHERE user_id = ? AND type = 'achat'", (user_id,)
    ).fetchone()[0]
    deals = conn.execute(
        "SELECT COUNT(*) FROM deals WHERE (buyer_id = ? OR seller_id = ?) AND status = 'termine'",
        (user_id, user_id)).fetchone()[0]
    conn.close()
    return {
        "user_id": u["user_id"], "username": u["username"], "first_name": u["first_name"],
        "balance": u["balance"], "discount": u["discount"] or 0, "purchases": n, "deals": deals,
        "verified": bool(u["verified"]) or u["user_id"] in ADMIN_IDS,
        "is_admin": u["user_id"] in ADMIN_IDS,
    }

def final_price(price: float, discount: float) -> float:
    return round(price * (1 - max(0.0, min(discount or 0, 100)) / 100), 2)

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

        # Créer ou mettre à jour l'utilisateur (@ à jour pour /credit)
        upsert_user(user_data)
        prof = user_profile(user_data["id"])
        if not prof["verified"]:
            return jsonify({"error": "verify",
                            "message": "Ouvre le bot et tape /start pour vérifier ton compte."}), 403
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
    prof = user_profile(request.tg_user["id"])
    prof.update({"currency": CURRENCY, "shop_name": SHOP_NAME,
                 "links": {"chat": CHAT_URL, "news": NEWS_URL, "support": SUPPORT_URL}})
    return jsonify(prof)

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
    disc = user_profile(request.tg_user["id"])["discount"]
    return jsonify([{
        "id": p["id"],
        "name": p["name"],
        "description": p["description"],
        "price": p["price"],
        "final_price": final_price(p["price"], disc),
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
        conn.execute("BEGIN IMMEDIATE")  # verrou : pas de double vente du même code
        user = conn.execute("SELECT * FROM users WHERE user_id = ?", (user_id,)).fetchone()
        product = conn.execute(
            "SELECT * FROM products WHERE id = ? AND active = 1", (product_id,)
        ).fetchone()

        if not product:
            conn.rollback()
            return jsonify({"error": "Produit introuvable"}), 404

        price = final_price(product["price"], user["discount"])
        if user["balance"] < price:
            conn.rollback()
            return jsonify({
                "error": "Solde insuffisant",
                "balance": user["balance"],
                "price": price,
                "deficit": round(price - user["balance"], 2)
            }), 400

        stock_item = conn.execute(
            "SELECT * FROM product_stock WHERE product_id = ? AND sold = 0 LIMIT 1",
            (product_id,)
        ).fetchone()

        if not stock_item:
            conn.rollback()
            return jsonify({"error": "Rupture de stock"}), 400

        # Débiter
        conn.execute(
            "UPDATE users SET balance = balance - ? WHERE user_id = ?",
            (price, user_id)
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
            (user_id, -price, f"Achat : {product['name']}", product["name"])
        )
        conn.commit()

        new_balance = round(user["balance"] - price, 2)

        # Notification admin via Telegram (en arrière-plan pour ne pas ralentir l'achat)
        threading.Thread(target=notify_admin_sale, args=(dict(user), dict(product), new_balance, price),
                         daemon=True).start()

        return jsonify({
            "success": True,
            "content": stock_item["content"],
            "product": product["name"],
            "paid": price,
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
        "discount": u["discount"] or 0,
        "verified": bool(u["verified"]),
        "created_at": u["created_at"]
    } for u in users])

@app.route("/api/admin/discount", methods=["POST"])
@require_auth
@require_admin
def api_admin_discount():
    data = request.get_json() or {}
    try:
        user_id = int(data.get("user_id"))
        discount = float(data.get("discount", 0))
    except (TypeError, ValueError):
        return jsonify({"error": "Données invalides"}), 400
    if not 0 <= discount <= 100:
        return jsonify({"error": "La remise doit être entre 0 et 100 %"}), 400
    conn = get_db()
    cur = conn.execute("UPDATE users SET discount = ? WHERE user_id = ?", (discount, user_id))
    conn.commit()
    conn.close()
    if not cur.rowcount:
        return jsonify({"error": "Client introuvable"}), 404
    return jsonify({"success": True, "discount": discount})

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
    esc_held = conn.execute("SELECT COUNT(*) c, COALESCE(SUM(amount),0) s FROM deals "
                            "WHERE status IN ('paye','livre','litige')").fetchone()
    esc_done = conn.execute("SELECT COUNT(*) c, COALESCE(SUM(amount),0) s, "
                            "COALESCE(SUM(ROUND(amount*fee_percent/100,2)),0) f FROM deals WHERE status='termine'").fetchone()
    disputes = conn.execute("SELECT COUNT(*) FROM deals WHERE status='litige'").fetchone()[0]
    pending_w = conn.execute("SELECT COUNT(*) c, COALESCE(SUM(amount),0) s FROM withdrawals "
                             "WHERE status='en_attente'").fetchone()
    conn.close()

    return jsonify({
        "escrow_held_count": esc_held["c"], "escrow_held_amount": esc_held["s"],
        "escrow_done_count": esc_done["c"], "escrow_done_amount": esc_done["s"],
        "escrow_fees": esc_done["f"], "disputes": disputes,
        "withdrawals_pending": pending_w["c"], "withdrawals_pending_amount": pending_w["s"],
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

# ─── Escrow acheteur ↔ vendeur ───────────────────────────────────
#
# attente_acceptation → (l'autre partie accepte) → attente_paiement
# attente_paiement    → (l'acheteur paie, argent bloqué) → paye
# paye                → (le vendeur marque livré) → livre
# paye / livre        → (l'acheteur confirme) → termine : vendeur crédité (montant - commission)
# paye / livre        → (le vendeur annule) → rembourse : acheteur recrédité
# paye / livre        → (une partie ouvre un litige) → litige → l'admin tranche
# attente_*           → (une partie annule) → annule

STATUS_LABELS = {
    "attente_acceptation": "En attente d'acceptation",
    "attente_paiement": "En attente du paiement",
    "paye": "Payé — argent bloqué",
    "livre": "Livré — en attente de confirmation",
    "litige": "Litige en cours",
    "termine": "Terminé",
    "rembourse": "Remboursé",
    "annule": "Annulé",
}

def _uname(conn, uid):
    r = conn.execute("SELECT username, first_name FROM users WHERE user_id = ?", (uid,)).fetchone()
    if not r:
        return str(uid)
    return "@" + r["username"] if r["username"] else (r["first_name"] or str(uid))

def deal_json(conn, d, me):
    fee = round(d["amount"] * d["fee_percent"] / 100, 2)
    return {
        "id": d["id"], "title": d["title"], "description": d["description"],
        "amount": d["amount"], "fee_percent": d["fee_percent"], "fee": fee,
        "seller_gets": round(d["amount"] - fee, 2),
        "status": d["status"], "status_label": STATUS_LABELS.get(d["status"], d["status"]),
        "role": "acheteur" if me == d["buyer_id"] else "vendeur" if me == d["seller_id"] else "admin",
        "buyer": _uname(conn, d["buyer_id"]), "seller": _uname(conn, d["seller_id"]),
        "buyer_id": d["buyer_id"], "seller_id": d["seller_id"],
        "creator_is_me": d["creator_id"] == me,
        "dispute_reason": d["dispute_reason"],
        "created_at": d["created_at"], "updated_at": d["updated_at"],
    }

def _log(conn, uid, typ, amount, desc):
    conn.execute("INSERT INTO transactions (user_id, type, amount, description) VALUES (?, ?, ?, ?)",
                 (uid, typ, amount, desc))

def _notify_later(msgs):
    """msgs : liste de (chat_id, texte) envoyés en arrière-plan."""
    def run():
        for cid, txt in msgs:
            tg_send(cid, txt)
    if msgs:
        threading.Thread(target=run, daemon=True).start()

def _release_to_seller(conn, d, reason):
    fee = round(d["amount"] * d["fee_percent"] / 100, 2)
    net = round(d["amount"] - fee, 2)
    conn.execute("UPDATE users SET balance = balance + ? WHERE user_id = ?", (net, d["seller_id"]))
    _log(conn, d["seller_id"], "escrow_recu", net, f"Escrow #{d['id']} : {d['title']}" + (f" (commission {fee:.2f})" if fee else ""))
    conn.execute("UPDATE deals SET status = 'termine', updated_at = datetime('now') WHERE id = ?", (d["id"],))
    return net

def _refund_buyer(conn, d):
    conn.execute("UPDATE users SET balance = balance + ? WHERE user_id = ?", (d["amount"], d["buyer_id"]))
    _log(conn, d["buyer_id"], "escrow_rembourse", d["amount"], f"Remboursement escrow #{d['id']} : {d['title']}")
    conn.execute("UPDATE deals SET status = 'rembourse', updated_at = datetime('now') WHERE id = ?", (d["id"],))

@app.route("/api/deals")
@require_auth
def api_deals():
    me = request.tg_user["id"]
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM deals WHERE buyer_id = ? OR seller_id = ? ORDER BY updated_at DESC LIMIT 100",
        (me, me)).fetchall()
    out = [deal_json(conn, d, me) for d in rows]
    conn.close()
    return jsonify({"deals": out, "fee_percent": ESCROW_FEE})

@app.route("/api/deals", methods=["POST"])
@require_auth
def api_deal_create():
    me = request.tg_user["id"]
    data = request.get_json() or {}
    role = data.get("role")
    other = (data.get("counterparty") or "").strip().lstrip("@").lower()
    title = (data.get("title") or "").strip()[:120]
    desc = (data.get("description") or "").strip()[:1000]
    try:
        amount = round(float(data.get("amount")), 2)
    except (TypeError, ValueError):
        return jsonify({"error": "Montant invalide"}), 400
    if role not in ("acheteur", "vendeur"):
        return jsonify({"error": "Choisis si tu es l'acheteur ou le vendeur"}), 400
    if not other or not title:
        return jsonify({"error": "Indique le @ de l'autre personne et l'objet de la transaction"}), 400
    if amount <= 0:
        return jsonify({"error": "Le montant doit être supérieur à 0"}), 400
    conn = get_db()
    o = conn.execute("SELECT user_id FROM users WHERE LOWER(username) = ? AND verified = 1", (other,)).fetchone()
    if not o:
        conn.close()
        return jsonify({"error": f"@{other} n'a pas encore démarré le bot. Demande-lui d'ouvrir le bot et de taper /start."}), 404
    if o["user_id"] == me:
        conn.close()
        return jsonify({"error": "Tu ne peux pas faire une transaction avec toi-même"}), 400
    buyer, seller = (me, o["user_id"]) if role == "acheteur" else (o["user_id"], me)
    cur = conn.execute(
        "INSERT INTO deals (buyer_id, seller_id, creator_id, title, description, amount, fee_percent) "
        "VALUES (?, ?, ?, ?, ?, ?, ?)", (buyer, seller, me, title, desc, amount, ESCROW_FEE))
    conn.commit()
    d = conn.execute("SELECT * FROM deals WHERE id = ?", (cur.lastrowid,)).fetchone()
    res = deal_json(conn, d, me)
    who = _uname(conn, me)
    conn.close()
    _notify_later([(o["user_id"],
        f"🤝 Nouvelle transaction escrow #{d['id']}\n\n{who} te propose : {title}\n"
        f"💰 Montant : {amount:.2f} {CURRENCY}\nTu es le {'vendeur' if role == 'acheteur' else 'acheteur'}.\n\n"
        f"Ouvre l'application pour accepter ou refuser.")])
    return jsonify(res)

@app.route("/api/deals/<int:deal_id>/action", methods=["POST"])
@require_auth
def api_deal_action(deal_id):
    me = request.tg_user["id"]
    data = request.get_json() or {}
    action = data.get("action")
    conn = get_db()
    msgs = []
    try:
        conn.execute("BEGIN IMMEDIATE")
        d = conn.execute("SELECT * FROM deals WHERE id = ?", (deal_id,)).fetchone()
        if not d or me not in (d["buyer_id"], d["seller_id"]):
            conn.rollback()
            return jsonify({"error": "Transaction introuvable"}), 404
        is_buyer, st = me == d["buyer_id"], d["status"]
        other = d["seller_id"] if is_buyer else d["buyer_id"]
        who, tag = _uname(conn, me), f"#{d['id']} « {d['title']} »"

        def bad(msg="Action impossible à ce stade"):
            conn.rollback()
            return jsonify({"error": msg}), 400

        if action == "accept":
            if st != "attente_acceptation" or d["creator_id"] == me:
                return bad()
            conn.execute("UPDATE deals SET status='attente_paiement', updated_at=datetime('now') WHERE id=?", (deal_id,))
            msgs.append((other, f"✅ {who} a accepté la transaction {tag}." +
                         ("" if is_buyer else "\n💳 Tu peux maintenant payer dans l'application.")))
            if is_buyer:
                msgs.append((me, f"💳 Transaction {tag} acceptée : paie {d['amount']:.2f} {CURRENCY} dans l'application pour bloquer l'argent."))
        elif action == "cancel":
            if st not in ("attente_acceptation", "attente_paiement"):
                return bad("Le paiement est déjà fait : utilise « Rembourser » (vendeur) ou « Ouvrir un litige ».")
            conn.execute("UPDATE deals SET status='annule', updated_at=datetime('now') WHERE id=?", (deal_id,))
            msgs.append((other, f"❌ {who} a annulé la transaction {tag}."))
        elif action == "pay":
            if st != "attente_paiement" or not is_buyer:
                return bad()
            bal = conn.execute("SELECT balance FROM users WHERE user_id=?", (me,)).fetchone()["balance"]
            if bal < d["amount"]:
                return bad(f"Solde insuffisant : il manque {d['amount'] - bal:.2f} {CURRENCY}. Recharge ton compte d'abord.")
            conn.execute("UPDATE users SET balance = balance - ? WHERE user_id = ?", (d["amount"], me))
            _log(conn, me, "escrow_bloque", -d["amount"], f"Paiement escrow #{d['id']} : {d['title']}")
            conn.execute("UPDATE deals SET status='paye', updated_at=datetime('now') WHERE id=?", (deal_id,))
            msgs.append((other, f"🔒 {who} a payé {d['amount']:.2f} {CURRENCY} pour {tag}.\n"
                                f"L'argent est bloqué en escrow. Livre maintenant, puis marque « Livré » dans l'application."))
        elif action == "delivered":
            if st != "paye" or is_buyer:
                return bad()
            conn.execute("UPDATE deals SET status='livre', updated_at=datetime('now') WHERE id=?", (deal_id,))
            msgs.append((other, f"📦 {who} indique avoir livré {tag}.\nVérifie puis confirme la réception dans l'application "
                                f"(ou ouvre un litige en cas de problème)."))
        elif action == "confirm":
            if st not in ("paye", "livre") or not is_buyer:
                return bad()
            net = _release_to_seller(conn, d, "confirmation")
            msgs.append((other, f"💰 {who} a confirmé la réception de {tag}.\n+{net:.2f} {CURRENCY} ajoutés à ton solde."))
        elif action == "refund":
            if st not in ("paye", "livre") or is_buyer:
                return bad()
            _refund_buyer(conn, d)
            msgs.append((other, f"↩️ {who} a annulé {tag} : {d['amount']:.2f} {CURRENCY} remboursés sur ton solde."))
        elif action == "dispute":
            if st not in ("paye", "livre"):
                return bad()
            reason = (data.get("reason") or "").strip()[:500] or "Non précisé"
            conn.execute("UPDATE deals SET status='litige', dispute_reason=?, dispute_by=?, updated_at=datetime('now') "
                         "WHERE id=?", (reason, me, deal_id))
            msgs.append((other, f"⚖️ {who} a ouvert un litige sur {tag}.\nMotif : {reason}\nL'administrateur va trancher."))
            for a in ADMIN_IDS:
                msgs.append((a, f"⚖️ LITIGE escrow {tag}\nOuvert par {who}\n"
                                f"Acheteur : {_uname(conn, d['buyer_id'])} · Vendeur : {_uname(conn, d['seller_id'])}\n"
                                f"Montant bloqué : {d['amount']:.2f} {CURRENCY}\nMotif : {reason}\n\n"
                                f"Tranche dans l'application → Admin → Litiges."))
        else:
            return bad("Action inconnue")
        conn.commit()
        d = conn.execute("SELECT * FROM deals WHERE id = ?", (deal_id,)).fetchone()
        res = deal_json(conn, d, me)
        res["balance"] = conn.execute("SELECT balance FROM users WHERE user_id=?", (me,)).fetchone()["balance"]
    finally:
        conn.close()
    _notify_later(msgs)
    return jsonify(res)

@app.route("/api/admin/deals")
@require_auth
@require_admin
def api_admin_deals():
    status = request.args.get("status")
    conn = get_db()
    q = "SELECT * FROM deals" + (" WHERE status = ?" if status else "") + " ORDER BY updated_at DESC LIMIT 100"
    rows = conn.execute(q, (status,) if status else ()).fetchall()
    out = [deal_json(conn, d, request.tg_user["id"]) for d in rows]
    conn.close()
    return jsonify(out)

@app.route("/api/admin/deals/<int:deal_id>/resolve", methods=["POST"])
@require_auth
@require_admin
def api_admin_resolve(deal_id):
    to = (request.get_json() or {}).get("to")
    if to not in ("vendeur", "acheteur"):
        return jsonify({"error": "Choisis vendeur ou acheteur"}), 400
    conn = get_db()
    msgs = []
    try:
        conn.execute("BEGIN IMMEDIATE")
        d = conn.execute("SELECT * FROM deals WHERE id = ?", (deal_id,)).fetchone()
        if not d or d["status"] not in ("paye", "livre", "litige"):
            conn.rollback()
            return jsonify({"error": "Cette transaction n'a pas d'argent bloqué"}), 400
        tag = f"#{d['id']} « {d['title']} »"
        if to == "vendeur":
            net = _release_to_seller(conn, d, "admin")
            msgs += [(d["seller_id"], f"⚖️ Décision admin sur {tag} : en ta faveur. +{net:.2f} {CURRENCY} sur ton solde."),
                     (d["buyer_id"], f"⚖️ Décision admin sur {tag} : l'argent a été versé au vendeur.")]
        else:
            _refund_buyer(conn, d)
            msgs += [(d["buyer_id"], f"⚖️ Décision admin sur {tag} : en ta faveur. {d['amount']:.2f} {CURRENCY} remboursés."),
                     (d["seller_id"], f"⚖️ Décision admin sur {tag} : l'acheteur a été remboursé.")]
        conn.commit()
    finally:
        conn.close()
    _notify_later(msgs)
    return jsonify({"success": True})

# ─── Retraits ────────────────────────────────────────────────────

@app.route("/api/withdrawals")
@require_auth
def api_withdrawals():
    conn = get_db()
    rows = conn.execute("SELECT * FROM withdrawals WHERE user_id = ? ORDER BY id DESC LIMIT 20",
                        (request.tg_user["id"],)).fetchall()
    conn.close()
    return jsonify({"min": MIN_WITHDRAW, "items": [dict(r) for r in rows]})

@app.route("/api/withdrawals", methods=["POST"])
@require_auth
def api_withdraw_request():
    me = request.tg_user["id"]
    data = request.get_json() or {}
    method = (data.get("method") or "").strip()[:40]
    address = (data.get("address") or "").strip()[:200]
    try:
        amount = round(float(data.get("amount")), 2)
    except (TypeError, ValueError):
        return jsonify({"error": "Montant invalide"}), 400
    if amount < MIN_WITHDRAW:
        return jsonify({"error": f"Retrait minimum : {MIN_WITHDRAW:.2f} {CURRENCY}"}), 400
    if not method or not address:
        return jsonify({"error": "Indique la méthode et l'adresse de réception"}), 400
    conn = get_db()
    try:
        conn.execute("BEGIN IMMEDIATE")
        bal = conn.execute("SELECT balance FROM users WHERE user_id=?", (me,)).fetchone()["balance"]
        if bal < amount:
            conn.rollback()
            return jsonify({"error": "Solde insuffisant"}), 400
        conn.execute("UPDATE users SET balance = balance - ? WHERE user_id = ?", (amount, me))
        cur = conn.execute("INSERT INTO withdrawals (user_id, amount, method, address) VALUES (?, ?, ?, ?)",
                           (me, amount, method, address))
        _log(conn, me, "retrait", -amount, f"Demande de retrait #{cur.lastrowid} ({method})")
        conn.commit()
        who = _uname(conn, me)
        new_bal = bal - amount
    finally:
        conn.close()
    _notify_later([(a, f"💸 Demande de retrait #{cur.lastrowid}\n{who} : {amount:.2f} {CURRENCY}\n"
                       f"Méthode : {method}\nAdresse : {address}\n\nÀ traiter dans l'application → Admin → Retraits.")
                   for a in ADMIN_IDS])
    return jsonify({"success": True, "balance": new_bal})

@app.route("/api/admin/withdrawals")
@require_auth
@require_admin
def api_admin_withdrawals():
    conn = get_db()
    rows = conn.execute("SELECT * FROM withdrawals WHERE status = 'en_attente' ORDER BY id").fetchall()
    out = [dict(r, user=_uname(conn, r["user_id"])) for r in rows]
    conn.close()
    return jsonify(out)

@app.route("/api/admin/withdrawals/<int:wid>", methods=["POST"])
@require_auth
@require_admin
def api_admin_withdrawal_process(wid):
    action = (request.get_json() or {}).get("action")
    if action not in ("paye", "refuse"):
        return jsonify({"error": "Action invalide"}), 400
    conn = get_db()
    try:
        conn.execute("BEGIN IMMEDIATE")
        w = conn.execute("SELECT * FROM withdrawals WHERE id = ? AND status = 'en_attente'", (wid,)).fetchone()
        if not w:
            conn.rollback()
            return jsonify({"error": "Retrait déjà traité ou introuvable"}), 400
        conn.execute("UPDATE withdrawals SET status = ?, processed_at = datetime('now') WHERE id = ?", (action, wid))
        if action == "refuse":
            conn.execute("UPDATE users SET balance = balance + ? WHERE user_id = ?", (w["amount"], w["user_id"]))
            _log(conn, w["user_id"], "credit", w["amount"], f"Retrait #{wid} refusé : montant recrédité")
        conn.commit()
    finally:
        conn.close()
    _notify_later([(w["user_id"],
        f"✅ Ton retrait #{wid} de {w['amount']:.2f} {CURRENCY} a été envoyé ({w['method']})." if action == "paye"
        else f"❌ Ton retrait #{wid} a été refusé. {w['amount']:.2f} {CURRENCY} recrédités sur ton solde.")])
    return jsonify({"success": True})

# ─── Notifications Telegram ──────────────────────────────────────

def notify_admin_sale(user, product, new_balance, price=None):
    """Notifie l'admin d'une vente."""
    username = user["username"] or user["first_name"]
    price = product["price"] if price is None else price
    text = (
        f"🔔 Vente !\n\n"
        f"👤 @{username} (ID: {user['user_id']})\n"
        f"📦 {product['name']}\n"
        f"💰 {price:.2f}{CURRENCY}\n"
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

import random
from io import BytesIO

_captchas: dict[int, str] = {}  # user_id -> code attendu

def make_captcha_image(code: str) -> BytesIO:
    """Image avec le code en chiffres colorés et décalés + bruit."""
    from PIL import Image, ImageDraw, ImageFont
    img = Image.new("RGB", (360, 140), (255, 255, 255))
    d = ImageDraw.Draw(img)
    try:
        font = ImageFont.load_default(size=44)
    except TypeError:
        font = ImageFont.load_default()
    for _ in range(6):
        d.line([(random.randint(0, 360), random.randint(0, 140)),
                (random.randint(0, 360), random.randint(0, 140))],
               fill=tuple(random.randint(150, 230) for _ in range(3)), width=2)
    x = 70
    for ch in code:
        color = tuple(random.randint(0, 140) for _ in range(3))
        d.text((x, 45 + random.randint(-18, 18)), ch, fill=color, font=font)
        x += 55 + random.randint(-6, 8)
    buf = BytesIO()
    img.save(buf, "PNG")
    buf.seek(0)
    return buf

async def send_captcha(chat, user_id: int):
    code = f"{random.randint(1000, 9999)}"
    _captchas[user_id] = code
    options = {code}
    while len(options) < 8:
        options.add(f"{random.randint(1000, 9999)}")
    options = list(options)
    random.shuffle(options)
    kb = [[InlineKeyboardButton(o, callback_data=f"cap:{o}") for o in options[i:i + 4]]
          for i in (0, 4)]
    await chat.send_photo(photo=make_captcha_image(code),
                          caption="🤖 Vérification : choisis le nombre affiché sur l'image",
                          reply_markup=InlineKeyboardMarkup(kb))

def profile_text(p: dict) -> str:
    return (f"🏪 {SHOP_NAME}\n\n"
            f"🆔 ID : {p['user_id']}\n"
            f"💰 Solde : {p['balance']:.2f} {CURRENCY}\n"
            f"🤝 Transactions escrow terminées : {p['deals']}\n\n"
            f"🔒 Paiement sécurisé : l'argent reste bloqué jusqu'à ce que l'acheteur confirme la réception.")

def main_keyboard() -> InlineKeyboardMarkup:
    rows = [[InlineKeyboardButton("🔒 Ouvrir l'escrow", web_app=WebAppInfo(url=WEBAPP_URL))]]
    links = [("💬 Chat", CHAT_URL), ("📰 Actualités", NEWS_URL)]
    row = [InlineKeyboardButton(t, url=u) for t, u in links if u]
    if row:
        rows.append(row)
    if SUPPORT_URL:
        rows.append([InlineKeyboardButton("🆘 Support", url=SUPPORT_URL)])
    return InlineKeyboardMarkup(rows)

async def bot_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    u = update.effective_user
    upsert_user({"id": u.id, "username": u.username, "first_name": u.first_name,
                 "last_name": u.last_name})
    prof = user_profile(u.id)
    if not prof["verified"]:
        await send_captcha(update.effective_chat, u.id)
        return
    await update.effective_chat.send_message(profile_text(prof), reply_markup=main_keyboard())

async def bot_captcha_answer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    uid = q.from_user.id
    answer = q.data.split(":", 1)[1]
    expected = _captchas.get(uid)
    if expected is None:
        await q.answer("Tape /start pour recommencer")
        return
    if answer != expected:
        await q.answer("❌ Mauvais nombre, réessaie", show_alert=True)
        await q.message.delete()
        await send_captcha(q.message.chat, uid)
        return
    _captchas.pop(uid, None)
    conn = get_db()
    cur = conn.execute("UPDATE users SET verified = 1 WHERE user_id = ? AND verified = 0", (uid,))
    if cur.rowcount and REG_BONUS > 0:
        conn.execute("UPDATE users SET balance = balance + ? WHERE user_id = ?", (REG_BONUS, uid))
        conn.execute("INSERT INTO transactions (user_id, type, amount, description) "
                     "VALUES (?, 'credit', ?, 'Bonus d''inscription')", (uid, REG_BONUS))
    conn.commit()
    conn.close()
    await q.answer("✅ Vérifié !")
    await q.message.delete()
    if cur.rowcount and REG_BONUS > 0:
        await q.message.chat.send_message(f"🎁 Tu as reçu {REG_BONUS:g} {CURRENCY} de bonus d'inscription !")
    await q.message.chat.send_message(profile_text(user_profile(uid)), reply_markup=main_keyboard())

async def bot_discount(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Admin : /remise @user 10"""
    if update.effective_user.id not in ADMIN_IDS:
        return
    if len(context.args) < 2:
        await update.message.reply_text("Usage : /remise @user pourcentage")
        return
    username = context.args[0].lstrip("@")
    try:
        disc = float(context.args[1].rstrip("%"))
        assert 0 <= disc <= 100
    except (ValueError, AssertionError):
        await update.message.reply_text("❌ Pourcentage invalide (0 à 100)")
        return
    conn = get_db()
    cur = conn.execute("UPDATE users SET discount = ? WHERE username = ?", (disc, username))
    conn.commit()
    conn.close()
    await update.message.reply_text(
        f"✅ Remise de {disc:g} % pour @{username}" if cur.rowcount else f"❌ @{username} introuvable")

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

def build_bot_application(with_updater: bool):
    b = (Application.builder().token(BOT_TOKEN)
         .connect_timeout(20).read_timeout(30).write_timeout(30).pool_timeout(30))
    b = b.get_updates_read_timeout(40) if with_updater else b.updater(None)
    application = b.build()
    application.add_handler(CommandHandler("start", bot_start))
    application.add_handler(CommandHandler("profil", bot_start))
    application.add_handler(CommandHandler("credit", bot_credit))
    application.add_handler(CommandHandler("remise", bot_discount))
    application.add_handler(CallbackQueryHandler(bot_captcha_answer, pattern=r"^cap:"))

    async def on_error(update, context):
        logger.error(f"Erreur bot : {context.error!r}")
    application.add_error_handler(on_error)
    return application

def run_bot_polling():
    """Mode local (pas d'URL https) : le bot interroge Telegram en boucle."""
    import asyncio, time
    delay = 5
    while True:
        try:
            asyncio.set_event_loop(asyncio.new_event_loop())
            logger.info("🤖 Bot en écoute (polling)")
            build_bot_application(True).run_polling(
                allowed_updates=Update.ALL_TYPES, stop_signals=None, close_loop=True)
            delay = 5
        except Exception as e:
            logger.error(f"Bot arrêté ({e!r}), nouvel essai dans {delay}s")
        time.sleep(delay)
        delay = min(delay * 2, 120)

# ─── Mode webhook (production) ───────────────────────────────────
# Telegram envoie chaque message à l'URL du site : pas de boucle qui peut se bloquer,
# et un message réveille le site s'il est en veille.
import asyncio
import hashlib
import time as _time

USE_WEBHOOK = WEBAPP_URL.startswith("https://")
WEBHOOK_PATH = "/tg/" + hashlib.sha256(("path" + BOT_TOKEN).encode()).hexdigest()[:32]
WEBHOOK_SECRET = hashlib.sha256(("secret" + BOT_TOKEN).encode()).hexdigest()[:48]
_bot = {"pid": None, "app": None, "loop": None, "ready": threading.Event()}
_bot_lock = threading.Lock()

def _bot_loop_thread(ready: threading.Event):
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    delay = 5
    while True:
        try:
            application = build_bot_application(False)
            loop.run_until_complete(application.initialize())
            loop.run_until_complete(application.start())
            loop.run_until_complete(application.bot.set_webhook(
                url=WEBAPP_URL.rstrip("/") + WEBHOOK_PATH, secret_token=WEBHOOK_SECRET,
                allowed_updates=Update.ALL_TYPES))
            _bot["app"], _bot["loop"] = application, loop
            ready.set()
            logger.info("🤖 Bot prêt (webhook)")
            break
        except Exception as e:
            logger.error(f"Démarrage du bot impossible ({e!r}), nouvel essai dans {delay}s")
            _time.sleep(delay)
            delay = min(delay * 2, 120)
    loop.run_forever()

def ensure_bot():
    """Démarre la boucle du bot dans CE processus (une seule fois par processus)."""
    if not BOT_TOKEN or _bot["pid"] == os.getpid():
        return
    with _bot_lock:
        if _bot["pid"] == os.getpid():
            return
        ev = threading.Event()
        _bot.update(pid=os.getpid(), app=None, loop=None, ready=ev)
        threading.Thread(target=_bot_loop_thread, args=(ev,), daemon=True).start()

@app.route(WEBHOOK_PATH, methods=["POST"])
def telegram_webhook():
    ok_secret = request.headers.get("X-Telegram-Bot-Api-Secret-Token") == WEBHOOK_SECRET
    logger.info(f"📩 Webhook reçu (clé {'ok' if ok_secret else 'INCORRECTE'})")
    if not ok_secret:
        return "forbidden", 403
    ensure_bot()
    if not _bot["ready"].wait(45):
        return "not ready", 503  # Telegram renverra le message un peu plus tard
    upd = Update.de_json(request.get_json(force=True), _bot["app"].bot)
    fut = asyncio.run_coroutine_threadsafe(_bot["app"].process_update(upd), _bot["loop"])
    try:
        fut.result(timeout=55)
    except Exception as e:
        logger.error(f"Traitement du message échoué : {e!r}")
    return "ok"

@app.route("/health")
def health():
    ensure_bot()
    out = {"ok": True, "bot_ready": _bot["ready"].is_set(), "mode": "webhook" if USE_WEBHOOK else "polling"}
    if USE_WEBHOOK and _bot["ready"].wait(20):
        try:
            info = asyncio.run_coroutine_threadsafe(_bot["app"].bot.get_webhook_info(), _bot["loop"]).result(15)
            out.update(webhook_ok=info.url == WEBAPP_URL.rstrip("/") + WEBHOOK_PATH, webhook_set=bool(info.url),
                       pending=info.pending_update_count, last_error=info.last_error_message,
                       last_error_date=str(info.last_error_date) if info.last_error_date else None)
            if not info.url:  # webhook supprimé (ex. par une ancienne version) : on le remet
                asyncio.run_coroutine_threadsafe(_bot["app"].bot.set_webhook(
                    url=WEBAPP_URL.rstrip("/") + WEBHOOK_PATH, secret_token=WEBHOOK_SECRET,
                    allowed_updates=Update.ALL_TYPES), _bot["loop"]).result(15)
                out["webhook_reset"] = True
        except Exception as e:
            out["webhook_error"] = repr(e)
    return jsonify(out)

# ─── Démarrage (fonctionne avec gunicorn ET python app.py) ───────

_started = False

def start_background():
    global _started
    if _started:
        return
    _started = True
    init_db()
    if not BOT_TOKEN:
        logger.warning("BOT_TOKEN absent : bot non démarré")
    # Le bot n'est PAS lancé ici : gunicorn peut importer ce fichier dans son processus
    # principal puis le copier (fork). Un thread lancé avant la copie bloque la copie.
    # Il est donc lancé à la première requête, dans le processus qui répond (ci-dessous).

@app.before_request
def _start_bot_in_this_process():
    if USE_WEBHOOK:
        ensure_bot()

start_background()

if __name__ == "__main__":
    if BOT_TOKEN:
        if USE_WEBHOOK:
            ensure_bot()
        else:
            threading.Thread(target=run_bot_polling, daemon=True).start()
    logger.info(f"🌐 Serveur web sur le port {PORT}")
    app.run(host="0.0.0.0", port=PORT, debug=False)
