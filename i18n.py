"""Textes du bot en français (fr) et en anglais (en)."""

T = {
    "fr": {
        # Boutons du menu
        "b_new": "🤝 Nouvelle transaction", "b_list": "📋 Mes transactions", "b_bal": "💰 Mon solde",
        "b_wd": "💸 Retirer", "b_help": "❓ Aide", "b_lang": "🌐 Langue", "b_admin": "⚙️ Admin",
        "b_ref": "👥 Parrainage",
        "ref": "👥 <b>Parrainage</b>\n\nInvite tes contacts avec ton lien personnel :\n<code>{link}</code>\n\n"
               "🎁 Tu gagnes <b>{bonus}</b> sur ton solde pour chaque filleul qui termine sa première transaction "
               "escrow d'au moins {min}.\n\n👥 Filleuls inscrits : <b>{n}</b>\n✅ Filleuls récompensés : <b>{paid}</b>\n"
               "💰 Gains du parrainage : <b>{earned}</b>",
        "ref_share": "🔒 {name} : achète et vends en toute sécurité sur Telegram, l'argent reste bloqué jusqu'à la livraison.",
        "k_share": "📤 Partager mon lien",
        "n_ref_joined": "👥 Nouveau filleul : {who} a rejoint le bot avec ton lien.\n🎁 Tu recevras {amt} dès qu'il "
                        "terminera sa première transaction d'au moins {min}.",
        "n_ref_reward": "🎁 Bonus de parrainage : <b>+{amt}</b> sur ton solde, grâce à {who} qui a terminé sa première transaction.",
        "tx_parrainage": "Bonus de parrainage",
        "k_bc": "📢 Message à tous",
        "bc_ask": "📢 <b>Message à tous les utilisateurs</b>\n\nEnvoie maintenant le message à diffuser : texte, photo "
                  "(avec légende), vidéo ou fichier. Il sera envoyé tel quel.\n/annuler pour arrêter.",
        "bc_confirm": "👆 Ce message sera envoyé à <b>{n}</b> utilisateur(s). On envoie ?",
        "k_bc_send": "✅ Envoyer à {n} utilisateur(s)",
        "bc_started": "📢 Envoi en cours à {n} utilisateur(s)… Tu recevras un résumé à la fin.",
        "bc_done": "📢 <b>Diffusion terminée</b>\n✅ Reçu : {ok}\n🚫 Non reçu (bot bloqué ou compte supprimé) : {fail}",
        "bc_cancelled": "Diffusion annulée.",
        "bc_expired": "Cette diffusion a expiré, recommence.",
        # Langue
        "lang_ask": "🌐 Choisis ta langue / Choose your language",
        "lang_set": "✅ Langue : Français",
        # Rôles et états
        "role_acheteur": "acheteur", "role_vendeur": "vendeur",
        "Role_acheteur": "Acheteur", "Role_vendeur": "Vendeur",
        "st_attente_acceptation": "En attente d'acceptation", "st_attente_paiement": "En attente du paiement",
        "st_paye": "Payé — argent bloqué", "st_livre": "Livré — attente de confirmation",
        "st_litige": "Litige en cours", "st_termine": "Terminé", "st_rembourse": "Remboursé", "st_annule": "Annulé",
        # Historique du solde
        "tx_escrow_bloque": "Paiement escrow", "tx_escrow_recu": "Escrow reçu",
        "tx_escrow_rembourse": "Remboursement escrow", "tx_retrait": "Retrait", "tx_credit": "Recharge",
        "tx_retrait_refuse": "Retrait refusé, recrédité", "tx_bonus": "Bonus d'inscription",
        # Notifications
        "btn_view": "🔎 Voir la transaction #{did}",
        "n_new_deal": "🤝 <b>Nouvelle transaction escrow #{did}</b>\n\n{who} te propose : <b>{title}</b>\n"
                      "💰 Montant : <b>{amt}</b>\nTu es le <b>{role}</b>.\n\nOuvre la transaction pour accepter ou refuser.",
        "n_accepted": "✅ {who} a accepté la transaction {tag}.",
        "n_accepted_pay": "✅ {who} a accepté la transaction {tag}.\n💳 Tu peux maintenant payer {amt}.",
        "n_cancelled": "❌ {who} a annulé la transaction {tag}.",
        "n_paid": "🔒 {who} a payé <b>{amt}</b> pour {tag}.\nL'argent est bloqué en escrow. "
                  "Livre maintenant, puis appuie sur « 📦 J'ai livré ».",
        "n_delivered": "📦 {who} indique avoir livré {tag}.\nVérifie, puis confirme la réception "
                       "(ou ouvre un litige en cas de problème).",
        "n_confirmed": "💰 {who} a confirmé la réception de {tag}.\n<b>+{net}</b> sur ton solde.",
        "n_refunded": "↩️ {who} a annulé {tag} : <b>{amt}</b> remboursés sur ton solde.",
        "n_dispute": "⚖️ {who} a ouvert un litige sur {tag}.\nMotif : {reason}\nL'administrateur va trancher.",
        "n_dispute_admin": "⚖️ <b>LITIGE</b> sur {tag}\nOuvert par {who}\nAcheteur : {buyer} · Vendeur : {seller}\n"
                           "Montant bloqué : <b>{amt}</b>\nMotif : {reason}",
        "n_res_win_seller": "⚖️ Décision de l'admin sur {tag} : en ta faveur. <b>+{amt}</b>.",
        "n_res_lose_buyer": "⚖️ Décision de l'admin sur {tag} : l'argent a été versé au vendeur.",
        "n_res_win_buyer": "⚖️ Décision de l'admin sur {tag} : en ta faveur. <b>{amt}</b> remboursés.",
        "n_res_lose_seller": "⚖️ Décision de l'admin sur {tag} : l'acheteur a été remboursé.",
        "n_wd_admin": "💸 <b>Demande de retrait #{wid}</b>\n{who} : <b>{amt}</b>\nMoyen : {method}\n"
                      "Adresse : <code>{addr}</code>\n\nÀ traiter : ⚙️ Admin → 💸 Retraits.",
        "n_wd_paid": "✅ Ton retrait #{wid} de <b>{amt}</b> a été envoyé ({method}).",
        "n_wd_refused": "❌ Ton retrait #{wid} a été refusé. <b>{amt}</b> recrédités sur ton solde.",
        "n_credited": "💰 Ton solde a été rechargé de <b>{amt}</b>.\nNouveau solde : <b>{new}</b>",
        # Erreurs
        "e_role": "Rôle invalide.",
        "e_not_started": "{user} n'a pas encore démarré ce bot. Demande-lui d'ouvrir le bot et de taper /start, "
                         "puis recommence.",
        "e_self": "Tu ne peux pas faire une transaction avec toi-même.",
        "e_not_found": "Transaction introuvable.",
        "e_impossible": "Action impossible à ce stade.",
        "e_already_paid": "Le paiement est déjà fait : utilise « Rembourser » (vendeur) ou ouvre un litige.",
        "e_insufficient": "Solde insuffisant : il te manque {missing}. Recharge ton solde (bouton 💰 Mon solde).",
        "e_unknown": "Action inconnue.",
        "e_no_held": "Cette transaction n'a pas d'argent bloqué.",
        "e_wd_min": "Retrait minimum : {min}.",
        "e_wd_bal": "Solde insuffisant (tu as {bal}).",
        "e_wd_done": "Retrait déjà traité ou introuvable.",
        "e_credit_nf": "{target} introuvable : la personne doit d'abord taper /start dans le bot.",
        "no_reason": "Non précisé",
        # Fiche d'une transaction
        "c_title": "🤝 <b>Transaction #{did}</b>",
        "c_amount": "💰 Montant : <b>{amt}</b>",
        "c_buyer": "🛒 Acheteur : {u}", "c_seller": "🏷 Vendeur : {u}",
        "c_fee": "Commission {p} % : {fee} → le vendeur reçoit {net}",
        "c_state": "État : {ico} <b>{label}</b>",
        "h_wait_accept": "⏳ En attente que {other} accepte.",
        "h_check": "Vérifie bien les conditions avant d'accepter.",
        "h_pay": "💳 Paie {amt} depuis ton solde : l'argent sera bloqué et le vendeur ne le recevra "
                 "qu'après ta confirmation.",
        "h_wait_pay": "⏳ En attente du paiement de {other}. Ne livre rien avant que l'argent soit bloqué.",
        "h_seller_paid": "🔒 L'argent est bloqué. Livre maintenant, puis appuie sur « J'ai livré ».",
        "h_seller_delivered": "📦 Livraison signalée. En attente de la confirmation de {other}.",
        "h_buyer_delivered": "📦 Le vendeur dit avoir livré. Vérifie bien avant de confirmer : l'argent lui sera versé.",
        "h_buyer_paid": "🔒 Ton argent est bloqué en sécurité. Confirme seulement quand tu as tout reçu.",
        "h_dispute": "⚖️ L'administrateur va trancher.\nMotif : {reason}",
        "h_admin_reason": "Motif du litige : {reason}",
        # Boutons
        "k_cancel": "❌ Annuler", "k_accept": "✅ Accepter", "k_refuse": "❌ Refuser", "k_pay": "🔒 Payer {amt}",
        "k_delivered": "📦 J'ai livré", "k_refund": "↩️ Rembourser l'acheteur", "k_dispute_s": "⚖️ Litige",
        "k_confirm": "✅ J'ai bien reçu — libérer l'argent", "k_dispute": "⚖️ Ouvrir un litige",
        "k_pay_seller": "💰 Payer le vendeur", "k_refresh": "🔄 Actualiser", "k_yes_confirm": "✅ Oui, confirmer",
        "k_back": "↩️ Retour", "k_yes": "✅ Oui", "k_no": "↩️ Non", "k_cancel_plain": "Annuler",
        "k_buy": "🛒 J'achète", "k_sell": "📦 Je vends", "k_create": "✅ Créer la transaction",
        "k_wd_confirm": "✅ Confirmer le retrait", "k_paid": "✅ Payé", "k_disputes": "⚖️ Litiges ({n})",
        "k_wds": "💸 Retraits ({n})", "k_active": "🔒 En cours", "k_credit": "➕ Recharger un client",
        "k_other_method": "Autre",
        # Confirmations
        "cf_pay": "Payer {amt} ? L'argent sera retiré de ton solde et bloqué jusqu'à ta confirmation.",
        "cf_confirm": "Confirmer la réception ? L'argent sera versé au vendeur. C'est définitif.",
        "cf_refund": "Rembourser l'acheteur et annuler la transaction ?",
        "cf_cancel": "Annuler cette transaction ?",
        "cf_delivered": "Confirmer que tu as livré ?",
        "cf_accept": "Accepter cette transaction ?",
        # Accueil, captcha
        "welcome": "🔒 <b>{name}</b> — paiement sécurisé entre acheteur et vendeur\n\n"
                   "🆔 Ton ID : <code>{uid}</code>\n💰 Solde : <b>{bal}</b>\n\n"
                   "<b>Comment ça marche :</b>\n"
                   "1. Crée une transaction avec le @ de l'autre personne\n"
                   "2. Elle accepte, puis l'acheteur paie : l'argent est <b>bloqué</b>\n"
                   "3. Le vendeur livre\n"
                   "4. L'acheteur confirme → le vendeur reçoit l'argent\n"
                   "En cas de problème, un litige est tranché par l'admin.{fee}\n\n"
                   "Utilise les boutons en bas 👇 (🌐 Langue / Language)",
        "fee_line": " Commission : {p} % (payée par le vendeur).",
        "links": "Liens utiles :", "l_support": "🆘 Support", "l_chat": "💬 Chat", "l_news": "📰 Actualités",
        "captcha": "🤖 Vérification : choisis le nombre affiché sur l'image",
        "cap_restart": "Tape /start pour recommencer", "cap_wrong": "❌ Mauvais nombre, réessaie",
        "cap_ok": "✅ Vérifié !",
        "cancelled_op": "Opération annulée.",
        "use_menu": "Utilise les boutons du menu 👇",
        # Solde
        "bal_title": "💰 <b>Ton solde : {amt}</b>",
        "bal_held": "🔒 Bloqué en escrow (tes achats en cours) : {amt}",
        "bal_recharge": "\n<b>Recharger :</b>",
        "bal_recharge_default": "Envoie tes USDT ou ton ticket Transcash à l'administrateur, avec la preuve de "
                                "paiement. Il rechargera ton solde.",
        "bal_id": "Donne-lui ton ID : <code>{uid}</code>",
        "bal_last": "\n<b>Dernières opérations :</b>",
        # Liste des transactions
        "deals_none": "📋 Tu n'as encore aucune transaction.\nAppuie sur « 🤝 Nouvelle transaction » pour commencer.",
        "deals_title": "📋 <b>Tes transactions</b> (les plus récentes en haut) :",
        "buy": "achat", "sell": "vente",
        # Création
        "nd_start": "🤝 <b>Nouvelle transaction</b>\n\nTu es l'acheteur ou le vendeur ?",
        "nd_role": "Tu es <b>{role}</b>.\n\n👤 Envoie le @ {who} (ex. <code>@pseudo</code>).\n"
                   "⚠️ Cette personne doit avoir démarré ce bot.",
        "of_seller": "du vendeur", "of_buyer": "de l'acheteur",
        "nd_bad_user": "Envoie le @ de l'autre personne, par exemple <code>@pseudo</code>.",
        "nd_title": "📦 Quel est l'objet de la transaction ?\n(ex. « Compte Netflix 1 an », « Logo », « iPhone 13 »)",
        "nd_title_short": "Décris l'objet en quelques mots.",
        "nd_amount": "💰 Quel est le montant (en {cur}) ?",
        "nd_bad_amount": "Envoie un montant valide, par exemple <code>50</code> ou <code>12.5</code>.",
        "nd_recap": "🧾 <b>Récapitulatif</b>\n\nTu es : <b>{role}</b>\n{otherrole} : @{cp}\nObjet : {title}\n"
                    "Montant : <b>{amt}</b>",
        "nd_recap_fee": "\nCommission {p} % (vendeur) : {fee}",
        "nd_pick_role": "Choisis d'abord « J'achète » ou « Je vends » avec les boutons ci-dessus.",
        "nd_cancelled": "Création annulée.", "toast_cancelled": "Annulé",
        "nd_expired": "Cette création a expiré, recommence.",
        "nd_created": "✅ Transaction créée, l'autre personne a été prévenue.\n\n",
        # Retrait
        "wd_low": "💸 Ton solde est de {bal}. Le retrait minimum est de {min}.",
        "wd_start": "💸 <b>Retrait</b>\nSolde disponible : <b>{bal}</b>\n\nCombien veux-tu retirer ? "
                    "(minimum {min})\nEnvoie le montant, ou /annuler.",
        "wd_bad_amount": "Envoie un montant valide, par exemple <code>50</code>.",
        "wd_method": "Retrait de <b>{amt}</b>. Par quel moyen ?",
        "wd_addr_short": "Envoie ton adresse de réception complète.",
        "wd_confirm": "💸 <b>Confirme ton retrait</b>\n\nMontant : <b>{amt}</b>\nMoyen : {method}\n"
                      "Adresse : <code>{addr}</code>\n\n⚠️ Vérifie bien l'adresse : un envoi à une mauvaise adresse est perdu.",
        "wd_cancelled": "Retrait annulé.",
        "wd_addr": "Moyen : <b>{method}</b>\n\n📨 Envoie ton adresse de réception.",
        "wd_sent": "✅ Demande de retrait #{wid} envoyée à l'administrateur.\n"
                   "Le montant est réservé sur ton solde ; tu seras prévenu dès l'envoi.",
        "wd_expired": "Ce retrait a expiré, recommence.",
        # Litige
        "dp_ask": "⚖️ <b>Litige sur la transaction #{did}</b>\n\nExplique le problème en un message "
                  "(l'argent reste bloqué et l'admin décidera). Ou /annuler.",
        "dp_opened": "⚖️ Litige ouvert. L'administrateur a été prévenu.\n\n",
        "deal_nf": "Transaction introuvable",
        # Aide
        "help": "❓ <b>Aide</b>\n\n"
                "• <b>Nouvelle transaction</b> : tu choisis si tu achètes ou vends, tu donnes le @ de l'autre "
                "personne, l'objet et le montant. L'autre personne doit avoir démarré ce bot.\n"
                "• L'acheteur paie avec son <b>solde</b> : l'argent est bloqué, personne ne peut le toucher.\n"
                "• Le vendeur livre, l'acheteur confirme → le vendeur est payé.\n"
                "• Problème ? « Ouvrir un litige » : l'admin décide.\n"
                "• <b>Mon solde</b> : voir ton solde et comment recharger.\n"
                "• <b>Retirer</b> : demander l'envoi de ton argent (USDT).\n"
                "• <b>👥 Parrainage</b> : ton lien pour inviter tes contacts et gagner un bonus.\n"
                "• <b>🌐 Langue</b> : changer de langue (8 langues).\n\n"
                "Commandes : /start (menu), /annuler (arrêter une saisie), /langue",
        # Administration
        "adm": "⚙️ <b>Administration</b>\n\n👥 Utilisateurs : {users}\n"
               "🔒 Bloqué en escrow : {held} ({heldn} transaction(s))\n"
               "✅ Escrows terminés : {done} · commissions : {fees}\n"
               "💰 Total des soldes clients : {total}\n"
               "⚖️ Litiges ouverts : {disp}\n💸 Retraits à payer : {wdn} ({wds})\n👥 Filleuls récompensés : {refs}\n\n"
               "Recharger un client : bouton ci-dessous, ou <code>/credit @pseudo montant</code>",
        "adm_credit_ask": "➕ <b>Recharger un client</b>\nEnvoie : <code>@pseudo montant</code> "
                          "(ex. <code>@jean 50</code>) ou <code>ID montant</code>. /annuler pour arrêter.",
        "adm_credit_fmt": "Format : <code>@pseudo montant</code> (ex. <code>@jean 50</code>), ou /annuler.",
        "adm_credited": "✅ {name} rechargé de <b>{amt}</b>. Nouveau solde : <b>{new}</b>",
        "credit_usage": "Usage : <code>/credit @pseudo montant</code>",
        "adm_no_disputes": "Aucun litige 👍", "adm_no_active": "Aucune transaction en cours.",
        "adm_disputes_t": "⚖️ Litiges à trancher :", "adm_active_t": "🔒 Transactions en cours :",
        "adm_res_seller_q": "#{did} : verser l'argent bloqué au <b>vendeur</b> ?",
        "adm_res_buyer_q": "#{did} : <b>rembourser l'acheteur</b> ?",
        "adm_res_ok": "✅ Décision appliquée",
        "adm_no_wd": "Aucun retrait en attente.",
        "adm_wd_item": "💸 <b>Retrait #{wid}</b>\n{who} : <b>{amt}</b>\nMoyen : {method}\nAdresse : <code>{addr}</code>",
        "adm_wd_paid_q": "Retrait #{wid} : confirmer que tu as <b>envoyé le paiement</b> ?",
        "adm_wd_refuse_q": "Retrait #{wid} : <b>refuser</b> et recréditer le client ?",
        "adm_wd_toast": "✅ Fait",
        "adm_wd_paid": "Retrait #{wid} : marqué comme payé ✅",
        "adm_wd_refused": "Retrait #{wid} : refusé, client recrédité ❌",
        # Profil du bot dans Telegram
        "cmd_start": "Menu principal", "cmd_cancel": "Annuler la saisie en cours",
        "cmd_help": "Comment ça marche", "cmd_lang": "Changer de langue",
        "short_desc": "Paiement sécurisé entre acheteur et vendeur : l'argent reste bloqué jusqu'à la livraison.",
        "desc": "🔒 {name} — l'intermédiaire de confiance pour tes achats et ventes sur Telegram.\n\n"
                "1. Crée une transaction avec le @ de l'autre personne\n"
                "2. L'acheteur paie : l'argent est bloqué\n"
                "3. Le vendeur livre\n"
                "4. L'acheteur confirme → le vendeur est payé\n\n"
                "En cas de problème, l'admin tranche. Appuie sur DÉMARRER.",
    },
    "en": {
        "b_new": "🤝 New deal", "b_list": "📋 My deals", "b_bal": "💰 My balance",
        "b_wd": "💸 Withdraw", "b_help": "❓ Help", "b_lang": "🌐 Language", "b_admin": "⚙️ Admin",
        "b_ref": "👥 Referral",
        "ref": "👥 <b>Referral program</b>\n\nInvite your contacts with your personal link:\n<code>{link}</code>\n\n"
               "🎁 You earn <b>{bonus}</b> on your balance for each referred user who completes their first escrow "
               "deal of at least {min}.\n\n👥 Referred users: <b>{n}</b>\n✅ Rewarded referrals: <b>{paid}</b>\n"
               "💰 Referral earnings: <b>{earned}</b>",
        "ref_share": "🔒 {name}: buy and sell safely on Telegram, the money stays locked until delivery.",
        "k_share": "📤 Share my link",
        "n_ref_joined": "👥 New referral: {who} joined the bot with your link.\n🎁 You'll receive {amt} as soon as they "
                        "complete their first deal of at least {min}.",
        "n_ref_reward": "🎁 Referral bonus: <b>+{amt}</b> on your balance, thanks to {who} who completed their first deal.",
        "tx_parrainage": "Referral bonus",
        "k_bc": "📢 Message everyone",
        "bc_ask": "📢 <b>Message all users</b>\n\nNow send the message to broadcast: text, photo (with caption), "
                  "video or file. It will be sent as is.\n/cancel to stop.",
        "bc_confirm": "👆 This message will be sent to <b>{n}</b> user(s). Send it?",
        "k_bc_send": "✅ Send to {n} user(s)",
        "bc_started": "📢 Sending to {n} user(s)… You'll get a summary at the end.",
        "bc_done": "📢 <b>Broadcast finished</b>\n✅ Delivered: {ok}\n🚫 Not delivered (bot blocked or account deleted): {fail}",
        "bc_cancelled": "Broadcast cancelled.",
        "bc_expired": "This broadcast has expired, start again.",
        "lang_ask": "🌐 Choose your language / Choisis ta langue",
        "lang_set": "✅ Language: English",
        "role_acheteur": "buyer", "role_vendeur": "seller",
        "Role_acheteur": "Buyer", "Role_vendeur": "Seller",
        "st_attente_acceptation": "Waiting for acceptance", "st_attente_paiement": "Waiting for payment",
        "st_paye": "Paid — funds locked", "st_livre": "Delivered — waiting for confirmation",
        "st_litige": "Dispute open", "st_termine": "Completed", "st_rembourse": "Refunded", "st_annule": "Cancelled",
        "tx_escrow_bloque": "Escrow payment", "tx_escrow_recu": "Escrow received",
        "tx_escrow_rembourse": "Escrow refund", "tx_retrait": "Withdrawal", "tx_credit": "Top-up",
        "tx_retrait_refuse": "Withdrawal refused, credited back", "tx_bonus": "Sign-up bonus",
        "btn_view": "🔎 View deal #{did}",
        "n_new_deal": "🤝 <b>New escrow deal #{did}</b>\n\n{who} offers you: <b>{title}</b>\n"
                      "💰 Amount: <b>{amt}</b>\nYou are the <b>{role}</b>.\n\nOpen the deal to accept or decline.",
        "n_accepted": "✅ {who} accepted deal {tag}.",
        "n_accepted_pay": "✅ {who} accepted deal {tag}.\n💳 You can now pay {amt}.",
        "n_cancelled": "❌ {who} cancelled deal {tag}.",
        "n_paid": "🔒 {who} paid <b>{amt}</b> for {tag}.\nThe funds are locked in escrow. "
                  "Deliver now, then tap “📦 I delivered”.",
        "n_delivered": "📦 {who} says {tag} has been delivered.\nCheck it, then confirm receipt "
                       "(or open a dispute if something is wrong).",
        "n_confirmed": "💰 {who} confirmed receipt of {tag}.\n<b>+{net}</b> added to your balance.",
        "n_refunded": "↩️ {who} cancelled {tag}: <b>{amt}</b> refunded to your balance.",
        "n_dispute": "⚖️ {who} opened a dispute on {tag}.\nReason: {reason}\nThe administrator will decide.",
        "n_dispute_admin": "⚖️ <b>DISPUTE</b> on {tag}\nOpened by {who}\nBuyer: {buyer} · Seller: {seller}\n"
                           "Locked amount: <b>{amt}</b>\nReason: {reason}",
        "n_res_win_seller": "⚖️ Admin decision on {tag}: in your favour. <b>+{amt}</b>.",
        "n_res_lose_buyer": "⚖️ Admin decision on {tag}: the funds were paid to the seller.",
        "n_res_win_buyer": "⚖️ Admin decision on {tag}: in your favour. <b>{amt}</b> refunded.",
        "n_res_lose_seller": "⚖️ Admin decision on {tag}: the buyer was refunded.",
        "n_wd_admin": "💸 <b>Withdrawal request #{wid}</b>\n{who}: <b>{amt}</b>\nMethod: {method}\n"
                      "Address: <code>{addr}</code>\n\nTo process: ⚙️ Admin → 💸 Withdrawals.",
        "n_wd_paid": "✅ Your withdrawal #{wid} of <b>{amt}</b> has been sent ({method}).",
        "n_wd_refused": "❌ Your withdrawal #{wid} was refused. <b>{amt}</b> credited back to your balance.",
        "n_credited": "💰 Your balance was topped up with <b>{amt}</b>.\nNew balance: <b>{new}</b>",
        "e_role": "Invalid role.",
        "e_not_started": "{user} hasn't started this bot yet. Ask them to open the bot and type /start, then try again.",
        "e_self": "You can't make a deal with yourself.",
        "e_not_found": "Deal not found.",
        "e_impossible": "This action isn't possible at this stage.",
        "e_already_paid": "Payment is already made: use “Refund” (seller) or open a dispute.",
        "e_insufficient": "Insufficient balance: you are missing {missing}. Top up your balance (💰 My balance).",
        "e_unknown": "Unknown action.",
        "e_no_held": "This deal has no locked funds.",
        "e_wd_min": "Minimum withdrawal: {min}.",
        "e_wd_bal": "Insufficient balance (you have {bal}).",
        "e_wd_done": "Withdrawal already processed or not found.",
        "e_credit_nf": "{target} not found: they must first type /start in the bot.",
        "no_reason": "Not specified",
        "c_title": "🤝 <b>Deal #{did}</b>",
        "c_amount": "💰 Amount: <b>{amt}</b>",
        "c_buyer": "🛒 Buyer: {u}", "c_seller": "🏷 Seller: {u}",
        "c_fee": "Fee {p}%: {fee} → the seller receives {net}",
        "c_state": "Status: {ico} <b>{label}</b>",
        "h_wait_accept": "⏳ Waiting for {other} to accept.",
        "h_check": "Check the terms carefully before accepting.",
        "h_pay": "💳 Pay {amt} from your balance: the funds will be locked and the seller only gets them "
                 "after you confirm.",
        "h_wait_pay": "⏳ Waiting for payment from {other}. Don't deliver anything before the funds are locked.",
        "h_seller_paid": "🔒 The funds are locked. Deliver now, then tap “I delivered”.",
        "h_seller_delivered": "📦 Delivery reported. Waiting for {other} to confirm.",
        "h_buyer_delivered": "📦 The seller says it's delivered. Check carefully before confirming: the funds will be paid to them.",
        "h_buyer_paid": "🔒 Your money is safely locked. Only confirm once you have received everything.",
        "h_dispute": "⚖️ The administrator will decide.\nReason: {reason}",
        "h_admin_reason": "Dispute reason: {reason}",
        "k_cancel": "❌ Cancel", "k_accept": "✅ Accept", "k_refuse": "❌ Decline", "k_pay": "🔒 Pay {amt}",
        "k_delivered": "📦 I delivered", "k_refund": "↩️ Refund the buyer", "k_dispute_s": "⚖️ Dispute",
        "k_confirm": "✅ Received — release the funds", "k_dispute": "⚖️ Open a dispute",
        "k_pay_seller": "💰 Pay the seller", "k_refresh": "🔄 Refresh", "k_yes_confirm": "✅ Yes, confirm",
        "k_back": "↩️ Back", "k_yes": "✅ Yes", "k_no": "↩️ No", "k_cancel_plain": "Cancel",
        "k_buy": "🛒 I'm buying", "k_sell": "📦 I'm selling", "k_create": "✅ Create the deal",
        "k_wd_confirm": "✅ Confirm withdrawal", "k_paid": "✅ Paid", "k_disputes": "⚖️ Disputes ({n})",
        "k_wds": "💸 Withdrawals ({n})", "k_active": "🔒 Active", "k_credit": "➕ Top up a client",
        "k_other_method": "Other",
        "cf_pay": "Pay {amt}? The money will be taken from your balance and locked until you confirm.",
        "cf_confirm": "Confirm receipt? The funds will be paid to the seller. This is final.",
        "cf_refund": "Refund the buyer and cancel the deal?",
        "cf_cancel": "Cancel this deal?",
        "cf_delivered": "Confirm that you delivered?",
        "cf_accept": "Accept this deal?",
        "welcome": "🔒 <b>{name}</b> — secure payments between buyer and seller\n\n"
                   "🆔 Your ID: <code>{uid}</code>\n💰 Balance: <b>{bal}</b>\n\n"
                   "<b>How it works:</b>\n"
                   "1. Create a deal with the other person's @\n"
                   "2. They accept, then the buyer pays: the money is <b>locked</b>\n"
                   "3. The seller delivers\n"
                   "4. The buyer confirms → the seller gets paid\n"
                   "If there is a problem, the admin settles the dispute.{fee}\n\n"
                   "Use the buttons below 👇 (🌐 Language / Langue)",
        "fee_line": " Fee: {p}% (paid by the seller).",
        "links": "Useful links:", "l_support": "🆘 Support", "l_chat": "💬 Chat", "l_news": "📰 News",
        "captcha": "🤖 Verification: pick the number shown in the image",
        "cap_restart": "Type /start to try again", "cap_wrong": "❌ Wrong number, try again",
        "cap_ok": "✅ Verified!",
        "cancelled_op": "Cancelled.",
        "use_menu": "Use the menu buttons 👇",
        "bal_title": "💰 <b>Your balance: {amt}</b>",
        "bal_held": "🔒 Locked in escrow (your ongoing purchases): {amt}",
        "bal_recharge": "\n<b>Top up:</b>",
        "bal_recharge_default": "Send your USDT or Transcash ticket to the administrator with proof of payment. "
                                "They will top up your balance.",
        "bal_id": "Give them your ID: <code>{uid}</code>",
        "bal_last": "\n<b>Recent activity:</b>",
        "deals_none": "📋 You don't have any deals yet.\nTap “🤝 New deal” to get started.",
        "deals_title": "📋 <b>Your deals</b> (most recent first):",
        "buy": "buying", "sell": "selling",
        "nd_start": "🤝 <b>New deal</b>\n\nAre you the buyer or the seller?",
        "nd_role": "You are the <b>{role}</b>.\n\n👤 Send the {who}'s @ (e.g. <code>@username</code>).\n"
                   "⚠️ This person must have started this bot.",
        "of_seller": "seller", "of_buyer": "buyer",
        "nd_bad_user": "Send the other person's @, for example <code>@username</code>.",
        "nd_title": "📦 What is the deal for?\n(e.g. “Netflix account 1 year”, “Logo”, “iPhone 13”)",
        "nd_title_short": "Describe the item in a few words.",
        "nd_amount": "💰 What is the amount (in {cur})?",
        "nd_bad_amount": "Send a valid amount, for example <code>50</code> or <code>12.5</code>.",
        "nd_recap": "🧾 <b>Summary</b>\n\nYou are: <b>{role}</b>\n{otherrole}: @{cp}\nItem: {title}\n"
                    "Amount: <b>{amt}</b>",
        "nd_recap_fee": "\nFee {p}% (seller): {fee}",
        "nd_pick_role": "First choose “I'm buying” or “I'm selling” with the buttons above.",
        "nd_cancelled": "Deal creation cancelled.", "toast_cancelled": "Cancelled",
        "nd_expired": "This deal creation has expired, start again.",
        "nd_created": "✅ Deal created, the other person has been notified.\n\n",
        "wd_low": "💸 Your balance is {bal}. The minimum withdrawal is {min}.",
        "wd_start": "💸 <b>Withdrawal</b>\nAvailable balance: <b>{bal}</b>\n\nHow much do you want to withdraw? "
                    "(minimum {min})\nSend the amount, or /cancel.",
        "wd_bad_amount": "Send a valid amount, for example <code>50</code>.",
        "wd_method": "Withdrawal of <b>{amt}</b>. Which method?",
        "wd_addr_short": "Send your full receiving address.",
        "wd_confirm": "💸 <b>Confirm your withdrawal</b>\n\nAmount: <b>{amt}</b>\nMethod: {method}\n"
                      "Address: <code>{addr}</code>\n\n⚠️ Double-check the address: funds sent to a wrong address are lost.",
        "wd_cancelled": "Withdrawal cancelled.",
        "wd_addr": "Method: <b>{method}</b>\n\n📨 Send your receiving address.",
        "wd_sent": "✅ Withdrawal request #{wid} sent to the administrator.\n"
                   "The amount is reserved from your balance; you'll be notified once it's sent.",
        "wd_expired": "This withdrawal has expired, start again.",
        "dp_ask": "⚖️ <b>Dispute on deal #{did}</b>\n\nExplain the problem in one message "
                  "(the funds stay locked and the admin will decide). Or /cancel.",
        "dp_opened": "⚖️ Dispute opened. The administrator has been notified.\n\n",
        "deal_nf": "Deal not found",
        "help": "❓ <b>Help</b>\n\n"
                "• <b>New deal</b>: choose whether you're buying or selling, give the other person's @, "
                "the item and the amount. The other person must have started this bot.\n"
                "• The buyer pays from their <b>balance</b>: the money is locked, nobody can touch it.\n"
                "• The seller delivers, the buyer confirms → the seller gets paid.\n"
                "• A problem? “Open a dispute”: the admin decides.\n"
                "• <b>My balance</b>: see your balance and how to top up.\n"
                "• <b>Withdraw</b>: request your money to be sent (USDT).\n"
                "• <b>👥 Referral</b>: your link to invite contacts and earn a bonus.\n"
                "• <b>🌐 Language</b>: change language (8 languages).\n\n"
                "Commands: /start (menu), /cancel (stop an entry), /language",
        "adm": "⚙️ <b>Administration</b>\n\n👥 Users: {users}\n"
               "🔒 Locked in escrow: {held} ({heldn} deal(s))\n"
               "✅ Completed escrows: {done} · fees: {fees}\n"
               "💰 Total client balances: {total}\n"
               "⚖️ Open disputes: {disp}\n💸 Withdrawals to pay: {wdn} ({wds})\n👥 Rewarded referrals: {refs}\n\n"
               "Top up a client: button below, or <code>/credit @username amount</code>",
        "adm_credit_ask": "➕ <b>Top up a client</b>\nSend: <code>@username amount</code> "
                          "(e.g. <code>@john 50</code>) or <code>ID amount</code>. /cancel to stop.",
        "adm_credit_fmt": "Format: <code>@username amount</code> (e.g. <code>@john 50</code>), or /cancel.",
        "adm_credited": "✅ {name} topped up with <b>{amt}</b>. New balance: <b>{new}</b>",
        "credit_usage": "Usage: <code>/credit @username amount</code>",
        "adm_no_disputes": "No disputes 👍", "adm_no_active": "No active deals.",
        "adm_disputes_t": "⚖️ Disputes to settle:", "adm_active_t": "🔒 Active deals:",
        "adm_res_seller_q": "#{did}: pay the locked funds to the <b>seller</b>?",
        "adm_res_buyer_q": "#{did}: <b>refund the buyer</b>?",
        "adm_res_ok": "✅ Decision applied",
        "adm_no_wd": "No pending withdrawals.",
        "adm_wd_item": "💸 <b>Withdrawal #{wid}</b>\n{who}: <b>{amt}</b>\nMethod: {method}\nAddress: <code>{addr}</code>",
        "adm_wd_paid_q": "Withdrawal #{wid}: confirm that you <b>sent the payment</b>?",
        "adm_wd_refuse_q": "Withdrawal #{wid}: <b>refuse</b> and credit the client back?",
        "adm_wd_toast": "✅ Done",
        "adm_wd_paid": "Withdrawal #{wid}: marked as paid ✅",
        "adm_wd_refused": "Withdrawal #{wid}: refused, client credited back ❌",
        "cmd_start": "Main menu", "cmd_cancel": "Cancel the current entry",
        "cmd_help": "How it works", "cmd_lang": "Change language",
        "short_desc": "Secure payments between buyer and seller: funds stay locked until delivery.",
        "desc": "🔒 {name} — your trusted middleman for buying and selling on Telegram.\n\n"
                "1. Create a deal with the other person's @\n"
                "2. The buyer pays: the money is locked\n"
                "3. The seller delivers\n"
                "4. The buyer confirms → the seller gets paid\n\n"
                "If there's a problem, the admin decides. Tap START.",
    },
}

LANGS = ("fr", "en")


class K:
    """Paramètre à traduire dans la langue du destinataire (ex. K('role_vendeur'))."""
    def __init__(self, key):
        self.key = key


def tr(lang, key, **kw):
    table = T.get(lang) or T["en"]
    # Texte manquant dans une langue : français pour le français, sinon anglais
    s = table.get(key) or (T["fr"] if lang == "fr" else T["en"]).get(key) or T["fr"].get(key) or key
    if kw:
        s = s.format(**{k: (tr(lang, v.key) if isinstance(v, K) else v) for k, v in kw.items()})
    return s


# ─── Langues supplémentaires (espagnol, portugais, russe, arabe, turc, chinois) ───
from i18n_more import MORE, LANG_LABELS  # noqa: E402
T.update(MORE)
LANGS = tuple(LANG_LABELS)
