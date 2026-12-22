"""
Bot Telegram ESCROW SYSTEM (acheteur ↔ vendeur) — 100 % dans Telegram, en français et en anglais.

Le petit serveur Flask ne sert qu'à recevoir les messages de Telegram (webhook)
et à afficher un diagnostic sur /health. Tout le reste se passe dans le bot.
"""

import os
import re
import html
import json
import random
import sqlite3
import logging
import asyncio
import hashlib
import threading
import time as _time
import urllib.request
import urllib.parse
import urllib.error
from io import BytesIO

from flask import Flask, request, jsonify
from telegram import (Update, InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup,
                      BotCommand, MenuButtonCommands)
from i18n import tr, K, LANGS, LANG_LABELS
from telegram.ext import (Application, CommandHandler, CallbackQueryHandler, MessageHandler,
                          ContextTypes, filters)

# ─── Configuration ───────────────────────────────────────────────
BOT_TOKEN = os.getenv("BOT_TOKEN", "")
ADMIN_IDS = [int(x) for x in os.getenv("ADMIN_IDS", "").split(",") if x.strip()]
DB_PATH = os.getenv("DB_PATH", "escrow.db")
PUBLIC_URL = os.getenv("WEBAPP_URL", "")        # adresse publique du serveur (pour le webhook)
CURRENCY = os.getenv("CURRENCY", "$")
BOT_NAME = os.getenv("BOT_NAME", "Escrow System")
ESCROW_FEE = float(os.getenv("ESCROW_FEE", "0"))      # commission en %, payée par le vendeur
MIN_WITHDRAW = float(os.getenv("MIN_WITHDRAW", "1"))
REG_BONUS = float(os.getenv("REG_BONUS", "0"))
REF_BONUS = float(os.getenv("REF_BONUS", "1"))        # bonus du parrain quand un filleul termine sa 1re transaction
REF_MIN_DEAL = float(os.getenv("REF_MIN_DEAL", "10"))  # montant minimum de cette transaction (anti-triche)
SUPPORT_URL = os.getenv("SUPPORT_URL", "")
CHAT_URL = os.getenv("CHAT_URL", "")
NEWS_URL = os.getenv("NEWS_URL", "")
RECHARGE_INFO = os.getenv("RECHARGE_INFO", "")       # texte : comment recharger (adresse USDT, etc.)
PORT = int(os.getenv("PORT", "5000"))

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)
logging.getLogger("httpx").setLevel(logging.WARNING)  # sinon le jeton apparaît dans les logs
logger = logging.getLogger(__name__)

E = html.escape  # échappe le texte des utilisateurs (messages en HTML)


def money(v) -> str:
    return f"{float(v):.2f} {CURRENCY}"


def parse_amount(txt: str):
    m = re.search(r"\d+(?:[.,]\d{1,2})?", txt or "")
    if not m:
        return None
    v = round(float(m.group(0).replace(",", ".")), 2)
    return v if v > 0 else None


# ─── Envoi de messages hors du bot (notifications) ───────────────

def tg_api(method, payload):
    req = urllib.request.Request(f"https://api.telegram.org/bot{BOT_TOKEN}/{method}",
                                 data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=15).read() or b"{}")


def tg_send(chat_id, text, markup=None):
    if not BOT_TOKEN:
        return
    payload = {"chat_id": chat_id, "text": text, "parse_mode": "HTML", "disable_web_page_preview": True}
    if markup:
        payload["reply_markup"] = markup
    try:
        tg_api("sendMessage", payload)
    except Exception as e:
        logger.error(f"Notification échouée ({chat_id}) : {e}")


def broadcast(admin_id, from_chat, message_id):
    """Copie un message de l'admin à tous les utilisateurs, en arrière-plan (≈ 20 messages/seconde)."""
    def run():
        conn = get_db()
        ids = [r[0] for r in conn.execute("SELECT user_id FROM users WHERE verified = 1 OR user_id IN (%s)"
                                          % ",".join(str(a) for a in (ADMIN_IDS or [0])))]
        conn.close()
        ok = fail = 0
        for cid in ids:
            if cid == admin_id:
                continue
            for attempt in (1, 2):
                try:
                    tg_api("copyMessage", {"chat_id": cid, "from_chat_id": from_chat, "message_id": message_id})
                    ok += 1
                    break
                except urllib.error.HTTPError as e:
                    if e.code == 429 and attempt == 1:  # trop rapide : Telegram demande d'attendre
                        try:
                            wait = json.loads(e.read()).get("parameters", {}).get("retry_after", 5)
                        except Exception:
                            wait = 5
                        _time.sleep(wait + 1)
                        continue
                    fail += 1
                    break
                except Exception:
                    fail += 1
                    break
            _time.sleep(0.05)
        tg_send(admin_id, tr(user_lang(admin_id), "bc_done", ok=ok, fail=fail))
    threading.Thread(target=run, daemon=True).start()


def notify(msgs):
    """msgs : liste de (chat_id, clé du texte, paramètres, deal_id ou None). Envoi en arrière-plan,
    chaque message dans la langue de son destinataire."""
    def run():
        for cid, key, kw, deal_id in msgs:
            lang = user_lang(cid)
            mk = None
            if deal_id:
                mk = {"inline_keyboard": [[{"text": tr(lang, "btn_view", did=deal_id),
                                            "callback_data": f"d:{deal_id}:view"}]]}
            tg_send(cid, tr(lang, key, **kw), mk)
    if msgs:
        threading.Thread(target=run, daemon=True).start()


# ─── Base de données ─────────────────────────────────────────────

def get_db():
    conn = sqlite3.connect(DB_PATH, timeout=15)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


def init_db():
    d = os.path.dirname(DB_PATH)
    if d:
        os.makedirs(d, exist_ok=True)
    conn = get_db()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT, first_name TEXT, last_name TEXT,
            balance REAL NOT NULL DEFAULT 0,
            verified INTEGER NOT NULL DEFAULT 0,
            lang TEXT,
            created_at TEXT DEFAULT (datetime('now'))
        );
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL, type TEXT NOT NULL, amount REAL NOT NULL,
            description TEXT, created_at TEXT DEFAULT (datetime('now'))
        );
        CREATE TABLE IF NOT EXISTS deals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            buyer_id INTEGER NOT NULL, seller_id INTEGER NOT NULL, creator_id INTEGER NOT NULL,
            title TEXT NOT NULL, description TEXT, amount REAL NOT NULL,
            fee_percent REAL NOT NULL DEFAULT 0,
            status TEXT NOT NULL DEFAULT 'attente_acceptation',
            dispute_reason TEXT, dispute_by INTEGER,
            created_at TEXT DEFAULT (datetime('now')), updated_at TEXT DEFAULT (datetime('now'))
        );
        CREATE TABLE IF NOT EXISTS withdrawals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL, amount REAL NOT NULL, method TEXT NOT NULL, address TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'en_attente',
            created_at TEXT DEFAULT (datetime('now')), processed_at TEXT
        );
    """)
    for col in ("verified INTEGER NOT NULL DEFAULT 0", "lang TEXT", "referrer_id INTEGER",
                "ref_paid INTEGER NOT NULL DEFAULT 0"):  # base créée par l'ancienne version
        try:
            conn.execute(f"ALTER TABLE users ADD COLUMN {col}")
        except sqlite3.OperationalError:
            pass
    conn.commit()
    conn.close()


def upsert_user(u):
    conn = get_db()
    conn.execute(
        "INSERT INTO users (user_id, username, first_name, last_name, lang) VALUES (?, ?, ?, ?, ?) "
        "ON CONFLICT(user_id) DO UPDATE SET username=excluded.username, "
        "first_name=excluded.first_name, last_name=excluded.last_name, lang=COALESCE(users.lang, excluded.lang)",
        (u.id, u.username or "", u.first_name or "", u.last_name or "", detect_lang(u)))
    conn.commit()
    conn.close()


def detect_lang(u):
    """Langue de départ : celle de l'appli Telegram de la personne si le bot la parle, sinon anglais."""
    code = (getattr(u, "language_code", "") or "").lower().split("-")[0]
    return code if code in LANGS else "en"


def user_lang(uid):
    conn = get_db()
    r = conn.execute("SELECT lang FROM users WHERE user_id = ?", (uid,)).fetchone()
    conn.close()
    return r["lang"] if r and r["lang"] in LANGS else "fr"


def set_lang(uid, lang):
    conn = get_db()
    conn.execute("UPDATE users SET lang = ? WHERE user_id = ?", (lang, uid))
    conn.commit()
    conn.close()


def set_referrer(uid, ref):
    """Enregistre le parrain d'un NOUVEL utilisateur (pas encore passé par le captcha)."""
    if ref == uid:
        return
    conn = get_db()
    conn.execute("UPDATE users SET referrer_id = ? WHERE user_id = ? AND referrer_id IS NULL AND verified = 0 "
                 "AND EXISTS (SELECT 1 FROM users WHERE user_id = ?)", (ref, uid, ref))
    conn.commit()
    conn.close()


def get_user(uid):
    conn = get_db()
    r = conn.execute("SELECT * FROM users WHERE user_id = ?", (uid,)).fetchone()
    conn.close()
    return r


def is_verified(uid):
    if uid in ADMIN_IDS:
        return True
    r = get_user(uid)
    return bool(r and r["verified"])


def uname(conn, uid):
    r = conn.execute("SELECT username, first_name FROM users WHERE user_id = ?", (uid,)).fetchone()
    if not r:
        return str(uid)
    return "@" + r["username"] if r["username"] else (r["first_name"] or str(uid))


def log_tx(conn, uid, typ, amount, desc):
    conn.execute("INSERT INTO transactions (user_id, type, amount, description) VALUES (?, ?, ?, ?)",
                 (uid, typ, amount, desc))


# ─── Logique escrow (indépendante de l'affichage) ────────────────
#
# attente_acceptation → l'autre partie accepte → attente_paiement
# attente_paiement    → l'acheteur paie (argent bloqué) → paye
# paye                → le vendeur marque livré → livre
# paye / livre        → l'acheteur confirme → termine (vendeur crédité, moins la commission)
# paye / livre        → le vendeur rembourse → rembourse
# paye / livre        → litige → l'admin tranche
# attente_*           → annulation → annule

STATUS_ICO = {"attente_acceptation": "⏳", "attente_paiement": "💳", "paye": "🔒", "livre": "📦",
              "litige": "⚖️", "termine": "✅", "rembourse": "↩️", "annule": "❌"}


class EscrowError(Exception):
    """Erreur affichable : clé de traduction + paramètres."""
    def __init__(self, key, **kw):
        super().__init__(key)
        self.key, self.kw = key, kw

    def text(self, lang):
        return tr(lang, self.key, **self.kw)


def fee_of(d):
    return round(d["amount"] * d["fee_percent"] / 100, 2)


def tag_of(d):
    return f"#{d['id']} « {E(d['title'])} »"


def create_deal(me, role, other, title, amount, desc=""):
    other = (other or "").strip().lstrip("@").lower()
    if role not in ("acheteur", "vendeur"):
        raise EscrowError("e_role")
    conn = get_db()
    try:
        o = conn.execute("SELECT user_id FROM users WHERE LOWER(username) = ? AND (verified = 1 OR user_id IN (%s))"
                         % ",".join(str(a) for a in (ADMIN_IDS or [0])), (other,)).fetchone()
        if not o:
            raise EscrowError("e_not_started", user="@" + E(other))
        if o["user_id"] == me:
            raise EscrowError("e_self")
        buyer, seller = (me, o["user_id"]) if role == "acheteur" else (o["user_id"], me)
        cur = conn.execute("INSERT INTO deals (buyer_id, seller_id, creator_id, title, description, amount, fee_percent) "
                           "VALUES (?, ?, ?, ?, ?, ?, ?)", (buyer, seller, me, title[:120], desc[:1000], amount, ESCROW_FEE))
        conn.commit()
        did = cur.lastrowid
        who = uname(conn, me)
    finally:
        conn.close()
    notify([(o["user_id"], "n_new_deal",
             dict(did=did, who=E(who), title=E(title), amt=money(amount),
                  role=K("role_vendeur" if role == "acheteur" else "role_acheteur")), did)])
    return did


def deal_action(me, deal_id, action, reason=None):
    """Effectue une action sur une transaction. Renvoie la transaction à jour."""
    conn = get_db()
    msgs = []
    try:
        conn.execute("BEGIN IMMEDIATE")  # verrou : pas de double paiement
        d = conn.execute("SELECT * FROM deals WHERE id = ?", (deal_id,)).fetchone()
        if not d or me not in (d["buyer_id"], d["seller_id"]):
            raise EscrowError("e_not_found")
        is_buyer, st = me == d["buyer_id"], d["status"]
        other = d["seller_id"] if is_buyer else d["buyer_id"]
        did = d["id"]
        base = dict(who=E(uname(conn, me)), tag=tag_of(d), amt=money(d["amount"]))

        def upd(status):
            conn.execute("UPDATE deals SET status=?, updated_at=datetime('now') WHERE id=?", (status, did))

        if action == "accept":
            if st != "attente_acceptation" or d["creator_id"] == me:
                raise EscrowError("e_impossible")
            upd("attente_paiement")
            msgs.append((other, "n_accepted" if is_buyer else "n_accepted_pay", base, did))
        elif action == "cancel":
            if st not in ("attente_acceptation", "attente_paiement"):
                raise EscrowError("e_already_paid")
            upd("annule")
            msgs.append((other, "n_cancelled", base, did))
        elif action == "pay":
            if st != "attente_paiement" or not is_buyer:
                raise EscrowError("e_impossible")
            bal = conn.execute("SELECT balance FROM users WHERE user_id=?", (me,)).fetchone()["balance"]
            if bal < d["amount"]:
                raise EscrowError("e_insufficient", missing=money(d["amount"] - bal))
            conn.execute("UPDATE users SET balance = balance - ? WHERE user_id = ?", (d["amount"], me))
            log_tx(conn, me, "escrow_bloque", -d["amount"], f"#{did} {d['title']}")
            upd("paye")
            msgs.append((other, "n_paid", base, did))
        elif action == "delivered":
            if st != "paye" or is_buyer:
                raise EscrowError("e_impossible")
            upd("livre")
            msgs.append((other, "n_delivered", base, did))
        elif action == "confirm":
            if st not in ("paye", "livre") or not is_buyer:
                raise EscrowError("e_impossible")
            net = _release(conn, d)
            msgs.append((other, "n_confirmed", dict(base, net=money(net)), did))
            msgs += _ref_reward(conn, d)
        elif action == "refund":
            if st not in ("paye", "livre") or is_buyer:
                raise EscrowError("e_impossible")
            _refund(conn, d)
            msgs.append((other, "n_refunded", base, did))
        elif action == "dispute":
            if st not in ("paye", "livre"):
                raise EscrowError("e_impossible")
            reason = (reason or "").strip()[:500] or "-"
            conn.execute("UPDATE deals SET status='litige', dispute_reason=?, dispute_by=?, updated_at=datetime('now') "
                         "WHERE id=?", (reason, me, did))
            msgs.append((other, "n_dispute", dict(base, reason=E(reason)), did))
            for a in ADMIN_IDS:
                msgs.append((a, "n_dispute_admin", dict(base, reason=E(reason), buyer=E(uname(conn, d["buyer_id"])),
                                                        seller=E(uname(conn, d["seller_id"]))), did))
        else:
            raise EscrowError("e_unknown")
        conn.commit()
        d = conn.execute("SELECT * FROM deals WHERE id = ?", (deal_id,)).fetchone()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
    notify(msgs)
    return d


def _release(conn, d):
    fee = fee_of(d)
    net = round(d["amount"] - fee, 2)
    conn.execute("UPDATE users SET balance = balance + ? WHERE user_id = ?", (net, d["seller_id"]))
    log_tx(conn, d["seller_id"], "escrow_recu", net, f"#{d['id']} {d['title']}" + (f" (-{fee:.2f})" if fee else ""))
    conn.execute("UPDATE deals SET status='termine', updated_at=datetime('now') WHERE id=?", (d["id"],))
    return net


def _ref_reward(conn, d):
    """Verse le bonus au parrain de l'acheteur et/ou du vendeur, une seule fois par filleul,
    si la transaction terminée atteint le minimum et ne se fait pas avec son propre parrain."""
    msgs = []
    if REF_BONUS <= 0 or d["amount"] < REF_MIN_DEAL:
        return msgs
    for uid, other in ((d["buyer_id"], d["seller_id"]), (d["seller_id"], d["buyer_id"])):
        u = conn.execute("SELECT referrer_id, ref_paid FROM users WHERE user_id = ?", (uid,)).fetchone()
        if not u or not u["referrer_id"] or u["ref_paid"] or u["referrer_id"] == other:
            continue
        ref = u["referrer_id"]
        who = uname(conn, uid)
        conn.execute("UPDATE users SET ref_paid = 1 WHERE user_id = ?", (uid,))
        conn.execute("UPDATE users SET balance = balance + ? WHERE user_id = ?", (REF_BONUS, ref))
        log_tx(conn, ref, "parrainage", REF_BONUS, who)
        msgs.append((ref, "n_ref_reward", dict(amt=money(REF_BONUS), who=E(who)), None))
    return msgs


def _refund(conn, d):
    conn.execute("UPDATE users SET balance = balance + ? WHERE user_id = ?", (d["amount"], d["buyer_id"]))
    log_tx(conn, d["buyer_id"], "escrow_rembourse", d["amount"], f"#{d['id']} {d['title']}")
    conn.execute("UPDATE deals SET status='rembourse', updated_at=datetime('now') WHERE id=?", (d["id"],))


def admin_resolve(deal_id, to):
    conn = get_db()
    msgs = []
    try:
        conn.execute("BEGIN IMMEDIATE")
        d = conn.execute("SELECT * FROM deals WHERE id = ?", (deal_id,)).fetchone()
        if not d or d["status"] not in ("paye", "livre", "litige"):
            raise EscrowError("e_no_held")
        tag = tag_of(d)
        if to == "vendeur":
            net = _release(conn, d)
            msgs += [(d["seller_id"], "n_res_win_seller", dict(tag=tag, amt=money(net)), d["id"]),
                     (d["buyer_id"], "n_res_lose_buyer", dict(tag=tag), d["id"])]
            msgs += _ref_reward(conn, d)
        else:
            _refund(conn, d)
            msgs += [(d["buyer_id"], "n_res_win_buyer", dict(tag=tag, amt=money(d["amount"])), d["id"]),
                     (d["seller_id"], "n_res_lose_seller", dict(tag=tag), d["id"])]
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
    notify(msgs)


def request_withdraw(me, amount, method, address):
    if amount < MIN_WITHDRAW:
        raise EscrowError("e_wd_min", min=money(MIN_WITHDRAW))
    conn = get_db()
    try:
        conn.execute("BEGIN IMMEDIATE")
        bal = conn.execute("SELECT balance FROM users WHERE user_id=?", (me,)).fetchone()["balance"]
        if bal < amount:
            raise EscrowError("e_wd_bal", bal=money(bal))
        conn.execute("UPDATE users SET balance = balance - ? WHERE user_id = ?", (amount, me))
        cur = conn.execute("INSERT INTO withdrawals (user_id, amount, method, address) VALUES (?, ?, ?, ?)",
                           (me, amount, method, address[:200]))
        wid = cur.lastrowid
        log_tx(conn, me, "retrait", -amount, f"#{wid} ({method})")
        conn.commit()
        who = uname(conn, me)
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
    notify([(a, "n_wd_admin", dict(wid=wid, who=E(who), amt=money(amount), method=E(method), addr=E(address)), None)
            for a in ADMIN_IDS])
    return wid


def admin_withdrawal(wid, action):
    conn = get_db()
    try:
        conn.execute("BEGIN IMMEDIATE")
        w = conn.execute("SELECT * FROM withdrawals WHERE id = ? AND status = 'en_attente'", (wid,)).fetchone()
        if not w:
            raise EscrowError("e_wd_done")
        conn.execute("UPDATE withdrawals SET status=?, processed_at=datetime('now') WHERE id=?", (action, wid))
        if action == "refuse":
            conn.execute("UPDATE users SET balance = balance + ? WHERE user_id = ?", (w["amount"], w["user_id"]))
            log_tx(conn, w["user_id"], "retrait_refuse", w["amount"], f"#{wid}")
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
    kw = dict(wid=wid, amt=money(w["amount"]), method=E(w["method"]))
    notify([(w["user_id"], "n_wd_paid" if action == "paye" else "n_wd_refused", kw, None)])


def admin_credit(target, amount):
    """target : @pseudo ou ID. Renvoie (nom, nouveau solde)."""
    t = str(target).strip().lstrip("@")
    conn = get_db()
    try:
        if t.isdigit():
            u = conn.execute("SELECT * FROM users WHERE user_id = ?", (int(t),)).fetchone()
        else:
            u = conn.execute("SELECT * FROM users WHERE LOWER(username) = ?", (t.lower(),)).fetchone()
        if not u:
            raise EscrowError("e_credit_nf", target=E(str(target)))
        conn.execute("UPDATE users SET balance = balance + ? WHERE user_id = ?", (amount, u["user_id"]))
        log_tx(conn, u["user_id"], "credit", amount, "")
        conn.commit()
        new = conn.execute("SELECT balance FROM users WHERE user_id = ?", (u["user_id"],)).fetchone()["balance"]
        name = uname(conn, u["user_id"])
    finally:
        conn.close()
    notify([(u["user_id"], "n_credited", dict(amt=money(amount), new=money(new)), None)])
    return name, new


# ─── Affichage dans le bot ───────────────────────────────────────

MENU_KEYS = ("b_new", "b_list", "b_bal", "b_wd", "b_ref", "b_help", "b_lang", "b_admin")
MENU_LOOKUP = {tr(lg, k): k for lg in LANGS for k in MENU_KEYS}   # texte du bouton (fr ou en) → action
WD_METHODS = ["USDT TRC20", "USDT ERC20", "USDT BEP20", None]  # None = « Autre / Other »


def main_menu(uid, lang):
    b = lambda k: tr(lang, k)
    rows = [[b("b_new"), b("b_list")], [b("b_bal"), b("b_wd")], [b("b_ref"), b("b_help")], [b("b_lang")]]
    if uid in ADMIN_IDS:
        rows[3].append(b("b_admin"))
    return ReplyKeyboardMarkup(rows, resize_keyboard=True, is_persistent=True)


def links_markup(lang):
    row = [InlineKeyboardButton(tr(lang, k), url=u) for k, u in
           (("l_support", SUPPORT_URL), ("l_chat", CHAT_URL), ("l_news", NEWS_URL)) if u]
    return InlineKeyboardMarkup([row]) if row else None


def lang_markup():
    btns = [InlineKeyboardButton(label, callback_data=f"lang:{code}") for code, label in LANG_LABELS.items()]
    return InlineKeyboardMarkup([btns[i:i + 2] for i in range(0, len(btns), 2)])


def deal_card(d, me, lang):
    """Texte + boutons d'une transaction, selon le rôle de la personne, l'état et la langue."""
    t = lambda k, **kw: tr(lang, k, **kw)
    conn = get_db()
    buyer, seller = uname(conn, d["buyer_id"]), uname(conn, d["seller_id"])
    conn.close()
    role = "acheteur" if me == d["buyer_id"] else "vendeur" if me == d["seller_id"] else "admin"
    other = E(seller if role == "acheteur" else buyer)
    fee = fee_of(d)
    amt = money(d["amount"])
    lines = [t("c_title", did=d["id"]), f"📦 {E(d['title'])}"]
    if d["description"]:
        lines.append(f"📝 {E(d['description'])}")
    lines += [t("c_amount", amt=amt), t("c_buyer", u=E(buyer)), t("c_seller", u=E(seller))]
    if fee:
        lines.append(t("c_fee", p=f"{d['fee_percent']:g}", fee=money(fee), net=money(d["amount"] - fee)))
    lines.append("\n" + t("c_state", ico=STATUS_ICO.get(d["status"], ""), label=t("st_" + d["status"])))

    did, st = d["id"], d["status"]
    B = lambda k, a, **kw: InlineKeyboardButton(t(k, **kw), callback_data=f"d:{did}:{a}")
    rows, hint = [], ""
    if role in ("acheteur", "vendeur"):
        if st == "attente_acceptation":
            if d["creator_id"] == me:
                hint = t("h_wait_accept", other=other)
                rows = [[B("k_cancel", "cancel")]]
            else:
                hint = t("h_check")
                rows = [[B("k_accept", "accept"), B("k_refuse", "cancel")]]
        elif st == "attente_paiement":
            if role == "acheteur":
                hint = t("h_pay", amt=amt)
                rows = [[B("k_pay", "pay", amt=amt)], [B("k_cancel", "cancel")]]
            else:
                hint = t("h_wait_pay", other=other)
                rows = [[B("k_cancel", "cancel")]]
        elif st in ("paye", "livre"):
            if role == "vendeur":
                hint = t("h_seller_paid") if st == "paye" else t("h_seller_delivered", other=other)
                rows = ([[B("k_delivered", "delivered")]] if st == "paye" else []) + \
                       [[B("k_refund", "refund"), B("k_dispute_s", "dispute")]]
            else:
                hint = t("h_buyer_delivered") if st == "livre" else t("h_buyer_paid")
                rows = [[B("k_confirm", "confirm")], [B("k_dispute", "dispute")]]
        elif st == "litige":
            hint = t("h_dispute", reason=E(d["dispute_reason"] or ""))
    if role == "admin" and st in ("paye", "livre", "litige"):
        rows = [[InlineKeyboardButton(t("k_pay_seller"), callback_data=f"a:res:{did}:vendeur"),
                 InlineKeyboardButton(t("k_refund"), callback_data=f"a:res:{did}:acheteur")]]
        if d["dispute_reason"]:
            hint = t("h_admin_reason", reason=E(d["dispute_reason"]))
    rows.append([B("k_refresh", "view")])
    text = "\n".join(lines) + (f"\n\n{hint}" if hint else "")
    return text, InlineKeyboardMarkup(rows)


CONFIRM_ACTIONS = ("pay", "confirm", "refund", "cancel", "delivered", "accept")


async def reply(update, text, markup=None, edit=False):
    """Répond en éditant le message (bouton) ou en envoyant un nouveau message."""
    if edit and update.callback_query:
        try:
            await update.callback_query.edit_message_text(text, parse_mode="HTML", reply_markup=markup,
                                                          disable_web_page_preview=True)
            return
        except Exception:
            pass
    await update.effective_chat.send_message(text, parse_mode="HTML", reply_markup=markup,
                                             disable_web_page_preview=True)


def welcome_text(uid, lang):
    u = get_user(uid)
    bal = u["balance"] if u else 0
    fee = tr(lang, "fee_line", p=f"{ESCROW_FEE:g}") if ESCROW_FEE else ""
    return tr(lang, "welcome", name=E(BOT_NAME), uid=uid, bal=money(bal), fee=fee)


async def send_welcome(chat, uid, lang):
    await chat.send_message(welcome_text(uid, lang), parse_mode="HTML", reply_markup=main_menu(uid, lang))
    lm = links_markup(lang)
    if lm:
        await chat.send_message(tr(lang, "links"), reply_markup=lm)


# ─── Captcha anti-robot ──────────────────────────────────────────

_captchas: dict[int, str] = {}


def make_captcha_image(code):
    from PIL import Image, ImageDraw, ImageFont
    img = Image.new("RGB", (360, 140), (255, 255, 255))
    d = ImageDraw.Draw(img)
    try:
        font = ImageFont.load_default(size=44)
    except TypeError:
        font = ImageFont.load_default()
    for _ in range(6):
        d.line([(random.randint(0, 360), random.randint(0, 140)), (random.randint(0, 360), random.randint(0, 140))],
               fill=tuple(random.randint(150, 230) for _ in range(3)), width=2)
    x = 70
    for ch in code:
        d.text((x, 45 + random.randint(-18, 18)), ch, fill=tuple(random.randint(0, 140) for _ in range(3)), font=font)
        x += 55 + random.randint(-6, 8)
    buf = BytesIO()
    img.save(buf, "PNG")
    buf.seek(0)
    return buf


async def send_captcha(chat, uid):
    code = f"{random.randint(1000, 9999)}"
    _captchas[uid] = code
    opts = {code}
    while len(opts) < 8:
        opts.add(f"{random.randint(1000, 9999)}")
    opts = list(opts)
    random.shuffle(opts)
    kb = [[InlineKeyboardButton(o, callback_data=f"cap:{o}") for o in opts[i:i + 4]] for i in (0, 4)]
    await chat.send_photo(photo=make_captcha_image(code), caption=tr(user_lang(uid), "captcha"),
                          reply_markup=InlineKeyboardMarkup(kb))


# ─── Gestionnaires du bot ────────────────────────────────────────

async def guard(update: Update, context) -> bool:
    """Enregistre l'utilisateur ; envoie le captcha s'il n'est pas vérifié. True = peut continuer."""
    u = update.effective_user
    if not u or (update.effective_chat and update.effective_chat.type != "private"):
        return False
    upsert_user(u)
    if is_verified(u.id):
        return True
    await send_captcha(update.effective_chat, u.id)
    return False


async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    u = update.effective_user
    if u and context.args and update.effective_chat and update.effective_chat.type == "private":
        m = re.fullmatch(r"ref_(\d+)", context.args[0])
        if m:
            upsert_user(u)
            set_referrer(u.id, int(m.group(1)))
    if not await guard(update, context):
        return
    uid = update.effective_user.id
    await send_welcome(update.effective_chat, uid, user_lang(uid))


async def cmd_cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    uid = update.effective_user.id
    lang = user_lang(uid)
    await update.effective_chat.send_message(tr(lang, "cancelled_op"), reply_markup=main_menu(uid, lang))


async def cmd_lang(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update, context):
        return
    context.user_data.clear()
    await reply(update, tr(user_lang(update.effective_user.id), "lang_ask"), lang_markup())


async def on_captcha(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    uid = q.from_user.id
    lang = user_lang(uid)
    expected = _captchas.get(uid)
    if expected is None:
        await q.answer(tr(lang, "cap_restart"))
        return
    if q.data.split(":", 1)[1] != expected:
        await q.answer(tr(lang, "cap_wrong"), show_alert=True)
        try:
            await q.message.delete()
        except Exception:
            pass
        await send_captcha(q.message.chat, uid)
        return
    _captchas.pop(uid, None)
    conn = get_db()
    cur = conn.execute("UPDATE users SET verified = 1 WHERE user_id = ? AND verified = 0", (uid,))
    first = cur.rowcount > 0
    if first and REG_BONUS > 0:
        conn.execute("UPDATE users SET balance = balance + ? WHERE user_id = ?", (REG_BONUS, uid))
        log_tx(conn, uid, "bonus", REG_BONUS, "")
    ref = conn.execute("SELECT referrer_id FROM users WHERE user_id = ?", (uid,)).fetchone()["referrer_id"] if first else None
    who = uname(conn, uid)
    conn.commit()
    conn.close()
    if ref:
        notify([(ref, "n_ref_joined", dict(who=E(who), amt=money(REF_BONUS), min=money(REF_MIN_DEAL)), None)])
    await q.answer(tr(lang, "cap_ok"))
    try:
        await q.message.delete()
    except Exception:
        pass
    await send_welcome(q.message.chat, uid, lang)


async def show_balance(update, context, lang):
    uid = update.effective_user.id
    conn = get_db()
    u = conn.execute("SELECT balance FROM users WHERE user_id=?", (uid,)).fetchone()
    txs = conn.execute("SELECT * FROM transactions WHERE user_id=? ORDER BY id DESC LIMIT 8", (uid,)).fetchall()
    held = conn.execute("SELECT COALESCE(SUM(amount),0) FROM deals WHERE buyer_id=? AND status IN ('paye','livre','litige')",
                        (uid,)).fetchone()[0]
    conn.close()
    lines = [tr(lang, "bal_title", amt=money(u["balance"] if u else 0))]
    if held:
        lines.append(tr(lang, "bal_held", amt=money(held)))
    lines.append(tr(lang, "bal_recharge"))
    lines.append(E(RECHARGE_INFO) if RECHARGE_INFO else tr(lang, "bal_recharge_default"))
    lines.append(tr(lang, "bal_id", uid=uid))
    if txs:
        lines.append(tr(lang, "bal_last"))
        for x in txs:
            sign = "+" if x["amount"] > 0 else ""
            label = tr(lang, "tx_" + x["type"])
            ref = f" {E(x['description'])}" if x["description"] else ""
            lines.append(f"• {x['created_at'][:10]} · {label}{ref} · <b>{sign}{x['amount']:.2f}</b>")
    await reply(update, "\n".join(lines), links_markup(lang))


async def show_deals(update, context, lang, edit=False):
    uid = update.effective_user.id
    conn = get_db()
    rows = conn.execute("SELECT * FROM deals WHERE buyer_id=? OR seller_id=? ORDER BY updated_at DESC LIMIT 15",
                        (uid, uid)).fetchall()
    conn.close()
    if not rows:
        await reply(update, tr(lang, "deals_none"))
        return
    kb = []
    for d in rows:
        role = tr(lang, "buy" if d["buyer_id"] == uid else "sell")
        kb.append([InlineKeyboardButton(f"{STATUS_ICO.get(d['status'], '•')} #{d['id']} · {d['title'][:22]} · "
                                        f"{d['amount']:.2f} ({role})", callback_data=f"d:{d['id']}:view")])
    await reply(update, tr(lang, "deals_title"), InlineKeyboardMarkup(kb), edit=edit)


async def start_new_deal(update, context, lang):
    context.user_data.clear()
    context.user_data.update(flow="deal", step="role")
    kb = InlineKeyboardMarkup([[InlineKeyboardButton(tr(lang, "k_buy"), callback_data="nd:role:acheteur"),
                                InlineKeyboardButton(tr(lang, "k_sell"), callback_data="nd:role:vendeur")],
                               [InlineKeyboardButton(tr(lang, "k_cancel_plain"), callback_data="nd:cancel")]])
    await reply(update, tr(lang, "nd_start"), kb)


async def start_withdraw(update, context, lang):
    context.user_data.clear()
    u = get_user(update.effective_user.id)
    bal = u["balance"] if u else 0
    if bal < MIN_WITHDRAW:
        await reply(update, tr(lang, "wd_low", bal=money(bal), min=money(MIN_WITHDRAW)))
        return
    context.user_data.update(flow="wd", step="amount")
    await reply(update, tr(lang, "wd_start", bal=money(bal), min=money(MIN_WITHDRAW)))


async def show_ref(update, context, lang):
    uid = update.effective_user.id
    link = f"https://t.me/{context.bot.username}?start=ref_{uid}"
    conn = get_db()
    n = conn.execute("SELECT COUNT(*) FROM users WHERE referrer_id = ? AND verified = 1", (uid,)).fetchone()[0]
    paid = conn.execute("SELECT COUNT(*) FROM users WHERE referrer_id = ? AND ref_paid = 1", (uid,)).fetchone()[0]
    earned = conn.execute("SELECT COALESCE(SUM(amount), 0) FROM transactions WHERE user_id = ? AND type = 'parrainage'",
                          (uid,)).fetchone()[0]
    conn.close()
    text = tr(lang, "ref", link=link, bonus=money(REF_BONUS), min=money(REF_MIN_DEAL), n=n, paid=paid,
              earned=money(earned))
    share = "https://t.me/share/url?" + urllib.parse.urlencode({"url": link, "text": tr(lang, "ref_share", name=BOT_NAME)})
    await reply(update, text, InlineKeyboardMarkup([[InlineKeyboardButton(tr(lang, "k_share"), url=share)]]))


async def prepare_broadcast(update, context, lang):
    """L'admin vient d'envoyer le message à diffuser : on demande confirmation."""
    conn = get_db()
    n = conn.execute("SELECT COUNT(*) FROM users WHERE (verified = 1 OR user_id IN (%s)) AND user_id != ?"
                     % ",".join(str(a) for a in (ADMIN_IDS or [0])), (update.effective_user.id,)).fetchone()[0]
    conn.close()
    context.user_data.update(flow="bc", step="confirm", bc_chat=update.effective_chat.id,
                             bc_msg=update.message.message_id, bc_n=n)
    kb = InlineKeyboardMarkup([[InlineKeyboardButton(tr(lang, "k_bc_send", n=n), callback_data="a:bcgo")],
                               [InlineKeyboardButton(tr(lang, "k_cancel"), callback_data="a:bccancel")]])
    await update.message.reply_text(tr(lang, "bc_confirm", n=n), parse_mode="HTML", reply_markup=kb)


async def on_media(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Photo / vidéo / fichier : seulement utile pour la diffusion de l'admin."""
    if not await guard(update, context):
        return
    uid = update.effective_user.id
    lang = user_lang(uid)
    if uid in ADMIN_IDS and context.user_data.get("flow") == "bc":
        return await prepare_broadcast(update, context, lang)
    await update.effective_chat.send_message(tr(lang, "use_menu"), reply_markup=main_menu(uid, lang))


async def show_help(update, context, lang=None):
    lang = lang or user_lang(update.effective_user.id)
    await reply(update, tr(lang, "help"), links_markup(lang))


async def show_admin(update, context, lang, edit=False):
    if update.effective_user.id not in ADMIN_IDS:
        return
    conn = get_db()
    users = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    held = conn.execute("SELECT COUNT(*) c, COALESCE(SUM(amount),0) s FROM deals WHERE status IN ('paye','livre','litige')").fetchone()
    done = conn.execute("SELECT COUNT(*) c, COALESCE(SUM(ROUND(amount*fee_percent/100,2)),0) f FROM deals WHERE status='termine'").fetchone()
    disp = conn.execute("SELECT COUNT(*) FROM deals WHERE status='litige'").fetchone()[0]
    wds = conn.execute("SELECT COUNT(*) c, COALESCE(SUM(amount),0) s FROM withdrawals WHERE status='en_attente'").fetchone()
    total = conn.execute("SELECT COALESCE(SUM(balance),0) FROM users").fetchone()[0]
    refs = conn.execute("SELECT COUNT(*) FROM users WHERE ref_paid = 1").fetchone()[0]
    conn.close()
    t = lambda k, **kw: tr(lang, k, **kw)
    text = t("adm", users=users, held=money(held["s"]), heldn=held["c"], done=done["c"], fees=money(done["f"]),
             total=money(total), disp=disp, wdn=wds["c"], wds=money(wds["s"]), refs=refs)
    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton(t("k_disputes", n=disp), callback_data="a:disputes"),
         InlineKeyboardButton(t("k_wds", n=wds["c"]), callback_data="a:wds")],
        [InlineKeyboardButton(t("k_active"), callback_data="a:active"),
         InlineKeyboardButton(t("k_credit"), callback_data="a:credit")],
        [InlineKeyboardButton(t("k_bc"), callback_data="a:bc")],
        [InlineKeyboardButton(t("k_refresh"), callback_data="a:home")]])
    await reply(update, text, kb, edit=edit)


async def on_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update, context):
        return
    uid = update.effective_user.id
    lang = user_lang(uid)
    t = lambda k, **kw: tr(lang, k, **kw)
    txt = (update.message.text or "").strip()

    # Boutons du menu principal (français ou anglais) : ils interrompent toute saisie en cours
    action = MENU_LOOKUP.get(txt)
    if action:
        context.user_data.clear()
        if action == "b_new":
            return await start_new_deal(update, context, lang)
        if action == "b_list":
            return await show_deals(update, context, lang)
        if action == "b_bal":
            return await show_balance(update, context, lang)
        if action == "b_wd":
            return await start_withdraw(update, context, lang)
        if action == "b_ref":
            return await show_ref(update, context, lang)
        if action == "b_help":
            return await show_help(update, context, lang)
        if action == "b_lang":
            return await reply(update, t("lang_ask"), lang_markup())
        if action == "b_admin":
            return await show_admin(update, context, lang)

    ud = context.user_data
    flow, step = ud.get("flow"), ud.get("step")

    if flow == "bc" and uid in ADMIN_IDS:
        return await prepare_broadcast(update, context, lang)

    if flow == "deal":
        if step == "cp":
            m = re.fullmatch(r"(?:https?://)?(?:t\.me/|@)?([A-Za-z0-9_]{3,32})/?", txt.strip())
            if not m:
                return await reply(update, t("nd_bad_user"))
            ud.update(cp=m.group(1), step="title")
            return await reply(update, t("nd_title"))
        if step == "title":
            if len(txt) < 2:
                return await reply(update, t("nd_title_short"))
            ud.update(title=txt[:120], step="amount")
            return await reply(update, t("nd_amount", cur=CURRENCY))
        if step == "amount":
            amt = parse_amount(txt)
            if not amt:
                return await reply(update, t("nd_bad_amount"))
            ud.update(amount=amt, step="confirm")
            role = ud["role"]
            fee = round(amt * ESCROW_FEE / 100, 2)
            recap = t("nd_recap", role=t("role_" + role),
                      otherrole=t("Role_vendeur" if role == "acheteur" else "Role_acheteur"),
                      cp=E(ud["cp"]), title=E(ud["title"]), amt=money(amt))
            if fee:
                recap += t("nd_recap_fee", p=f"{ESCROW_FEE:g}", fee=money(fee))
            kb = InlineKeyboardMarkup([[InlineKeyboardButton(t("k_create"), callback_data="nd:ok"),
                                        InlineKeyboardButton(t("k_cancel"), callback_data="nd:cancel")]])
            return await reply(update, recap, kb)
        if step == "role":
            return await reply(update, t("nd_pick_role"))

    if flow == "wd":
        if step == "amount":
            amt = parse_amount(txt)
            if not amt:
                return await reply(update, t("wd_bad_amount"))
            ud.update(amount=amt, step="method")
            kb = InlineKeyboardMarkup([[InlineKeyboardButton(m or t("k_other_method"), callback_data=f"wd:m:{i}")]
                                       for i, m in enumerate(WD_METHODS)] +
                                      [[InlineKeyboardButton(t("k_cancel_plain"), callback_data="wd:cancel")]])
            return await reply(update, t("wd_method", amt=money(amt)), kb)
        if step == "addr":
            if len(txt) < 6:
                return await reply(update, t("wd_addr_short"))
            ud.update(address=txt[:200], step="confirm")
            kb = InlineKeyboardMarkup([[InlineKeyboardButton(t("k_wd_confirm"), callback_data="wd:ok"),
                                        InlineKeyboardButton(t("k_cancel"), callback_data="wd:cancel")]])
            return await reply(update, t("wd_confirm", amt=money(ud["amount"]), method=E(ud["method"]),
                                         addr=E(ud["address"])), kb)

    if flow == "dispute":
        did = ud.get("deal")
        context.user_data.clear()
        try:
            d = deal_action(uid, did, "dispute", txt)
        except EscrowError as e:
            return await reply(update, f"❌ {e.text(lang)}")
        text, kb = deal_card(d, uid, lang)
        return await reply(update, t("dp_opened") + text, kb)

    if flow == "credit" and uid in ADMIN_IDS:
        parts = txt.split()
        amt = parse_amount(parts[-1]) if len(parts) >= 2 else None
        if not amt:
            return await reply(update, t("adm_credit_fmt"))
        context.user_data.clear()
        try:
            name, new = admin_credit(parts[0], amt)
        except EscrowError as e:
            return await reply(update, f"❌ {e.text(lang)}")
        return await reply(update, t("adm_credited", name=E(name), amt=money(amt), new=money(new)))

    await update.effective_chat.send_message(t("use_menu"), reply_markup=main_menu(uid, lang))


async def on_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    if not await guard(update, context):
        await q.answer()
        return
    uid = q.from_user.id
    data = q.data
    ud = context.user_data
    lang = user_lang(uid)
    t = lambda k, **kw: tr(lang, k, **kw)

    # ── Choix de la langue
    if data.startswith("lang:"):
        new = data.split(":")[1]
        if new in LANGS:
            set_lang(uid, new)
            context.user_data.clear()
            await q.answer(tr(new, "lang_set"))
            await reply(update, tr(new, "lang_set"), edit=True)
            return await send_welcome(update.effective_chat, uid, new)
        return await q.answer()

    # ── Création de transaction
    if data.startswith("nd:"):
        if data == "nd:cancel":
            context.user_data.clear()
            await q.answer(t("toast_cancelled"))
            return await reply(update, t("nd_cancelled"), edit=True)
        if data.startswith("nd:role:"):
            role = data.split(":")[2]
            if role not in ("acheteur", "vendeur"):
                return await q.answer()
            ud.update(flow="deal", role=role, step="cp")
            await q.answer()
            return await reply(update, t("nd_role", role=t("role_" + role),
                                         who=t("of_seller" if role == "acheteur" else "of_buyer")), edit=True)
        if data == "nd:ok":
            if ud.get("flow") != "deal" or ud.get("step") != "confirm":
                await q.answer(t("nd_expired"), show_alert=True)
                return
            await q.answer()
            try:
                did = create_deal(uid, ud["role"], ud["cp"], ud["title"], ud["amount"])
            except EscrowError as e:
                context.user_data.clear()
                return await reply(update, f"❌ {e.text(lang)}", edit=True)
            context.user_data.clear()
            conn = get_db()
            d = conn.execute("SELECT * FROM deals WHERE id=?", (did,)).fetchone()
            conn.close()
            text, kb = deal_card(d, uid, lang)
            return await reply(update, t("nd_created") + text, kb, edit=True)

    # ── Retrait
    if data.startswith("wd:"):
        if data == "wd:cancel":
            context.user_data.clear()
            await q.answer(t("toast_cancelled"))
            return await reply(update, t("wd_cancelled"), edit=True)
        if data.startswith("wd:m:") and ud.get("flow") == "wd":
            i = int(data.split(":")[2])
            ud.update(method=WD_METHODS[i] or t("k_other_method"), step="addr")
            await q.answer()
            return await reply(update, t("wd_addr", method=E(ud["method"])), edit=True)
        if data == "wd:ok" and ud.get("flow") == "wd" and ud.get("step") == "confirm":
            await q.answer()
            try:
                wid = request_withdraw(uid, ud["amount"], ud["method"], ud["address"])
            except EscrowError as e:
                context.user_data.clear()
                return await reply(update, f"❌ {e.text(lang)}", edit=True)
            context.user_data.clear()
            return await reply(update, t("wd_sent", wid=wid), edit=True)
        await q.answer(t("wd_expired"), show_alert=True)
        return

    # ── Actions sur une transaction : d:<id>:<action>[:y]
    if data.startswith("d:"):
        parts = data.split(":")
        did, action = int(parts[1]), parts[2]
        confirmed = len(parts) > 3 and parts[3] == "y"
        conn = get_db()
        d = conn.execute("SELECT * FROM deals WHERE id=?", (did,)).fetchone()
        conn.close()
        if not d or (uid not in (d["buyer_id"], d["seller_id"]) and uid not in ADMIN_IDS):
            await q.answer(t("deal_nf"), show_alert=True)
            return
        if action == "view":
            await q.answer()
            text, kb = deal_card(d, uid, lang)
            return await reply(update, text, kb, edit=True)
        if action == "dispute":
            ud.clear()
            ud.update(flow="dispute", deal=did)
            await q.answer()
            return await reply(update, t("dp_ask", did=did))
        if action in CONFIRM_ACTIONS and not confirmed:
            await q.answer()
            kb = InlineKeyboardMarkup([[InlineKeyboardButton(t("k_yes_confirm"), callback_data=f"d:{did}:{action}:y"),
                                        InlineKeyboardButton(t("k_back"), callback_data=f"d:{did}:view")]])
            return await reply(update, f"{tag_of(d)}\n\n" + t("cf_" + action, amt=money(d["amount"])), kb, edit=True)
        try:
            d = deal_action(uid, did, action)
        except EscrowError as e:
            await q.answer(e.text(lang)[:190], show_alert=True)
            return
        await q.answer("✅ " + t("st_" + d["status"]))
        text, kb = deal_card(d, uid, lang)
        return await reply(update, text, kb, edit=True)

    # ── Administration
    if data.startswith("a:") and uid in ADMIN_IDS:
        parts = data.split(":")
        if parts[1] == "home":
            await q.answer()
            return await show_admin(update, context, lang, edit=True)
        if parts[1] == "bc":
            ud.clear()
            ud.update(flow="bc", step="msg")
            await q.answer()
            return await reply(update, t("bc_ask"))
        if parts[1] == "bccancel":
            ud.clear()
            await q.answer(t("toast_cancelled"))
            return await reply(update, t("bc_cancelled"), edit=True)
        if parts[1] == "bcgo":
            if ud.get("flow") != "bc" or ud.get("step") != "confirm":
                return await q.answer(t("bc_expired"), show_alert=True)
            chat, msg, n = ud["bc_chat"], ud["bc_msg"], ud.get("bc_n", 0)
            ud.clear()
            await q.answer()
            broadcast(uid, chat, msg)
            return await reply(update, t("bc_started", n=n), edit=True)
        if parts[1] == "credit":
            ud.clear()
            ud.update(flow="credit")
            await q.answer()
            return await reply(update, t("adm_credit_ask"))
        if parts[1] in ("disputes", "active"):
            await q.answer()
            conn = get_db()
            sql = ("SELECT * FROM deals WHERE status='litige' ORDER BY updated_at" if parts[1] == "disputes"
                   else "SELECT * FROM deals WHERE status IN ('attente_acceptation','attente_paiement','paye','livre') "
                        "ORDER BY updated_at DESC LIMIT 20")
            rows = conn.execute(sql).fetchall()
            conn.close()
            if not rows:
                return await reply(update, t("adm_no_disputes" if parts[1] == "disputes" else "adm_no_active"))
            kb = [[InlineKeyboardButton(f"{STATUS_ICO.get(d['status'], '•')} #{d['id']} · {d['title'][:22]} · "
                                        f"{d['amount']:.2f}", callback_data=f"d:{d['id']}:view")] for d in rows]
            return await reply(update, t("adm_disputes_t" if parts[1] == "disputes" else "adm_active_t"),
                               InlineKeyboardMarkup(kb))
        if parts[1] == "res":
            did, to = int(parts[2]), parts[3]
            if len(parts) < 5:
                await q.answer()
                kb = InlineKeyboardMarkup([[InlineKeyboardButton(t("k_yes"), callback_data=f"a:res:{did}:{to}:y"),
                                            InlineKeyboardButton(t("k_back"), callback_data=f"d:{did}:view")]])
                return await reply(update, t("adm_res_seller_q" if to == "vendeur" else "adm_res_buyer_q", did=did),
                                   kb, edit=True)
            try:
                admin_resolve(did, to)
            except EscrowError as e:
                await q.answer(e.text(lang)[:190], show_alert=True)
                return
            await q.answer(t("adm_res_ok"))
            conn = get_db()
            d = conn.execute("SELECT * FROM deals WHERE id=?", (did,)).fetchone()
            conn.close()
            text, kb = deal_card(d, uid, lang)
            return await reply(update, text, kb, edit=True)
        if parts[1] == "wds":
            await q.answer()
            conn = get_db()
            rows = conn.execute("SELECT * FROM withdrawals WHERE status='en_attente' ORDER BY id").fetchall()
            items = [(w, uname(conn, w["user_id"])) for w in rows]
            conn.close()
            if not items:
                return await reply(update, t("adm_no_wd"))
            for w, who in items:
                kb = InlineKeyboardMarkup([[InlineKeyboardButton(t("k_paid"), callback_data=f"a:wd:{w['id']}:paye"),
                                            InlineKeyboardButton(t("k_refuse"), callback_data=f"a:wd:{w['id']}:refuse")]])
                await reply(update, t("adm_wd_item", wid=w["id"], who=E(who), amt=money(w["amount"]),
                                      method=E(w["method"]), addr=E(w["address"])), kb)
            return
        if parts[1] == "wd":
            wid, act = int(parts[2]), parts[3]
            if len(parts) < 5:
                await q.answer()
                kb = InlineKeyboardMarkup([[InlineKeyboardButton(t("k_yes"), callback_data=f"a:wd:{wid}:{act}:y"),
                                            InlineKeyboardButton(t("k_no"), callback_data="a:wds")]])
                return await reply(update, t("adm_wd_paid_q" if act == "paye" else "adm_wd_refuse_q", wid=wid),
                                   kb, edit=True)
            try:
                admin_withdrawal(wid, act)
            except EscrowError as e:
                await q.answer(e.text(lang)[:190], show_alert=True)
                return
            await q.answer(t("adm_wd_toast"))
            return await reply(update, t("adm_wd_paid" if act == "paye" else "adm_wd_refused", wid=wid), edit=True)

    await q.answer()


async def cmd_credit(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Admin : /credit @pseudo montant"""
    uid = update.effective_user.id
    if uid not in ADMIN_IDS:
        return
    lang = user_lang(uid)
    if len(context.args) < 2 or not parse_amount(context.args[1]):
        return await reply(update, tr(lang, "credit_usage"))
    amt = parse_amount(context.args[1])
    try:
        name, new = admin_credit(context.args[0], amt)
    except EscrowError as e:
        return await reply(update, f"❌ {e.text(lang)}")
    await reply(update, tr(lang, "adm_credited", name=E(name), amt=money(amt), new=money(new)))


async def on_error(update, context):
    logger.error(f"Erreur bot : {context.error!r}")


def build_bot_application(with_updater: bool):
    b = (Application.builder().token(BOT_TOKEN)
         .connect_timeout(20).read_timeout(30).write_timeout(30).pool_timeout(30))
    b = b.get_updates_read_timeout(40) if with_updater else b.updater(None)
    application = b.build()
    application.add_handler(CommandHandler(["start", "menu"], cmd_start))
    application.add_handler(CommandHandler(["annuler", "cancel"], cmd_cancel))
    application.add_handler(CommandHandler(["langue", "language", "lang"], cmd_lang))
    application.add_handler(CommandHandler("credit", cmd_credit))
    application.add_handler(CommandHandler(["aide", "help"], show_help))
    application.add_handler(CallbackQueryHandler(on_captcha, pattern=r"^cap:"))
    application.add_handler(CallbackQueryHandler(on_button))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_text))
    application.add_handler(MessageHandler((filters.PHOTO | filters.VIDEO | filters.ANIMATION | filters.Document.ALL
                                            | filters.VOICE | filters.AUDIO) & ~filters.COMMAND, on_media))
    application.add_error_handler(on_error)
    return application


async def setup_bot_profile(bot):
    """Nom « Escrow System », commandes et descriptions en anglais (par défaut) et en français."""
    async def safe(coro, what):
        try:
            await coro
        except Exception as e:
            logger.warning(f"Profil du bot ({what}) non mis à jour : {e!r}")

    # Le nom ne se change que s'il est différent (Telegram limite ces changements)
    try:
        if (await bot.get_my_name()).name != BOT_NAME:
            await safe(bot.set_my_name(BOT_NAME), "nom")
    except Exception as e:
        logger.warning(f"Nom du bot non vérifié : {e!r}")
    for lang, code in [("en", None)] + [(lg, lg) for lg in LANGS]:
        fr = lang == "fr"
        cmds = [BotCommand("start", tr(lang, "cmd_start")),
                BotCommand("annuler" if fr else "cancel", tr(lang, "cmd_cancel")),
                BotCommand("aide" if fr else "help", tr(lang, "cmd_help")),
                BotCommand("langue" if fr else "language", tr(lang, "cmd_lang"))]
        await safe(bot.set_my_commands(cmds, language_code=code), f"commandes {lang}")
        desc, short = tr(lang, "desc", name=BOT_NAME), tr(lang, "short_desc")
        try:
            if (await bot.get_my_description(language_code=code)).description != desc:
                await safe(bot.set_my_description(desc, language_code=code), f"description {lang}")
            if (await bot.get_my_short_description(language_code=code)).short_description != short:
                await safe(bot.set_my_short_description(short, language_code=code), f"description courte {lang}")
        except Exception as e:
            logger.warning(f"Descriptions non vérifiées : {e!r}")
    await safe(bot.set_chat_menu_button(menu_button=MenuButtonCommands()), "bouton menu")


# ─── Démarrage : polling (local) ou webhook (serveur) ────────────

def run_bot_polling():
    delay = 5
    while True:
        try:
            asyncio.set_event_loop(asyncio.new_event_loop())
            application = build_bot_application(True)
            logger.info("🤖 Bot en écoute (polling)")
            application.run_polling(allowed_updates=Update.ALL_TYPES, stop_signals=None, close_loop=True)
            delay = 5
        except Exception as e:
            logger.error(f"Bot arrêté ({e!r}), nouvel essai dans {delay}s")
        _time.sleep(delay)
        delay = min(delay * 2, 120)


USE_WEBHOOK = PUBLIC_URL.startswith("https://")
WEBHOOK_PATH = "/tg/" + hashlib.sha256(("path" + BOT_TOKEN).encode()).hexdigest()[:32]
WEBHOOK_SECRET = hashlib.sha256(("secret" + BOT_TOKEN).encode()).hexdigest()[:48]
_bot = {"pid": None, "app": None, "loop": None, "ready": threading.Event()}
_bot_lock = threading.Lock()


def _webhook_url():
    return PUBLIC_URL.rstrip("/") + WEBHOOK_PATH


def _bot_loop_thread(ready):
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    delay = 5
    while True:
        try:
            application = build_bot_application(False)
            loop.run_until_complete(application.initialize())
            loop.run_until_complete(application.start())
            loop.run_until_complete(application.bot.set_webhook(url=_webhook_url(), secret_token=WEBHOOK_SECRET,
                                                                allowed_updates=Update.ALL_TYPES))
            try:
                loop.run_until_complete(setup_bot_profile(application.bot))
            except Exception as e:
                logger.warning(f"Profil du bot non mis à jour : {e!r}")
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
    """Lance la boucle du bot dans CE processus (gunicorn peut copier le processus principal)."""
    if not BOT_TOKEN or _bot["pid"] == os.getpid():
        return
    with _bot_lock:
        if _bot["pid"] == os.getpid():
            return
        ev = threading.Event()
        _bot.update(pid=os.getpid(), app=None, loop=None, ready=ev)
        threading.Thread(target=_bot_loop_thread, args=(ev,), daemon=True).start()


@app.before_request
def _start_bot_in_this_process():
    if USE_WEBHOOK:
        ensure_bot()


@app.route("/")
def index():
    return "Escrow System bot online. Open it in Telegram.", 200, {"Content-Type": "text/plain; charset=utf-8"}


@app.route(WEBHOOK_PATH, methods=["POST"])
def telegram_webhook():
    if request.headers.get("X-Telegram-Bot-Api-Secret-Token") != WEBHOOK_SECRET:
        logger.warning("Webhook refusé : clé incorrecte")
        return "forbidden", 403
    if not _bot["ready"].wait(45):
        return "not ready", 503  # Telegram renverra le message plus tard
    upd = Update.de_json(request.get_json(force=True), _bot["app"].bot)
    fut = asyncio.run_coroutine_threadsafe(_bot["app"].process_update(upd), _bot["loop"])
    try:
        fut.result(timeout=55)
    except Exception as e:
        logger.error(f"Traitement du message échoué : {e!r}")
    return "ok"


@app.route("/health")
def health():
    out = {"ok": True, "bot_ready": _bot["ready"].is_set(), "mode": "webhook" if USE_WEBHOOK else "polling"}
    if USE_WEBHOOK and _bot["ready"].wait(20):
        try:
            info = asyncio.run_coroutine_threadsafe(_bot["app"].bot.get_webhook_info(), _bot["loop"]).result(15)
            out.update(webhook_ok=info.url == _webhook_url(), pending=info.pending_update_count,
                       last_error=info.last_error_message,
                       last_error_date=str(info.last_error_date) if info.last_error_date else None)
            if info.url != _webhook_url():  # webhook supprimé ou ancien : on le remet
                asyncio.run_coroutine_threadsafe(_bot["app"].bot.set_webhook(
                    url=_webhook_url(), secret_token=WEBHOOK_SECRET, allowed_updates=Update.ALL_TYPES),
                    _bot["loop"]).result(15)
                out["webhook_reset"] = True
        except Exception as e:
            out["webhook_error"] = repr(e)
    return jsonify(out)


init_db()
if not BOT_TOKEN:
    logger.warning("BOT_TOKEN absent : bot non démarré")

if __name__ == "__main__":
    if BOT_TOKEN:
        if USE_WEBHOOK:
            ensure_bot()
        else:
            threading.Thread(target=run_bot_polling, daemon=True).start()
    app.run(host="0.0.0.0", port=PORT, debug=False)
