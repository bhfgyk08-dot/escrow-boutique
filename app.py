"""
Bot Telegram ESCROW (acheteur ↔ vendeur) — 100 % dans Telegram, sans site ni appli.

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
from io import BytesIO

from flask import Flask, request, jsonify
from telegram import (Update, InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup,
                      BotCommand, MenuButtonCommands)
from telegram.ext import (Application, CommandHandler, CallbackQueryHandler, MessageHandler,
                          ContextTypes, filters)

# ─── Configuration ───────────────────────────────────────────────
BOT_TOKEN = os.getenv("BOT_TOKEN", "")
ADMIN_IDS = [int(x) for x in os.getenv("ADMIN_IDS", "").split(",") if x.strip()]
DB_PATH = os.getenv("DB_PATH", "escrow.db")
PUBLIC_URL = os.getenv("WEBAPP_URL", "")        # adresse publique du serveur (pour le webhook)
CURRENCY = os.getenv("CURRENCY", "$")
BOT_NAME = os.getenv("SHOP_NAME", "Escrow")
ESCROW_FEE = float(os.getenv("ESCROW_FEE", "0"))      # commission en %, payée par le vendeur
MIN_WITHDRAW = float(os.getenv("MIN_WITHDRAW", "1"))
REG_BONUS = float(os.getenv("REG_BONUS", "0"))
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

def tg_send(chat_id, text, markup=None):
    if not BOT_TOKEN:
        return
    payload = {"chat_id": chat_id, "text": text, "parse_mode": "HTML", "disable_web_page_preview": True}
    if markup:
        payload["reply_markup"] = markup
    try:
        req = urllib.request.Request(f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
                                     data=json.dumps(payload).encode(),
                                     headers={"Content-Type": "application/json"})
        urllib.request.urlopen(req, timeout=10).read()
    except Exception as e:
        logger.error(f"Notification échouée ({chat_id}) : {e}")


def notify(msgs):
    """msgs : liste de (chat_id, texte, deal_id ou None). Envoi en arrière-plan."""
    def run():
        for cid, txt, deal_id in msgs:
            mk = None
            if deal_id:
                mk = {"inline_keyboard": [[{"text": f"🔎 Voir la transaction #{deal_id}",
                                            "callback_data": f"d:{deal_id}:view"}]]}
            tg_send(cid, txt, mk)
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
    for col in ("verified INTEGER NOT NULL DEFAULT 0",):  # base créée par l'ancienne version
        try:
            conn.execute(f"ALTER TABLE users ADD COLUMN {col}")
        except sqlite3.OperationalError:
            pass
    conn.commit()
    conn.close()


def upsert_user(u):
    conn = get_db()
    conn.execute(
        "INSERT INTO users (user_id, username, first_name, last_name) VALUES (?, ?, ?, ?) "
        "ON CONFLICT(user_id) DO UPDATE SET username=excluded.username, "
        "first_name=excluded.first_name, last_name=excluded.last_name",
        (u.id, u.username or "", u.first_name or "", u.last_name or ""))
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

STATUS = {
    "attente_acceptation": ("⏳", "En attente d'acceptation"),
    "attente_paiement": ("💳", "En attente du paiement"),
    "paye": ("🔒", "Payé — argent bloqué"),
    "livre": ("📦", "Livré — attente de confirmation"),
    "litige": ("⚖️", "Litige en cours"),
    "termine": ("✅", "Terminé"),
    "rembourse": ("↩️", "Remboursé"),
    "annule": ("❌", "Annulé"),
}


class EscrowError(Exception):
    pass


def fee_of(d):
    return round(d["amount"] * d["fee_percent"] / 100, 2)


def create_deal(me, role, other, title, amount, desc=""):
    other = (other or "").strip().lstrip("@").lower()
    if role not in ("acheteur", "vendeur"):
        raise EscrowError("Rôle invalide")
    conn = get_db()
    try:
        o = conn.execute("SELECT user_id FROM users WHERE LOWER(username) = ? AND (verified = 1 OR user_id IN (%s))"
                         % ",".join(str(a) for a in (ADMIN_IDS or [0])), (other,)).fetchone()
        if not o:
            raise EscrowError(f"@{E(other)} n'a pas encore démarré ce bot. Demande-lui d'ouvrir le bot "
                              f"et de taper /start, puis recommence.")
        if o["user_id"] == me:
            raise EscrowError("Tu ne peux pas faire une transaction avec toi-même.")
        buyer, seller = (me, o["user_id"]) if role == "acheteur" else (o["user_id"], me)
        cur = conn.execute("INSERT INTO deals (buyer_id, seller_id, creator_id, title, description, amount, fee_percent) "
                           "VALUES (?, ?, ?, ?, ?, ?, ?)", (buyer, seller, me, title[:120], desc[:1000], amount, ESCROW_FEE))
        conn.commit()
        did = cur.lastrowid
        who = uname(conn, me)
    finally:
        conn.close()
    notify([(o["user_id"],
             f"🤝 <b>Nouvelle transaction escrow #{did}</b>\n\n{E(who)} te propose : <b>{E(title)}</b>\n"
             f"💰 Montant : <b>{money(amount)}</b>\nTu es le <b>{'vendeur' if role == 'acheteur' else 'acheteur'}</b>.\n\n"
             f"Ouvre la transaction pour accepter ou refuser.", did)])
    return did


def deal_action(me, deal_id, action, reason=None):
    """Effectue une action sur une transaction. Renvoie la transaction à jour."""
    conn = get_db()
    msgs = []
    try:
        conn.execute("BEGIN IMMEDIATE")  # verrou : pas de double paiement
        d = conn.execute("SELECT * FROM deals WHERE id = ?", (deal_id,)).fetchone()
        if not d or me not in (d["buyer_id"], d["seller_id"]):
            raise EscrowError("Transaction introuvable.")
        is_buyer, st = me == d["buyer_id"], d["status"]
        other = d["seller_id"] if is_buyer else d["buyer_id"]
        who, tag = E(uname(conn, me)), f"#{d['id']} « {E(d['title'])} »"
        did = d["id"]

        def upd(status):
            conn.execute("UPDATE deals SET status=?, updated_at=datetime('now') WHERE id=?", (status, did))

        if action == "accept":
            if st != "attente_acceptation" or d["creator_id"] == me:
                raise EscrowError("Action impossible à ce stade.")
            upd("attente_paiement")
            msgs.append((other, f"✅ {who} a accepté la transaction {tag}." +
                         ("" if is_buyer else f"\n💳 Tu peux maintenant payer {money(d['amount'])}."), did))
        elif action == "cancel":
            if st not in ("attente_acceptation", "attente_paiement"):
                raise EscrowError("Le paiement est déjà fait : utilise « Rembourser » (vendeur) ou ouvre un litige.")
            upd("annule")
            msgs.append((other, f"❌ {who} a annulé la transaction {tag}.", did))
        elif action == "pay":
            if st != "attente_paiement" or not is_buyer:
                raise EscrowError("Action impossible à ce stade.")
            bal = conn.execute("SELECT balance FROM users WHERE user_id=?", (me,)).fetchone()["balance"]
            if bal < d["amount"]:
                raise EscrowError(f"Solde insuffisant : il te manque {money(d['amount'] - bal)}. "
                                  f"Recharge ton solde (bouton 💰 Mon solde).")
            conn.execute("UPDATE users SET balance = balance - ? WHERE user_id = ?", (d["amount"], me))
            log_tx(conn, me, "escrow_bloque", -d["amount"], f"Paiement escrow #{did} : {d['title']}")
            upd("paye")
            msgs.append((other, f"🔒 {who} a payé <b>{money(d['amount'])}</b> pour {tag}.\n"
                                f"L'argent est bloqué en escrow. Livre maintenant, puis appuie sur « 📦 J'ai livré ».", did))
        elif action == "delivered":
            if st != "paye" or is_buyer:
                raise EscrowError("Action impossible à ce stade.")
            upd("livre")
            msgs.append((other, f"📦 {who} indique avoir livré {tag}.\nVérifie, puis confirme la réception "
                                f"(ou ouvre un litige en cas de problème).", did))
        elif action == "confirm":
            if st not in ("paye", "livre") or not is_buyer:
                raise EscrowError("Action impossible à ce stade.")
            net = _release(conn, d)
            msgs.append((other, f"💰 {who} a confirmé la réception de {tag}.\n<b>+{money(net)}</b> sur ton solde.", did))
        elif action == "refund":
            if st not in ("paye", "livre") or is_buyer:
                raise EscrowError("Action impossible à ce stade.")
            _refund(conn, d)
            msgs.append((other, f"↩️ {who} a annulé {tag} : <b>{money(d['amount'])}</b> remboursés sur ton solde.", did))
        elif action == "dispute":
            if st not in ("paye", "livre"):
                raise EscrowError("Action impossible à ce stade.")
            reason = (reason or "Non précisé").strip()[:500]
            conn.execute("UPDATE deals SET status='litige', dispute_reason=?, dispute_by=?, updated_at=datetime('now') "
                         "WHERE id=?", (reason, me, did))
            msgs.append((other, f"⚖️ {who} a ouvert un litige sur {tag}.\nMotif : {E(reason)}\n"
                                f"L'administrateur va trancher.", did))
            for a in ADMIN_IDS:
                msgs.append((a, f"⚖️ <b>LITIGE</b> sur {tag}\nOuvert par {who}\n"
                                f"Acheteur : {E(uname(conn, d['buyer_id']))} · Vendeur : {E(uname(conn, d['seller_id']))}\n"
                                f"Montant bloqué : <b>{money(d['amount'])}</b>\nMotif : {E(reason)}", did))
        else:
            raise EscrowError("Action inconnue.")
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
    log_tx(conn, d["seller_id"], "escrow_recu", net,
           f"Escrow #{d['id']} : {d['title']}" + (f" (commission {fee:.2f})" if fee else ""))
    conn.execute("UPDATE deals SET status='termine', updated_at=datetime('now') WHERE id=?", (d["id"],))
    return net


def _refund(conn, d):
    conn.execute("UPDATE users SET balance = balance + ? WHERE user_id = ?", (d["amount"], d["buyer_id"]))
    log_tx(conn, d["buyer_id"], "escrow_rembourse", d["amount"], f"Remboursement escrow #{d['id']} : {d['title']}")
    conn.execute("UPDATE deals SET status='rembourse', updated_at=datetime('now') WHERE id=?", (d["id"],))


def admin_resolve(deal_id, to):
    conn = get_db()
    msgs = []
    try:
        conn.execute("BEGIN IMMEDIATE")
        d = conn.execute("SELECT * FROM deals WHERE id = ?", (deal_id,)).fetchone()
        if not d or d["status"] not in ("paye", "livre", "litige"):
            raise EscrowError("Cette transaction n'a pas d'argent bloqué.")
        tag = f"#{d['id']} « {E(d['title'])} »"
        if to == "vendeur":
            net = _release(conn, d)
            msgs += [(d["seller_id"], f"⚖️ Décision de l'admin sur {tag} : en ta faveur. <b>+{money(net)}</b>.", d["id"]),
                     (d["buyer_id"], f"⚖️ Décision de l'admin sur {tag} : l'argent a été versé au vendeur.", d["id"])]
        else:
            _refund(conn, d)
            msgs += [(d["buyer_id"], f"⚖️ Décision de l'admin sur {tag} : en ta faveur. <b>{money(d['amount'])}</b> remboursés.", d["id"]),
                     (d["seller_id"], f"⚖️ Décision de l'admin sur {tag} : l'acheteur a été remboursé.", d["id"])]
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
    notify(msgs)


def request_withdraw(me, amount, method, address):
    if amount < MIN_WITHDRAW:
        raise EscrowError(f"Retrait minimum : {money(MIN_WITHDRAW)}.")
    conn = get_db()
    try:
        conn.execute("BEGIN IMMEDIATE")
        bal = conn.execute("SELECT balance FROM users WHERE user_id=?", (me,)).fetchone()["balance"]
        if bal < amount:
            raise EscrowError(f"Solde insuffisant (tu as {money(bal)}).")
        conn.execute("UPDATE users SET balance = balance - ? WHERE user_id = ?", (amount, me))
        cur = conn.execute("INSERT INTO withdrawals (user_id, amount, method, address) VALUES (?, ?, ?, ?)",
                           (me, amount, method, address[:200]))
        wid = cur.lastrowid
        log_tx(conn, me, "retrait", -amount, f"Demande de retrait #{wid} ({method})")
        conn.commit()
        who = uname(conn, me)
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
    notify([(a, f"💸 <b>Demande de retrait #{wid}</b>\n{E(who)} : <b>{money(amount)}</b>\n"
                f"Méthode : {E(method)}\nAdresse : <code>{E(address)}</code>\n\n"
                f"À traiter : ⚙️ Admin → 💸 Retraits.", None) for a in ADMIN_IDS])
    return wid


def admin_withdrawal(wid, action):
    conn = get_db()
    try:
        conn.execute("BEGIN IMMEDIATE")
        w = conn.execute("SELECT * FROM withdrawals WHERE id = ? AND status = 'en_attente'", (wid,)).fetchone()
        if not w:
            raise EscrowError("Retrait déjà traité ou introuvable.")
        conn.execute("UPDATE withdrawals SET status=?, processed_at=datetime('now') WHERE id=?", (action, wid))
        if action == "refuse":
            conn.execute("UPDATE users SET balance = balance + ? WHERE user_id = ?", (w["amount"], w["user_id"]))
            log_tx(conn, w["user_id"], "credit", w["amount"], f"Retrait #{wid} refusé : montant recrédité")
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
    notify([(w["user_id"],
             f"✅ Ton retrait #{wid} de <b>{money(w['amount'])}</b> a été envoyé ({E(w['method'])})." if action == "paye"
             else f"❌ Ton retrait #{wid} a été refusé. <b>{money(w['amount'])}</b> recrédités sur ton solde.", None)])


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
            raise EscrowError(f"{E(target)} introuvable : la personne doit d'abord taper /start dans le bot.")
        conn.execute("UPDATE users SET balance = balance + ? WHERE user_id = ?", (amount, u["user_id"]))
        log_tx(conn, u["user_id"], "credit", amount, "Recharge par l'admin")
        conn.commit()
        new = conn.execute("SELECT balance FROM users WHERE user_id = ?", (u["user_id"],)).fetchone()["balance"]
        name = uname(conn, u["user_id"])
    finally:
        conn.close()
    notify([(u["user_id"], f"💰 Ton solde a été rechargé de <b>{money(amount)}</b>.\nNouveau solde : <b>{money(new)}</b>", None)])
    return name, new


# ─── Affichage dans le bot ───────────────────────────────────────

BTN_NEW, BTN_LIST, BTN_BAL, BTN_WD, BTN_HELP, BTN_ADMIN = (
    "🤝 Nouvelle transaction", "📋 Mes transactions", "💰 Mon solde", "💸 Retirer", "❓ Aide", "⚙️ Admin")
MENU_BUTTONS = {BTN_NEW, BTN_LIST, BTN_BAL, BTN_WD, BTN_HELP, BTN_ADMIN}
WD_METHODS = ["USDT TRC20", "USDT ERC20", "USDT BEP20", "Autre"]


def main_menu(uid):
    rows = [[BTN_NEW, BTN_LIST], [BTN_BAL, BTN_WD], [BTN_HELP]]
    if uid in ADMIN_IDS:
        rows[2].append(BTN_ADMIN)
    return ReplyKeyboardMarkup(rows, resize_keyboard=True, is_persistent=True)


def links_markup():
    row = [InlineKeyboardButton(t, url=u) for t, u in
           (("🆘 Support", SUPPORT_URL), ("💬 Chat", CHAT_URL), ("📰 Actualités", NEWS_URL)) if u]
    return InlineKeyboardMarkup([row]) if row else None


def deal_card(d, me):
    """Texte + boutons d'une transaction, selon le rôle de la personne et l'état."""
    conn = get_db()
    buyer, seller = uname(conn, d["buyer_id"]), uname(conn, d["seller_id"])
    conn.close()
    role = "acheteur" if me == d["buyer_id"] else "vendeur" if me == d["seller_id"] else "admin"
    other = seller if role == "acheteur" else buyer
    ico, label = STATUS.get(d["status"], ("", d["status"]))
    fee = fee_of(d)
    lines = [f"🤝 <b>Transaction #{d['id']}</b>", f"📦 {E(d['title'])}"]
    if d["description"]:
        lines.append(f"📝 {E(d['description'])}")
    lines += [f"💰 Montant : <b>{money(d['amount'])}</b>",
              f"🛒 Acheteur : {E(buyer)}", f"🏷 Vendeur : {E(seller)}"]
    if fee:
        lines.append(f"Commission {d['fee_percent']:g} % : {money(fee)} → le vendeur reçoit {money(d['amount'] - fee)}")
    lines.append(f"\nÉtat : {ico} <b>{label}</b>")

    did, st = d["id"], d["status"]
    B = lambda t, a: InlineKeyboardButton(t, callback_data=f"d:{did}:{a}")
    rows, hint = [], ""
    if role in ("acheteur", "vendeur"):
        if st == "attente_acceptation":
            if d["creator_id"] == me:
                hint = f"⏳ En attente que {E(other)} accepte."
                rows = [[B("❌ Annuler", "cancel")]]
            else:
                hint = "Vérifie bien les conditions avant d'accepter."
                rows = [[B("✅ Accepter", "accept"), B("❌ Refuser", "cancel")]]
        elif st == "attente_paiement":
            if role == "acheteur":
                hint = f"💳 Paie {money(d['amount'])} depuis ton solde : l'argent sera bloqué et le vendeur ne le recevra qu'après ta confirmation."
                rows = [[B(f"🔒 Payer {money(d['amount'])}", "pay")], [B("❌ Annuler", "cancel")]]
            else:
                hint = f"⏳ En attente du paiement de {E(other)}. Ne livre rien avant que l'argent soit bloqué."
                rows = [[B("❌ Annuler", "cancel")]]
        elif st in ("paye", "livre"):
            if role == "vendeur":
                hint = ("🔒 L'argent est bloqué. Livre maintenant, puis appuie sur « J'ai livré »." if st == "paye"
                        else f"📦 Livraison signalée. En attente de la confirmation de {E(other)}.")
                rows = ([[B("📦 J'ai livré", "delivered")]] if st == "paye" else []) + \
                       [[B("↩️ Rembourser l'acheteur", "refund"), B("⚖️ Litige", "dispute")]]
            else:
                hint = ("📦 Le vendeur dit avoir livré. Vérifie bien avant de confirmer : l'argent lui sera versé."
                        if st == "livre" else "🔒 Ton argent est bloqué en sécurité. Confirme seulement quand tu as tout reçu.")
                rows = [[B("✅ J'ai bien reçu — libérer l'argent", "confirm")], [B("⚖️ Ouvrir un litige", "dispute")]]
        elif st == "litige":
            hint = f"⚖️ L'administrateur va trancher.\nMotif : {E(d['dispute_reason'] or '')}"
    if role == "admin" and st in ("paye", "livre", "litige"):
        rows = [[InlineKeyboardButton("💰 Payer le vendeur", callback_data=f"a:res:{did}:vendeur"),
                 InlineKeyboardButton("↩️ Rembourser l'acheteur", callback_data=f"a:res:{did}:acheteur")]]
        if d["dispute_reason"]:
            hint = f"Motif du litige : {E(d['dispute_reason'])}"
    rows.append([InlineKeyboardButton("🔄 Actualiser", callback_data=f"d:{did}:view")])
    text = "\n".join(lines) + (f"\n\n{hint}" if hint else "")
    return text, InlineKeyboardMarkup(rows)


CONFIRM_TEXT = {
    "pay": "Payer {amt} ? L'argent sera retiré de ton solde et bloqué jusqu'à ta confirmation.",
    "confirm": "Confirmer la réception ? L'argent sera versé au vendeur. C'est définitif.",
    "refund": "Rembourser l'acheteur et annuler la transaction ?",
    "cancel": "Annuler cette transaction ?",
    "delivered": "Confirmer que tu as livré ?",
    "accept": "Accepter cette transaction ?",
}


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


def welcome_text(uid):
    u = get_user(uid)
    bal = u["balance"] if u else 0
    fee = f" Commission : {ESCROW_FEE:g} % (payée par le vendeur)." if ESCROW_FEE else ""
    return (f"🔒 <b>{E(BOT_NAME)}</b> — paiement sécurisé entre acheteur et vendeur\n\n"
            f"🆔 Ton ID : <code>{uid}</code>\n💰 Solde : <b>{money(bal)}</b>\n\n"
            f"<b>Comment ça marche :</b>\n"
            f"1. Crée une transaction avec le @ de l'autre personne\n"
            f"2. Elle accepte, puis l'acheteur paie : l'argent est <b>bloqué</b>\n"
            f"3. Le vendeur livre\n"
            f"4. L'acheteur confirme → le vendeur reçoit l'argent\n"
            f"En cas de problème, un litige est tranché par l'admin.{fee}\n\n"
            f"Utilise les boutons en bas 👇")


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
    await chat.send_photo(photo=make_captcha_image(code),
                          caption="🤖 Vérification : choisis le nombre affiché sur l'image",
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
    if not await guard(update, context):
        return
    uid = update.effective_user.id
    await update.effective_chat.send_message(welcome_text(uid), parse_mode="HTML", reply_markup=main_menu(uid))
    lm = links_markup()
    if lm:
        await update.effective_chat.send_message("Liens utiles :", reply_markup=lm)


async def cmd_cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    await update.effective_chat.send_message("Opération annulée.", reply_markup=main_menu(update.effective_user.id))


async def on_captcha(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    uid = q.from_user.id
    expected = _captchas.get(uid)
    if expected is None:
        await q.answer("Tape /start pour recommencer")
        return
    if q.data.split(":", 1)[1] != expected:
        await q.answer("❌ Mauvais nombre, réessaie", show_alert=True)
        try:
            await q.message.delete()
        except Exception:
            pass
        await send_captcha(q.message.chat, uid)
        return
    _captchas.pop(uid, None)
    conn = get_db()
    cur = conn.execute("UPDATE users SET verified = 1 WHERE user_id = ? AND verified = 0", (uid,))
    if cur.rowcount and REG_BONUS > 0:
        conn.execute("UPDATE users SET balance = balance + ? WHERE user_id = ?", (REG_BONUS, uid))
        log_tx(conn, uid, "credit", REG_BONUS, "Bonus d'inscription")
    conn.commit()
    conn.close()
    await q.answer("✅ Vérifié !")
    try:
        await q.message.delete()
    except Exception:
        pass
    await q.message.chat.send_message(welcome_text(uid), parse_mode="HTML", reply_markup=main_menu(uid))


async def show_balance(update, context):
    uid = update.effective_user.id
    conn = get_db()
    u = conn.execute("SELECT balance FROM users WHERE user_id=?", (uid,)).fetchone()
    txs = conn.execute("SELECT * FROM transactions WHERE user_id=? ORDER BY id DESC LIMIT 8", (uid,)).fetchall()
    held = conn.execute("SELECT COALESCE(SUM(amount),0) FROM deals WHERE buyer_id=? AND status IN ('paye','livre','litige')",
                        (uid,)).fetchone()[0]
    conn.close()
    lines = [f"💰 <b>Ton solde : {money(u['balance'] if u else 0)}</b>"]
    if held:
        lines.append(f"🔒 Bloqué en escrow (tes achats en cours) : {money(held)}")
    lines.append("\n<b>Recharger :</b>")
    lines.append(E(RECHARGE_INFO) if RECHARGE_INFO else
                 "Envoie tes USDT ou ton ticket Transcash à l'administrateur, avec la preuve de paiement. "
                 "Il rechargera ton solde.")
    lines.append(f"Donne-lui ton ID : <code>{uid}</code>")
    if txs:
        lines.append("\n<b>Dernières opérations :</b>")
        for t in txs:
            sign = "+" if t["amount"] > 0 else ""
            lines.append(f"• {t['created_at'][:10]} · {E(t['description'] or t['type'])} · <b>{sign}{t['amount']:.2f}</b>")
    await reply(update, "\n".join(lines), links_markup())


async def show_deals(update, context, edit=False):
    uid = update.effective_user.id
    conn = get_db()
    rows = conn.execute("SELECT * FROM deals WHERE buyer_id=? OR seller_id=? ORDER BY updated_at DESC LIMIT 15",
                        (uid, uid)).fetchall()
    conn.close()
    if not rows:
        await reply(update, "📋 Tu n'as encore aucune transaction.\nAppuie sur « 🤝 Nouvelle transaction » pour commencer.")
        return
    kb = []
    for d in rows:
        ico = STATUS.get(d["status"], ("•", ""))[0]
        role = "achat" if d["buyer_id"] == uid else "vente"
        kb.append([InlineKeyboardButton(f"{ico} #{d['id']} · {d['title'][:22]} · {d['amount']:.2f} ({role})",
                                        callback_data=f"d:{d['id']}:view")])
    await reply(update, "📋 <b>Tes transactions</b> (les plus récentes en haut) :", InlineKeyboardMarkup(kb), edit=edit)


async def start_new_deal(update, context):
    context.user_data.clear()
    context.user_data["flow"] = "deal"
    kb = InlineKeyboardMarkup([[InlineKeyboardButton("🛒 J'achète", callback_data="nd:role:acheteur"),
                                InlineKeyboardButton("📦 Je vends", callback_data="nd:role:vendeur")],
                               [InlineKeyboardButton("Annuler", callback_data="nd:cancel")]])
    await reply(update, "🤝 <b>Nouvelle transaction</b>\n\nTu es l'acheteur ou le vendeur ?", kb)


async def start_withdraw(update, context):
    context.user_data.clear()
    u = get_user(update.effective_user.id)
    bal = u["balance"] if u else 0
    if bal < MIN_WITHDRAW:
        await reply(update, f"💸 Ton solde est de {money(bal)}. Le retrait minimum est de {money(MIN_WITHDRAW)}.")
        return
    context.user_data.update(flow="wd", step="amount")
    await reply(update, f"💸 <b>Retrait</b>\nSolde disponible : <b>{money(bal)}</b>\n\n"
                        f"Combien veux-tu retirer ? (minimum {money(MIN_WITHDRAW)})\nEnvoie le montant, ou /annuler.")


async def show_help(update, context):
    await reply(update,
                "❓ <b>Aide</b>\n\n"
                "• <b>Nouvelle transaction</b> : tu choisis si tu achètes ou vends, tu donnes le @ de l'autre "
                "personne, l'objet et le montant. L'autre personne doit avoir démarré ce bot.\n"
                "• L'acheteur paie avec son <b>solde</b> : l'argent est bloqué, personne ne peut le toucher.\n"
                "• Le vendeur livre, l'acheteur confirme → le vendeur est payé.\n"
                "• Problème ? « Ouvrir un litige » : l'admin décide.\n"
                "• <b>Mon solde</b> : voir ton solde et comment recharger.\n"
                "• <b>Retirer</b> : demander l'envoi de ton argent (USDT).\n\n"
                "Commandes : /start (menu), /annuler (arrêter une saisie)", links_markup())


async def show_admin(update, context, edit=False):
    if update.effective_user.id not in ADMIN_IDS:
        return
    conn = get_db()
    users = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    held = conn.execute("SELECT COUNT(*) c, COALESCE(SUM(amount),0) s FROM deals WHERE status IN ('paye','livre','litige')").fetchone()
    done = conn.execute("SELECT COUNT(*) c, COALESCE(SUM(ROUND(amount*fee_percent/100,2)),0) f FROM deals WHERE status='termine'").fetchone()
    disp = conn.execute("SELECT COUNT(*) FROM deals WHERE status='litige'").fetchone()[0]
    wds = conn.execute("SELECT COUNT(*) c, COALESCE(SUM(amount),0) s FROM withdrawals WHERE status='en_attente'").fetchone()
    total = conn.execute("SELECT COALESCE(SUM(balance),0) FROM users").fetchone()[0]
    conn.close()
    text = (f"⚙️ <b>Administration</b>\n\n👥 Utilisateurs : {users}\n"
            f"🔒 Bloqué en escrow : {money(held['s'])} ({held['c']} transaction(s))\n"
            f"✅ Escrows terminés : {done['c']} · commissions : {money(done['f'])}\n"
            f"💰 Total des soldes clients : {money(total)}\n"
            f"⚖️ Litiges ouverts : {disp}\n💸 Retraits à payer : {wds['c']} ({money(wds['s'])})\n\n"
            f"Recharger un client : bouton ci-dessous, ou <code>/credit @pseudo montant</code>")
    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton(f"⚖️ Litiges ({disp})", callback_data="a:disputes"),
         InlineKeyboardButton(f"💸 Retraits ({wds['c']})", callback_data="a:wds")],
        [InlineKeyboardButton("🔒 En cours", callback_data="a:active"),
         InlineKeyboardButton("➕ Recharger un client", callback_data="a:credit")],
        [InlineKeyboardButton("🔄 Actualiser", callback_data="a:home")]])
    await reply(update, text, kb, edit=edit)


async def on_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await guard(update, context):
        return
    uid = update.effective_user.id
    txt = (update.message.text or "").strip()

    # Boutons du menu principal : ils interrompent toute saisie en cours
    if txt in MENU_BUTTONS:
        context.user_data.clear()
        if txt == BTN_NEW:
            return await start_new_deal(update, context)
        if txt == BTN_LIST:
            return await show_deals(update, context)
        if txt == BTN_BAL:
            return await show_balance(update, context)
        if txt == BTN_WD:
            return await start_withdraw(update, context)
        if txt == BTN_HELP:
            return await show_help(update, context)
        if txt == BTN_ADMIN:
            return await show_admin(update, context)

    ud = context.user_data
    flow, step = ud.get("flow"), ud.get("step")

    if flow == "deal":
        if step == "cp":
            m = re.fullmatch(r"(?:https?://)?(?:t\.me/|@)?([A-Za-z0-9_]{3,32})/?", txt.strip())
            if not m:
                return await reply(update, "Envoie le @ de l'autre personne, par exemple <code>@pseudo</code>.")
            ud.update(cp=m.group(1), step="title")
            return await reply(update, "📦 Quel est l'objet de la transaction ?\n(ex. « Compte Netflix 1 an », « Logo », « iPhone 13 »)")
        if step == "title":
            if len(txt) < 2:
                return await reply(update, "Décris l'objet en quelques mots.")
            ud.update(title=txt[:120], step="amount")
            return await reply(update, f"💰 Quel est le montant (en {CURRENCY}) ?")
        if step == "amount":
            amt = parse_amount(txt)
            if not amt:
                return await reply(update, "Envoie un montant valide, par exemple <code>50</code> ou <code>12.5</code>.")
            ud.update(amount=amt, step="confirm")
            role = ud["role"]
            fee = round(amt * ESCROW_FEE / 100, 2)
            recap = (f"🧾 <b>Récapitulatif</b>\n\nTu es : <b>{role}</b>\n"
                     f"{'Vendeur' if role == 'acheteur' else 'Acheteur'} : @{E(ud['cp'])}\n"
                     f"Objet : {E(ud['title'])}\nMontant : <b>{money(amt)}</b>")
            if fee:
                recap += f"\nCommission {ESCROW_FEE:g} % (vendeur) : {money(fee)}"
            kb = InlineKeyboardMarkup([[InlineKeyboardButton("✅ Créer la transaction", callback_data="nd:ok"),
                                        InlineKeyboardButton("❌ Annuler", callback_data="nd:cancel")]])
            return await reply(update, recap, kb)
        if step == "role":
            return await reply(update, "Choisis d'abord « J'achète » ou « Je vends » avec les boutons ci-dessus.")

    if flow == "wd":
        if step == "amount":
            amt = parse_amount(txt)
            if not amt:
                return await reply(update, "Envoie un montant valide, par exemple <code>50</code>.")
            ud.update(amount=amt, step="method")
            kb = InlineKeyboardMarkup([[InlineKeyboardButton(m, callback_data=f"wd:m:{i}")]
                                       for i, m in enumerate(WD_METHODS)] +
                                      [[InlineKeyboardButton("Annuler", callback_data="wd:cancel")]])
            return await reply(update, f"Retrait de <b>{money(amt)}</b>. Par quel moyen ?", kb)
        if step == "addr":
            if len(txt) < 6:
                return await reply(update, "Envoie ton adresse de réception complète.")
            ud.update(address=txt[:200], step="confirm")
            kb = InlineKeyboardMarkup([[InlineKeyboardButton("✅ Confirmer le retrait", callback_data="wd:ok"),
                                        InlineKeyboardButton("❌ Annuler", callback_data="wd:cancel")]])
            return await reply(update, f"💸 <b>Confirme ton retrait</b>\n\nMontant : <b>{money(ud['amount'])}</b>\n"
                                       f"Moyen : {E(ud['method'])}\nAdresse : <code>{E(ud['address'])}</code>\n\n"
                                       f"⚠️ Vérifie bien l'adresse : un envoi à une mauvaise adresse est perdu.", kb)

    if flow == "dispute":
        did = ud.get("deal")
        context.user_data.clear()
        try:
            d = deal_action(uid, did, "dispute", txt)
        except EscrowError as e:
            return await reply(update, f"❌ {e}")
        text, kb = deal_card(d, uid)
        return await reply(update, "⚖️ Litige ouvert. L'administrateur a été prévenu.\n\n" + text, kb)

    if flow == "credit" and uid in ADMIN_IDS:
        parts = txt.split()
        amt = parse_amount(parts[-1]) if len(parts) >= 2 else None
        if not amt:
            return await reply(update, "Format : <code>@pseudo montant</code> (ex. <code>@jean 50</code>), ou /annuler.")
        context.user_data.clear()
        try:
            name, new = admin_credit(parts[0], amt)
        except EscrowError as e:
            return await reply(update, f"❌ {e}")
        return await reply(update, f"✅ {E(name)} rechargé de <b>{money(amt)}</b>. Nouveau solde : <b>{money(new)}</b>")

    await update.effective_chat.send_message("Utilise les boutons du menu 👇", reply_markup=main_menu(uid))


async def on_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    if not await guard(update, context):
        await q.answer()
        return
    uid = q.from_user.id
    data = q.data
    ud = context.user_data

    # ── Création de transaction
    if data.startswith("nd:"):
        if data == "nd:cancel":
            context.user_data.clear()
            await q.answer("Annulé")
            return await reply(update, "Création annulée.", edit=True)
        if data.startswith("nd:role:"):
            ud.update(flow="deal", role=data.split(":")[2], step="cp")
            await q.answer()
            who = "du vendeur" if ud["role"] == "acheteur" else "de l'acheteur"
            return await reply(update, f"Tu es <b>{ud['role']}</b>.\n\n👤 Envoie le @ {who} (ex. <code>@pseudo</code>).\n"
                                       f"⚠️ Cette personne doit avoir démarré ce bot.", edit=True)
        if data == "nd:ok":
            if ud.get("flow") != "deal" or ud.get("step") != "confirm":
                await q.answer("Cette création a expiré, recommence.", show_alert=True)
                return
            await q.answer()
            try:
                did = create_deal(uid, ud["role"], ud["cp"], ud["title"], ud["amount"])
            except EscrowError as e:
                context.user_data.clear()
                return await reply(update, f"❌ {e}", edit=True)
            context.user_data.clear()
            conn = get_db()
            d = conn.execute("SELECT * FROM deals WHERE id=?", (did,)).fetchone()
            conn.close()
            text, kb = deal_card(d, uid)
            return await reply(update, "✅ Transaction créée, l'autre personne a été prévenue.\n\n" + text, kb, edit=True)

    # ── Retrait
    if data.startswith("wd:"):
        if data == "wd:cancel":
            context.user_data.clear()
            await q.answer("Annulé")
            return await reply(update, "Retrait annulé.", edit=True)
        if data.startswith("wd:m:") and ud.get("flow") == "wd":
            ud.update(method=WD_METHODS[int(data.split(":")[2])], step="addr")
            await q.answer()
            return await reply(update, f"Moyen : <b>{E(ud['method'])}</b>\n\n📨 Envoie ton adresse de réception.", edit=True)
        if data == "wd:ok" and ud.get("flow") == "wd" and ud.get("step") == "confirm":
            await q.answer()
            try:
                wid = request_withdraw(uid, ud["amount"], ud["method"], ud["address"])
            except EscrowError as e:
                context.user_data.clear()
                return await reply(update, f"❌ {e}", edit=True)
            context.user_data.clear()
            return await reply(update, f"✅ Demande de retrait #{wid} envoyée à l'administrateur.\n"
                                       f"Le montant est réservé sur ton solde ; tu seras prévenu dès l'envoi.", edit=True)
        await q.answer("Ce retrait a expiré, recommence.", show_alert=True)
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
            await q.answer("Transaction introuvable", show_alert=True)
            return
        if action == "view":
            await q.answer()
            text, kb = deal_card(d, uid)
            return await reply(update, text, kb, edit=True)
        if action == "dispute":
            ud.clear()
            ud.update(flow="dispute", deal=did)
            await q.answer()
            return await reply(update, f"⚖️ <b>Litige sur la transaction #{did}</b>\n\nExplique le problème en un message "
                                       f"(l'argent reste bloqué et l'admin décidera). Ou /annuler.")
        if action in CONFIRM_TEXT and not confirmed:
            await q.answer()
            kb = InlineKeyboardMarkup([[InlineKeyboardButton("✅ Oui, confirmer", callback_data=f"d:{did}:{action}:y"),
                                        InlineKeyboardButton("↩️ Retour", callback_data=f"d:{did}:view")]])
            return await reply(update, f"#{did} « {E(d['title'])} »\n\n" +
                               CONFIRM_TEXT[action].format(amt=money(d["amount"])), kb, edit=True)
        try:
            d = deal_action(uid, did, action)
        except EscrowError as e:
            await q.answer(str(e)[:190], show_alert=True)
            return
        await q.answer("✅ " + STATUS[d["status"]][1])
        text, kb = deal_card(d, uid)
        return await reply(update, text, kb, edit=True)

    # ── Administration
    if data.startswith("a:") and uid in ADMIN_IDS:
        parts = data.split(":")
        if parts[1] == "home":
            await q.answer()
            return await show_admin(update, context, edit=True)
        if parts[1] == "credit":
            ud.clear()
            ud.update(flow="credit")
            await q.answer()
            return await reply(update, "➕ <b>Recharger un client</b>\nEnvoie : <code>@pseudo montant</code> "
                                       "(ex. <code>@jean 50</code>) ou <code>ID montant</code>. /annuler pour arrêter.")
        if parts[1] in ("disputes", "active"):
            await q.answer()
            conn = get_db()
            sql = ("SELECT * FROM deals WHERE status='litige' ORDER BY updated_at" if parts[1] == "disputes"
                   else "SELECT * FROM deals WHERE status IN ('attente_acceptation','attente_paiement','paye','livre') "
                        "ORDER BY updated_at DESC LIMIT 20")
            rows = conn.execute(sql).fetchall()
            conn.close()
            if not rows:
                return await reply(update, "Aucun litige 👍" if parts[1] == "disputes" else "Aucune transaction en cours.")
            kb = [[InlineKeyboardButton(f"{STATUS[d['status']][0]} #{d['id']} · {d['title'][:22]} · {d['amount']:.2f}",
                                        callback_data=f"d:{d['id']}:view")] for d in rows]
            return await reply(update, "⚖️ Litiges à trancher :" if parts[1] == "disputes" else "🔒 Transactions en cours :",
                               InlineKeyboardMarkup(kb))
        if parts[1] == "res":
            did, to = int(parts[2]), parts[3]
            if len(parts) < 5:
                await q.answer()
                kb = InlineKeyboardMarkup([[InlineKeyboardButton("✅ Oui", callback_data=f"a:res:{did}:{to}:y"),
                                            InlineKeyboardButton("↩️ Retour", callback_data=f"d:{did}:view")]])
                return await reply(update, f"#{did} : " + ("verser l'argent bloqué au <b>vendeur</b> ?" if to == "vendeur"
                                                          else "<b>rembourser l'acheteur</b> ?"), kb, edit=True)
            try:
                admin_resolve(did, to)
            except EscrowError as e:
                await q.answer(str(e)[:190], show_alert=True)
                return
            await q.answer("✅ Décision appliquée")
            conn = get_db()
            d = conn.execute("SELECT * FROM deals WHERE id=?", (did,)).fetchone()
            conn.close()
            text, kb = deal_card(d, uid)
            return await reply(update, text, kb, edit=True)
        if parts[1] == "wds":
            await q.answer()
            conn = get_db()
            rows = conn.execute("SELECT * FROM withdrawals WHERE status='en_attente' ORDER BY id").fetchall()
            items = [(w, uname(conn, w["user_id"])) for w in rows]
            conn.close()
            if not items:
                return await reply(update, "Aucun retrait en attente.")
            for w, who in items:
                kb = InlineKeyboardMarkup([[InlineKeyboardButton("✅ Payé", callback_data=f"a:wd:{w['id']}:paye"),
                                            InlineKeyboardButton("❌ Refuser", callback_data=f"a:wd:{w['id']}:refuse")]])
                await reply(update, f"💸 <b>Retrait #{w['id']}</b>\n{E(who)} : <b>{money(w['amount'])}</b>\n"
                                    f"Moyen : {E(w['method'])}\nAdresse : <code>{E(w['address'])}</code>", kb)
            return
        if parts[1] == "wd":
            wid, act = int(parts[2]), parts[3]
            if len(parts) < 5:
                await q.answer()
                kb = InlineKeyboardMarkup([[InlineKeyboardButton("✅ Oui", callback_data=f"a:wd:{wid}:{act}:y"),
                                            InlineKeyboardButton("↩️ Non", callback_data="a:wds")]])
                return await reply(update, f"Retrait #{wid} : " + ("confirmer que tu as <b>envoyé le paiement</b> ?" if act == "paye"
                                                                  else "<b>refuser</b> et recréditer le client ?"), kb, edit=True)
            try:
                admin_withdrawal(wid, act)
            except EscrowError as e:
                await q.answer(str(e)[:190], show_alert=True)
                return
            await q.answer("✅ Fait")
            return await reply(update, f"Retrait #{wid} : " + ("marqué comme payé ✅" if act == "paye" else "refusé, client recrédité ❌"),
                               edit=True)

    await q.answer()


async def cmd_credit(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Admin : /credit @pseudo montant"""
    if update.effective_user.id not in ADMIN_IDS:
        return
    if len(context.args) < 2 or not parse_amount(context.args[1]):
        return await reply(update, "Usage : <code>/credit @pseudo montant</code>")
    try:
        name, new = admin_credit(context.args[0], parse_amount(context.args[1]))
    except EscrowError as e:
        return await reply(update, f"❌ {e}")
    await reply(update, f"✅ {E(name)} rechargé de <b>{money(parse_amount(context.args[1]))}</b>. Nouveau solde : <b>{money(new)}</b>")


async def on_error(update, context):
    logger.error(f"Erreur bot : {context.error!r}")


def build_bot_application(with_updater: bool):
    b = (Application.builder().token(BOT_TOKEN)
         .connect_timeout(20).read_timeout(30).write_timeout(30).pool_timeout(30))
    b = b.get_updates_read_timeout(40) if with_updater else b.updater(None)
    application = b.build()
    application.add_handler(CommandHandler(["start", "menu"], cmd_start))
    application.add_handler(CommandHandler(["annuler", "cancel"], cmd_cancel))
    application.add_handler(CommandHandler("credit", cmd_credit))
    application.add_handler(CommandHandler(["aide", "help"], show_help))
    application.add_handler(CallbackQueryHandler(on_captcha, pattern=r"^cap:"))
    application.add_handler(CallbackQueryHandler(on_button))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_text))
    application.add_error_handler(on_error)
    return application


async def setup_bot_profile(bot):
    """Commandes du menu Telegram + suppression de l'ancien bouton d'application."""
    await bot.set_my_commands([BotCommand("start", "Menu principal"), BotCommand("annuler", "Annuler la saisie en cours"),
                               BotCommand("aide", "Comment ça marche")])
    await bot.set_chat_menu_button(menu_button=MenuButtonCommands())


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
    return "Bot escrow en ligne. Ouvre-le dans Telegram.", 200, {"Content-Type": "text/plain; charset=utf-8"}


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
