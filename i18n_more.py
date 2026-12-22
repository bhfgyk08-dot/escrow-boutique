"""Traductions supplémentaires : espagnol, portugais, russe, arabe, turc, chinois.
Les textes réservés à l'administrateur restent en anglais (repli automatique)."""

MORE = {
    # ───────────────────────────── Español ─────────────────────────────
    "es": {
        "b_new": "🤝 Nueva operación", "b_list": "📋 Mis operaciones", "b_bal": "💰 Mi saldo", "b_wd": "💸 Retirar",
        "b_help": "❓ Ayuda", "b_lang": "🌐 Idioma", "b_ref": "👥 Referidos",
        "ref": "👥 <b>Programa de referidos</b>\n\nInvita a tus contactos con tu enlace personal:\n<code>{link}</code>\n\n"
               "🎁 Ganas <b>{bonus}</b> en tu saldo por cada referido que complete su primera operación escrow "
               "de al menos {min}.\n\n👥 Referidos registrados: <b>{n}</b>\n✅ Referidos recompensados: <b>{paid}</b>\n"
               "💰 Ganancias por referidos: <b>{earned}</b>",
        "ref_share": "🔒 {name}: compra y vende con seguridad en Telegram, el dinero queda bloqueado hasta la entrega.",
        "k_share": "📤 Compartir mi enlace",
        "n_ref_joined": "👥 Nuevo referido: {who} se unió al bot con tu enlace.\n🎁 Recibirás {amt} en cuanto complete "
                        "su primera operación de al menos {min}.",
        "n_ref_reward": "🎁 Bono de referido: <b>+{amt}</b> en tu saldo, gracias a {who} que completó su primera operación.",
        "tx_parrainage": "Bono de referido",
        "lang_ask": "🌐 Elige tu idioma / Choose your language",
        "lang_set": "✅ Idioma: Español",
        "role_acheteur": "comprador", "role_vendeur": "vendedor", "Role_acheteur": "Comprador", "Role_vendeur": "Vendedor",
        "st_attente_acceptation": "Esperando aceptación", "st_attente_paiement": "Esperando el pago",
        "st_paye": "Pagado — fondos bloqueados", "st_livre": "Entregado — esperando confirmación",
        "st_litige": "Disputa abierta", "st_termine": "Completada", "st_rembourse": "Reembolsada", "st_annule": "Cancelada",
        "tx_escrow_bloque": "Pago escrow", "tx_escrow_recu": "Escrow recibido", "tx_escrow_rembourse": "Reembolso escrow",
        "tx_retrait": "Retiro", "tx_credit": "Recarga", "tx_retrait_refuse": "Retiro rechazado, saldo devuelto",
        "tx_bonus": "Bono de registro",
        "btn_view": "🔎 Ver operación #{did}",
        "n_new_deal": "🤝 <b>Nueva operación escrow #{did}</b>\n\n{who} te propone: <b>{title}</b>\n"
                      "💰 Importe: <b>{amt}</b>\nEres el <b>{role}</b>.\n\nAbre la operación para aceptarla o rechazarla.",
        "n_accepted": "✅ {who} aceptó la operación {tag}.",
        "n_accepted_pay": "✅ {who} aceptó la operación {tag}.\n💳 Ya puedes pagar {amt}.",
        "n_cancelled": "❌ {who} canceló la operación {tag}.",
        "n_paid": "🔒 {who} pagó <b>{amt}</b> por {tag}.\nLos fondos están bloqueados en escrow. "
                  "Entrega ahora y luego pulsa «📦 Ya entregué».",
        "n_delivered": "📦 {who} indica que entregó {tag}.\nRevísalo y confirma la recepción "
                       "(o abre una disputa si hay un problema).",
        "n_confirmed": "💰 {who} confirmó la recepción de {tag}.\n<b>+{net}</b> añadidos a tu saldo.",
        "n_refunded": "↩️ {who} canceló {tag}: <b>{amt}</b> reembolsados a tu saldo.",
        "n_dispute": "⚖️ {who} abrió una disputa sobre {tag}.\nMotivo: {reason}\nEl administrador decidirá.",
        "n_res_win_seller": "⚖️ Decisión del admin sobre {tag}: a tu favor. <b>+{amt}</b>.",
        "n_res_lose_buyer": "⚖️ Decisión del admin sobre {tag}: los fondos se pagaron al vendedor.",
        "n_res_win_buyer": "⚖️ Decisión del admin sobre {tag}: a tu favor. <b>{amt}</b> reembolsados.",
        "n_res_lose_seller": "⚖️ Decisión del admin sobre {tag}: se reembolsó al comprador.",
        "n_wd_paid": "✅ Tu retiro #{wid} de <b>{amt}</b> ha sido enviado ({method}).",
        "n_wd_refused": "❌ Tu retiro #{wid} fue rechazado. <b>{amt}</b> devueltos a tu saldo.",
        "n_credited": "💰 Tu saldo se recargó con <b>{amt}</b>.\nNuevo saldo: <b>{new}</b>",
        "e_role": "Rol no válido.",
        "e_not_started": "{user} todavía no ha iniciado este bot. Pídele que abra el bot y escriba /start, y vuelve a intentarlo.",
        "e_self": "No puedes hacer una operación contigo mismo.",
        "e_not_found": "Operación no encontrada.",
        "e_impossible": "Esta acción no es posible en esta etapa.",
        "e_already_paid": "El pago ya está hecho: usa «Reembolsar» (vendedor) o abre una disputa.",
        "e_insufficient": "Saldo insuficiente: te faltan {missing}. Recarga tu saldo (💰 Mi saldo).",
        "e_unknown": "Acción desconocida.",
        "e_no_held": "Esta operación no tiene fondos bloqueados.",
        "e_wd_min": "Retiro mínimo: {min}.",
        "e_wd_bal": "Saldo insuficiente (tienes {bal}).",
        "no_reason": "Sin especificar",
        "c_title": "🤝 <b>Operación #{did}</b>", "c_amount": "💰 Importe: <b>{amt}</b>",
        "c_buyer": "🛒 Comprador: {u}", "c_seller": "🏷 Vendedor: {u}",
        "c_fee": "Comisión {p} %: {fee} → el vendedor recibe {net}",
        "c_state": "Estado: {ico} <b>{label}</b>",
        "h_wait_accept": "⏳ Esperando a que {other} acepte.",
        "h_check": "Revisa bien las condiciones antes de aceptar.",
        "h_pay": "💳 Paga {amt} con tu saldo: los fondos quedarán bloqueados y el vendedor solo los recibirá "
                 "cuando tú confirmes.",
        "h_wait_pay": "⏳ Esperando el pago de {other}. No entregues nada antes de que los fondos estén bloqueados.",
        "h_seller_paid": "🔒 Los fondos están bloqueados. Entrega ahora y luego pulsa «Ya entregué».",
        "h_seller_delivered": "📦 Entrega indicada. Esperando la confirmación de {other}.",
        "h_buyer_delivered": "📦 El vendedor dice que entregó. Revisa bien antes de confirmar: los fondos se le pagarán.",
        "h_buyer_paid": "🔒 Tu dinero está bloqueado de forma segura. Confirma solo cuando lo hayas recibido todo.",
        "h_dispute": "⚖️ El administrador decidirá.\nMotivo: {reason}",
        "k_cancel": "❌ Cancelar", "k_accept": "✅ Aceptar", "k_refuse": "❌ Rechazar", "k_pay": "🔒 Pagar {amt}",
        "k_delivered": "📦 Ya entregué", "k_refund": "↩️ Reembolsar al comprador", "k_dispute_s": "⚖️ Disputa",
        "k_confirm": "✅ Recibido — liberar los fondos", "k_dispute": "⚖️ Abrir una disputa", "k_refresh": "🔄 Actualizar",
        "k_yes_confirm": "✅ Sí, confirmar", "k_back": "↩️ Volver", "k_yes": "✅ Sí", "k_no": "↩️ No",
        "k_cancel_plain": "Cancelar", "k_buy": "🛒 Compro", "k_sell": "📦 Vendo", "k_create": "✅ Crear la operación",
        "k_wd_confirm": "✅ Confirmar el retiro", "k_other_method": "Otro",
        "cf_pay": "¿Pagar {amt}? El dinero se descontará de tu saldo y quedará bloqueado hasta que confirmes.",
        "cf_confirm": "¿Confirmar la recepción? Los fondos se pagarán al vendedor. Es definitivo.",
        "cf_refund": "¿Reembolsar al comprador y cancelar la operación?",
        "cf_cancel": "¿Cancelar esta operación?", "cf_delivered": "¿Confirmas que entregaste?",
        "cf_accept": "¿Aceptar esta operación?",
        "welcome": "🔒 <b>{name}</b> — pagos seguros entre comprador y vendedor\n\n"
                   "🆔 Tu ID: <code>{uid}</code>\n💰 Saldo: <b>{bal}</b>\n\n<b>Cómo funciona:</b>\n"
                   "1. Crea una operación con el @ de la otra persona\n"
                   "2. Ella acepta y luego el comprador paga: el dinero queda <b>bloqueado</b>\n"
                   "3. El vendedor entrega\n4. El comprador confirma → el vendedor recibe el dinero\n"
                   "Si hay un problema, el admin resuelve la disputa.{fee}\n\n"
                   "Usa los botones de abajo 👇 (🌐 Idioma / Language)",
        "fee_line": " Comisión: {p} % (la paga el vendedor).",
        "links": "Enlaces útiles:", "l_support": "🆘 Soporte", "l_chat": "💬 Chat", "l_news": "📰 Noticias",
        "captcha": "🤖 Verificación: elige el número que aparece en la imagen",
        "cap_restart": "Escribe /start para empezar de nuevo", "cap_wrong": "❌ Número incorrecto, inténtalo de nuevo",
        "cap_ok": "✅ ¡Verificado!", "cancelled_op": "Operación cancelada.", "use_menu": "Usa los botones del menú 👇",
        "bal_title": "💰 <b>Tu saldo: {amt}</b>",
        "bal_held": "🔒 Bloqueado en escrow (tus compras en curso): {amt}",
        "bal_recharge": "\n<b>Recargar:</b>",
        "bal_recharge_default": "Envía tus USDT o tu ticket Transcash al administrador con el comprobante de pago. "
                                "Él recargará tu saldo.",
        "bal_id": "Dale tu ID: <code>{uid}</code>", "bal_last": "\n<b>Últimos movimientos:</b>",
        "deals_none": "📋 Aún no tienes operaciones.\nPulsa «🤝 Nueva operación» para empezar.",
        "deals_title": "📋 <b>Tus operaciones</b> (las más recientes arriba):",
        "buy": "compra", "sell": "venta",
        "nd_start": "🤝 <b>Nueva operación</b>\n\n¿Eres el comprador o el vendedor?",
        "nd_role": "Eres el <b>{role}</b>.\n\n👤 Envía el @ {who} (ej. <code>@usuario</code>).\n"
                   "⚠️ Esta persona debe haber iniciado este bot.",
        "of_seller": "del vendedor", "of_buyer": "del comprador",
        "nd_bad_user": "Envía el @ de la otra persona, por ejemplo <code>@usuario</code>.",
        "nd_title": "📦 ¿Qué es lo que se vende?\n(ej. «Cuenta Netflix 1 año», «Logo», «iPhone 13»)",
        "nd_title_short": "Describe el artículo en pocas palabras.",
        "nd_amount": "💰 ¿Cuál es el importe (en {cur})?",
        "nd_bad_amount": "Envía un importe válido, por ejemplo <code>50</code> o <code>12.5</code>.",
        "nd_recap": "🧾 <b>Resumen</b>\n\nEres: <b>{role}</b>\n{otherrole}: @{cp}\nArtículo: {title}\nImporte: <b>{amt}</b>",
        "nd_recap_fee": "\nComisión {p} % (vendedor): {fee}",
        "nd_pick_role": "Primero elige «Compro» o «Vendo» con los botones de arriba.",
        "nd_cancelled": "Creación cancelada.", "toast_cancelled": "Cancelado",
        "nd_expired": "Esta creación ha caducado, empieza de nuevo.",
        "nd_created": "✅ Operación creada, la otra persona ha sido avisada.\n\n",
        "wd_low": "💸 Tu saldo es {bal}. El retiro mínimo es {min}.",
        "wd_start": "💸 <b>Retiro</b>\nSaldo disponible: <b>{bal}</b>\n\n¿Cuánto quieres retirar? (mínimo {min})\n"
                    "Envía el importe, o /cancel.",
        "wd_bad_amount": "Envía un importe válido, por ejemplo <code>50</code>.",
        "wd_method": "Retiro de <b>{amt}</b>. ¿Por qué medio?",
        "wd_addr_short": "Envía tu dirección de recepción completa.",
        "wd_confirm": "💸 <b>Confirma tu retiro</b>\n\nImporte: <b>{amt}</b>\nMedio: {method}\nDirección: <code>{addr}</code>\n\n"
                      "⚠️ Revisa bien la dirección: un envío a una dirección equivocada se pierde.",
        "wd_cancelled": "Retiro cancelado.",
        "wd_addr": "Medio: <b>{method}</b>\n\n📨 Envía tu dirección de recepción.",
        "wd_sent": "✅ Solicitud de retiro #{wid} enviada al administrador.\n"
                   "El importe queda reservado en tu saldo; te avisaremos cuando se envíe.",
        "wd_expired": "Este retiro ha caducado, empieza de nuevo.",
        "dp_ask": "⚖️ <b>Disputa sobre la operación #{did}</b>\n\nExplica el problema en un mensaje "
                  "(los fondos siguen bloqueados y el admin decidirá). O /cancel.",
        "dp_opened": "⚖️ Disputa abierta. El administrador ha sido avisado.\n\n",
        "deal_nf": "Operación no encontrada",
        "help": "❓ <b>Ayuda</b>\n\n"
                "• <b>Nueva operación</b>: eliges si compras o vendes, das el @ de la otra persona, el artículo y "
                "el importe. La otra persona debe haber iniciado este bot.\n"
                "• El comprador paga con su <b>saldo</b>: el dinero queda bloqueado, nadie puede tocarlo.\n"
                "• El vendedor entrega, el comprador confirma → el vendedor cobra.\n"
                "• ¿Un problema? «Abrir una disputa»: el admin decide.\n"
                "• <b>Mi saldo</b>: ver tu saldo y cómo recargar.\n"
                "• <b>Retirar</b>: pedir el envío de tu dinero (USDT).\n"
                "• <b>👥 Referidos</b>: tu enlace para invitar a tus contactos y ganar un bono.\n"
                "• <b>🌐 Idioma</b>: cambiar de idioma (8 idiomas).\n\n"
                "Comandos: /start (menú), /cancel (detener una entrada), /language",
        "cmd_start": "Menú principal", "cmd_cancel": "Cancelar la entrada en curso", "cmd_help": "Cómo funciona",
        "cmd_lang": "Cambiar de idioma",
        "short_desc": "Pagos seguros entre comprador y vendedor: el dinero queda bloqueado hasta la entrega.",
        "desc": "🔒 {name} — tu intermediario de confianza para comprar y vender en Telegram.\n\n"
                "1. Crea una operación con el @ de la otra persona\n2. El comprador paga: el dinero queda bloqueado\n"
                "3. El vendedor entrega\n4. El comprador confirma → el vendedor cobra\n\n"
                "Si hay un problema, el admin decide. Pulsa INICIAR.",
    },

    # ───────────────────────────── Português ─────────────────────────────
    "pt": {
        "b_new": "🤝 Nova transação", "b_list": "📋 Minhas transações", "b_bal": "💰 Meu saldo", "b_wd": "💸 Sacar",
        "b_help": "❓ Ajuda", "b_lang": "🌐 Idioma", "b_ref": "👥 Indicações",
        "ref": "👥 <b>Programa de indicações</b>\n\nConvide seus contatos com seu link pessoal:\n<code>{link}</code>\n\n"
               "🎁 Você ganha <b>{bonus}</b> no saldo para cada indicado que concluir a primeira transação escrow "
               "de pelo menos {min}.\n\n👥 Indicados cadastrados: <b>{n}</b>\n✅ Indicados recompensados: <b>{paid}</b>\n"
               "💰 Ganhos com indicações: <b>{earned}</b>",
        "ref_share": "🔒 {name}: compre e venda com segurança no Telegram, o dinheiro fica bloqueado até a entrega.",
        "k_share": "📤 Compartilhar meu link",
        "n_ref_joined": "👥 Novo indicado: {who} entrou no bot com o seu link.\n🎁 Você receberá {amt} assim que ele "
                        "concluir a primeira transação de pelo menos {min}.",
        "n_ref_reward": "🎁 Bônus de indicação: <b>+{amt}</b> no seu saldo, graças a {who} que concluiu a primeira transação.",
        "tx_parrainage": "Bônus de indicação",
        "lang_ask": "🌐 Escolha seu idioma / Choose your language",
        "lang_set": "✅ Idioma: Português",
        "role_acheteur": "comprador", "role_vendeur": "vendedor", "Role_acheteur": "Comprador", "Role_vendeur": "Vendedor",
        "st_attente_acceptation": "Aguardando aceitação", "st_attente_paiement": "Aguardando pagamento",
        "st_paye": "Pago — valor bloqueado", "st_livre": "Entregue — aguardando confirmação",
        "st_litige": "Disputa aberta", "st_termine": "Concluída", "st_rembourse": "Reembolsada", "st_annule": "Cancelada",
        "tx_escrow_bloque": "Pagamento escrow", "tx_escrow_recu": "Escrow recebido", "tx_escrow_rembourse": "Reembolso escrow",
        "tx_retrait": "Saque", "tx_credit": "Recarga", "tx_retrait_refuse": "Saque recusado, valor devolvido",
        "tx_bonus": "Bônus de cadastro",
        "btn_view": "🔎 Ver transação #{did}",
        "n_new_deal": "🤝 <b>Nova transação escrow #{did}</b>\n\n{who} propõe a você: <b>{title}</b>\n"
                      "💰 Valor: <b>{amt}</b>\nVocê é o <b>{role}</b>.\n\nAbra a transação para aceitar ou recusar.",
        "n_accepted": "✅ {who} aceitou a transação {tag}.",
        "n_accepted_pay": "✅ {who} aceitou a transação {tag}.\n💳 Agora você pode pagar {amt}.",
        "n_cancelled": "❌ {who} cancelou a transação {tag}.",
        "n_paid": "🔒 {who} pagou <b>{amt}</b> por {tag}.\nO valor está bloqueado no escrow. "
                  "Entregue agora e depois toque em «📦 Já entreguei».",
        "n_delivered": "📦 {who} informa que entregou {tag}.\nVerifique e confirme o recebimento "
                       "(ou abra uma disputa se houver problema).",
        "n_confirmed": "💰 {who} confirmou o recebimento de {tag}.\n<b>+{net}</b> no seu saldo.",
        "n_refunded": "↩️ {who} cancelou {tag}: <b>{amt}</b> reembolsados no seu saldo.",
        "n_dispute": "⚖️ {who} abriu uma disputa sobre {tag}.\nMotivo: {reason}\nO administrador vai decidir.",
        "n_res_win_seller": "⚖️ Decisão do admin sobre {tag}: a seu favor. <b>+{amt}</b>.",
        "n_res_lose_buyer": "⚖️ Decisão do admin sobre {tag}: o valor foi pago ao vendedor.",
        "n_res_win_buyer": "⚖️ Decisão do admin sobre {tag}: a seu favor. <b>{amt}</b> reembolsados.",
        "n_res_lose_seller": "⚖️ Decisão do admin sobre {tag}: o comprador foi reembolsado.",
        "n_wd_paid": "✅ Seu saque #{wid} de <b>{amt}</b> foi enviado ({method}).",
        "n_wd_refused": "❌ Seu saque #{wid} foi recusado. <b>{amt}</b> devolvidos ao seu saldo.",
        "n_credited": "💰 Seu saldo foi recarregado com <b>{amt}</b>.\nNovo saldo: <b>{new}</b>",
        "e_role": "Função inválida.",
        "e_not_started": "{user} ainda não iniciou este bot. Peça para abrir o bot e digitar /start, depois tente de novo.",
        "e_self": "Você não pode fazer uma transação consigo mesmo.",
        "e_not_found": "Transação não encontrada.",
        "e_impossible": "Esta ação não é possível nesta etapa.",
        "e_already_paid": "O pagamento já foi feito: use «Reembolsar» (vendedor) ou abra uma disputa.",
        "e_insufficient": "Saldo insuficiente: faltam {missing}. Recarregue seu saldo (💰 Meu saldo).",
        "e_unknown": "Ação desconhecida.",
        "e_no_held": "Esta transação não tem valor bloqueado.",
        "e_wd_min": "Saque mínimo: {min}.",
        "e_wd_bal": "Saldo insuficiente (você tem {bal}).",
        "no_reason": "Não informado",
        "c_title": "🤝 <b>Transação #{did}</b>", "c_amount": "💰 Valor: <b>{amt}</b>",
        "c_buyer": "🛒 Comprador: {u}", "c_seller": "🏷 Vendedor: {u}",
        "c_fee": "Taxa {p}%: {fee} → o vendedor recebe {net}",
        "c_state": "Status: {ico} <b>{label}</b>",
        "h_wait_accept": "⏳ Aguardando {other} aceitar.",
        "h_check": "Confira bem as condições antes de aceitar.",
        "h_pay": "💳 Pague {amt} com seu saldo: o valor ficará bloqueado e o vendedor só o recebe depois da sua confirmação.",
        "h_wait_pay": "⏳ Aguardando o pagamento de {other}. Não entregue nada antes de o valor estar bloqueado.",
        "h_seller_paid": "🔒 O valor está bloqueado. Entregue agora e depois toque em «Já entreguei».",
        "h_seller_delivered": "📦 Entrega informada. Aguardando a confirmação de {other}.",
        "h_buyer_delivered": "📦 O vendedor diz que entregou. Confira bem antes de confirmar: o valor será pago a ele.",
        "h_buyer_paid": "🔒 Seu dinheiro está bloqueado com segurança. Confirme só quando tiver recebido tudo.",
        "h_dispute": "⚖️ O administrador vai decidir.\nMotivo: {reason}",
        "k_cancel": "❌ Cancelar", "k_accept": "✅ Aceitar", "k_refuse": "❌ Recusar", "k_pay": "🔒 Pagar {amt}",
        "k_delivered": "📦 Já entreguei", "k_refund": "↩️ Reembolsar o comprador", "k_dispute_s": "⚖️ Disputa",
        "k_confirm": "✅ Recebi — liberar o valor", "k_dispute": "⚖️ Abrir uma disputa", "k_refresh": "🔄 Atualizar",
        "k_yes_confirm": "✅ Sim, confirmar", "k_back": "↩️ Voltar", "k_yes": "✅ Sim", "k_no": "↩️ Não",
        "k_cancel_plain": "Cancelar", "k_buy": "🛒 Estou comprando", "k_sell": "📦 Estou vendendo",
        "k_create": "✅ Criar a transação", "k_wd_confirm": "✅ Confirmar o saque", "k_other_method": "Outro",
        "cf_pay": "Pagar {amt}? O dinheiro sai do seu saldo e fica bloqueado até a sua confirmação.",
        "cf_confirm": "Confirmar o recebimento? O valor será pago ao vendedor. É definitivo.",
        "cf_refund": "Reembolsar o comprador e cancelar a transação?",
        "cf_cancel": "Cancelar esta transação?", "cf_delivered": "Confirmar que você entregou?",
        "cf_accept": "Aceitar esta transação?",
        "welcome": "🔒 <b>{name}</b> — pagamento seguro entre comprador e vendedor\n\n"
                   "🆔 Seu ID: <code>{uid}</code>\n💰 Saldo: <b>{bal}</b>\n\n<b>Como funciona:</b>\n"
                   "1. Crie uma transação com o @ da outra pessoa\n"
                   "2. Ela aceita e o comprador paga: o dinheiro fica <b>bloqueado</b>\n"
                   "3. O vendedor entrega\n4. O comprador confirma → o vendedor recebe\n"
                   "Se houver problema, o admin resolve a disputa.{fee}\n\n"
                   "Use os botões abaixo 👇 (🌐 Idioma / Language)",
        "fee_line": " Taxa: {p}% (paga pelo vendedor).",
        "links": "Links úteis:", "l_support": "🆘 Suporte", "l_chat": "💬 Chat", "l_news": "📰 Novidades",
        "captcha": "🤖 Verificação: escolha o número mostrado na imagem",
        "cap_restart": "Digite /start para recomeçar", "cap_wrong": "❌ Número errado, tente de novo",
        "cap_ok": "✅ Verificado!", "cancelled_op": "Operação cancelada.", "use_menu": "Use os botões do menu 👇",
        "bal_title": "💰 <b>Seu saldo: {amt}</b>",
        "bal_held": "🔒 Bloqueado no escrow (suas compras em andamento): {amt}",
        "bal_recharge": "\n<b>Recarregar:</b>",
        "bal_recharge_default": "Envie seus USDT ou seu ticket Transcash ao administrador com o comprovante de pagamento. "
                                "Ele vai recarregar seu saldo.",
        "bal_id": "Informe seu ID: <code>{uid}</code>", "bal_last": "\n<b>Últimas movimentações:</b>",
        "deals_none": "📋 Você ainda não tem transações.\nToque em «🤝 Nova transação» para começar.",
        "deals_title": "📋 <b>Suas transações</b> (as mais recentes no topo):",
        "buy": "compra", "sell": "venda",
        "nd_start": "🤝 <b>Nova transação</b>\n\nVocê é o comprador ou o vendedor?",
        "nd_role": "Você é o <b>{role}</b>.\n\n👤 Envie o @ {who} (ex. <code>@usuario</code>).\n"
                   "⚠️ Essa pessoa precisa ter iniciado este bot.",
        "of_seller": "do vendedor", "of_buyer": "do comprador",
        "nd_bad_user": "Envie o @ da outra pessoa, por exemplo <code>@usuario</code>.",
        "nd_title": "📦 Qual é o objeto da transação?\n(ex. «Conta Netflix 1 ano», «Logo», «iPhone 13»)",
        "nd_title_short": "Descreva o item em poucas palavras.",
        "nd_amount": "💰 Qual é o valor (em {cur})?",
        "nd_bad_amount": "Envie um valor válido, por exemplo <code>50</code> ou <code>12.5</code>.",
        "nd_recap": "🧾 <b>Resumo</b>\n\nVocê é: <b>{role}</b>\n{otherrole}: @{cp}\nItem: {title}\nValor: <b>{amt}</b>",
        "nd_recap_fee": "\nTaxa {p}% (vendedor): {fee}",
        "nd_pick_role": "Primeiro escolha «Estou comprando» ou «Estou vendendo» com os botões acima.",
        "nd_cancelled": "Criação cancelada.", "toast_cancelled": "Cancelado",
        "nd_expired": "Esta criação expirou, recomece.",
        "nd_created": "✅ Transação criada, a outra pessoa foi avisada.\n\n",
        "wd_low": "💸 Seu saldo é {bal}. O saque mínimo é {min}.",
        "wd_start": "💸 <b>Saque</b>\nSaldo disponível: <b>{bal}</b>\n\nQuanto você quer sacar? (mínimo {min})\n"
                    "Envie o valor, ou /cancel.",
        "wd_bad_amount": "Envie um valor válido, por exemplo <code>50</code>.",
        "wd_method": "Saque de <b>{amt}</b>. Por qual meio?",
        "wd_addr_short": "Envie seu endereço de recebimento completo.",
        "wd_confirm": "💸 <b>Confirme seu saque</b>\n\nValor: <b>{amt}</b>\nMeio: {method}\nEndereço: <code>{addr}</code>\n\n"
                      "⚠️ Confira bem o endereço: um envio para um endereço errado é perdido.",
        "wd_cancelled": "Saque cancelado.",
        "wd_addr": "Meio: <b>{method}</b>\n\n📨 Envie seu endereço de recebimento.",
        "wd_sent": "✅ Pedido de saque #{wid} enviado ao administrador.\n"
                   "O valor fica reservado no seu saldo; você será avisado assim que for enviado.",
        "wd_expired": "Este saque expirou, recomece.",
        "dp_ask": "⚖️ <b>Disputa sobre a transação #{did}</b>\n\nExplique o problema em uma mensagem "
                  "(o valor continua bloqueado e o admin vai decidir). Ou /cancel.",
        "dp_opened": "⚖️ Disputa aberta. O administrador foi avisado.\n\n",
        "deal_nf": "Transação não encontrada",
        "help": "❓ <b>Ajuda</b>\n\n"
                "• <b>Nova transação</b>: escolha se está comprando ou vendendo, informe o @ da outra pessoa, o item "
                "e o valor. A outra pessoa precisa ter iniciado este bot.\n"
                "• O comprador paga com o <b>saldo</b>: o dinheiro fica bloqueado, ninguém pode mexer nele.\n"
                "• O vendedor entrega, o comprador confirma → o vendedor recebe.\n"
                "• Algum problema? «Abrir uma disputa»: o admin decide.\n"
                "• <b>Meu saldo</b>: ver o saldo e como recarregar.\n"
                "• <b>Sacar</b>: pedir o envio do seu dinheiro (USDT).\n"
                "• <b>👥 Indicações</b>: seu link para convidar contatos e ganhar bônus.\n"
                "• <b>🌐 Idioma</b>: mudar de idioma (8 idiomas).\n\n"
                "Comandos: /start (menu), /cancel (parar uma entrada), /language",
        "cmd_start": "Menu principal", "cmd_cancel": "Cancelar a entrada atual", "cmd_help": "Como funciona",
        "cmd_lang": "Mudar de idioma",
        "short_desc": "Pagamento seguro entre comprador e vendedor: o dinheiro fica bloqueado até a entrega.",
        "desc": "🔒 {name} — seu intermediário de confiança para comprar e vender no Telegram.\n\n"
                "1. Crie uma transação com o @ da outra pessoa\n2. O comprador paga: o dinheiro fica bloqueado\n"
                "3. O vendedor entrega\n4. O comprador confirma → o vendedor recebe\n\n"
                "Se houver problema, o admin decide. Toque em INICIAR.",
    },

    # ───────────────────────────── Русский ─────────────────────────────
    "ru": {
        "b_new": "🤝 Новая сделка", "b_list": "📋 Мои сделки", "b_bal": "💰 Мой баланс", "b_wd": "💸 Вывести",
        "b_help": "❓ Помощь", "b_lang": "🌐 Язык", "b_ref": "👥 Рефералы",
        "ref": "👥 <b>Реферальная программа</b>\n\nПриглашайте знакомых по своей личной ссылке:\n<code>{link}</code>\n\n"
               "🎁 Вы получаете <b>{bonus}</b> на баланс за каждого приглашённого, который завершит свою первую "
               "сделку escrow на сумму от {min}.\n\n👥 Приглашено: <b>{n}</b>\n✅ Вознаграждено: <b>{paid}</b>\n"
               "💰 Заработано на рефералах: <b>{earned}</b>",
        "ref_share": "🔒 {name}: безопасные покупки и продажи в Telegram — деньги заблокированы до получения товара.",
        "k_share": "📤 Поделиться ссылкой",
        "n_ref_joined": "👥 Новый реферал: {who} присоединился к боту по вашей ссылке.\n🎁 Вы получите {amt}, как только "
                        "он завершит первую сделку на сумму от {min}.",
        "n_ref_reward": "🎁 Реферальный бонус: <b>+{amt}</b> на ваш баланс — {who} завершил свою первую сделку.",
        "tx_parrainage": "Реферальный бонус",
        "lang_ask": "🌐 Выберите язык / Choose your language",
        "lang_set": "✅ Язык: Русский",
        "role_acheteur": "покупатель", "role_vendeur": "продавец", "Role_acheteur": "Покупатель", "Role_vendeur": "Продавец",
        "st_attente_acceptation": "Ожидает принятия", "st_attente_paiement": "Ожидает оплаты",
        "st_paye": "Оплачено — средства заблокированы", "st_livre": "Доставлено — ожидает подтверждения",
        "st_litige": "Открыт спор", "st_termine": "Завершена", "st_rembourse": "Возвращена", "st_annule": "Отменена",
        "tx_escrow_bloque": "Оплата escrow", "tx_escrow_recu": "Получено по escrow", "tx_escrow_rembourse": "Возврат escrow",
        "tx_retrait": "Вывод", "tx_credit": "Пополнение", "tx_retrait_refuse": "Вывод отклонён, средства возвращены",
        "tx_bonus": "Бонус за регистрацию",
        "btn_view": "🔎 Открыть сделку #{did}",
        "n_new_deal": "🤝 <b>Новая сделка escrow #{did}</b>\n\n{who} предлагает вам: <b>{title}</b>\n"
                      "💰 Сумма: <b>{amt}</b>\nВы — <b>{role}</b>.\n\nОткройте сделку, чтобы принять или отклонить её.",
        "n_accepted": "✅ {who} принял сделку {tag}.",
        "n_accepted_pay": "✅ {who} принял сделку {tag}.\n💳 Теперь вы можете оплатить {amt}.",
        "n_cancelled": "❌ {who} отменил сделку {tag}.",
        "n_paid": "🔒 {who} оплатил <b>{amt}</b> за {tag}.\nСредства заблокированы в escrow. "
                  "Передайте товар, затем нажмите «📦 Я передал».",
        "n_delivered": "📦 {who} сообщает, что передал {tag}.\nПроверьте и подтвердите получение "
                       "(или откройте спор, если что-то не так).",
        "n_confirmed": "💰 {who} подтвердил получение {tag}.\n<b>+{net}</b> на ваш баланс.",
        "n_refunded": "↩️ {who} отменил {tag}: <b>{amt}</b> возвращены на ваш баланс.",
        "n_dispute": "⚖️ {who} открыл спор по {tag}.\nПричина: {reason}\nРешение примет администратор.",
        "n_res_win_seller": "⚖️ Решение администратора по {tag}: в вашу пользу. <b>+{amt}</b>.",
        "n_res_lose_buyer": "⚖️ Решение администратора по {tag}: средства переданы продавцу.",
        "n_res_win_buyer": "⚖️ Решение администратора по {tag}: в вашу пользу. <b>{amt}</b> возвращены.",
        "n_res_lose_seller": "⚖️ Решение администратора по {tag}: средства возвращены покупателю.",
        "n_wd_paid": "✅ Ваш вывод #{wid} на <b>{amt}</b> отправлен ({method}).",
        "n_wd_refused": "❌ Ваш вывод #{wid} отклонён. <b>{amt}</b> возвращены на баланс.",
        "n_credited": "💰 Ваш баланс пополнен на <b>{amt}</b>.\nНовый баланс: <b>{new}</b>",
        "e_role": "Неверная роль.",
        "e_not_started": "{user} ещё не запустил этого бота. Попросите его открыть бота и отправить /start, затем повторите.",
        "e_self": "Нельзя создать сделку с самим собой.",
        "e_not_found": "Сделка не найдена.",
        "e_impossible": "Это действие сейчас недоступно.",
        "e_already_paid": "Оплата уже произведена: используйте «Вернуть деньги» (продавец) или откройте спор.",
        "e_insufficient": "Недостаточно средств: не хватает {missing}. Пополните баланс (💰 Мой баланс).",
        "e_unknown": "Неизвестное действие.",
        "e_no_held": "По этой сделке нет заблокированных средств.",
        "e_wd_min": "Минимальная сумма вывода: {min}.",
        "e_wd_bal": "Недостаточно средств (у вас {bal}).",
        "no_reason": "Не указана",
        "c_title": "🤝 <b>Сделка #{did}</b>", "c_amount": "💰 Сумма: <b>{amt}</b>",
        "c_buyer": "🛒 Покупатель: {u}", "c_seller": "🏷 Продавец: {u}",
        "c_fee": "Комиссия {p}%: {fee} → продавец получит {net}",
        "c_state": "Статус: {ico} <b>{label}</b>",
        "h_wait_accept": "⏳ Ожидаем, пока {other} примет сделку.",
        "h_check": "Внимательно проверьте условия перед принятием.",
        "h_pay": "💳 Оплатите {amt} с баланса: средства будут заблокированы, и продавец получит их только после "
                 "вашего подтверждения.",
        "h_wait_pay": "⏳ Ожидаем оплату от {other}. Ничего не передавайте, пока средства не заблокированы.",
        "h_seller_paid": "🔒 Средства заблокированы. Передайте товар, затем нажмите «Я передал».",
        "h_seller_delivered": "📦 Передача отмечена. Ожидаем подтверждения от {other}.",
        "h_buyer_delivered": "📦 Продавец сообщает, что передал товар. Проверьте всё перед подтверждением: средства "
                             "будут переданы ему.",
        "h_buyer_paid": "🔒 Ваши деньги надёжно заблокированы. Подтверждайте только после получения всего.",
        "h_dispute": "⚖️ Решение примет администратор.\nПричина: {reason}",
        "k_cancel": "❌ Отменить", "k_accept": "✅ Принять", "k_refuse": "❌ Отклонить", "k_pay": "🔒 Оплатить {amt}",
        "k_delivered": "📦 Я передал", "k_refund": "↩️ Вернуть деньги покупателю", "k_dispute_s": "⚖️ Спор",
        "k_confirm": "✅ Получил — перевести деньги", "k_dispute": "⚖️ Открыть спор", "k_refresh": "🔄 Обновить",
        "k_yes_confirm": "✅ Да, подтвердить", "k_back": "↩️ Назад", "k_yes": "✅ Да", "k_no": "↩️ Нет",
        "k_cancel_plain": "Отмена", "k_buy": "🛒 Я покупаю", "k_sell": "📦 Я продаю", "k_create": "✅ Создать сделку",
        "k_wd_confirm": "✅ Подтвердить вывод", "k_other_method": "Другое",
        "cf_pay": "Оплатить {amt}? Деньги будут списаны с баланса и заблокированы до вашего подтверждения.",
        "cf_confirm": "Подтвердить получение? Средства будут переданы продавцу. Это окончательно.",
        "cf_refund": "Вернуть деньги покупателю и отменить сделку?",
        "cf_cancel": "Отменить эту сделку?", "cf_delivered": "Подтверждаете, что передали товар?",
        "cf_accept": "Принять эту сделку?",
        "welcome": "🔒 <b>{name}</b> — безопасные платежи между покупателем и продавцом\n\n"
                   "🆔 Ваш ID: <code>{uid}</code>\n💰 Баланс: <b>{bal}</b>\n\n<b>Как это работает:</b>\n"
                   "1. Создайте сделку с @ другого человека\n"
                   "2. Он принимает, затем покупатель платит: деньги <b>блокируются</b>\n"
                   "3. Продавец передаёт товар\n4. Покупатель подтверждает → продавец получает деньги\n"
                   "Если возникнет проблема, спор решит администратор.{fee}\n\n"
                   "Используйте кнопки ниже 👇 (🌐 Язык / Language)",
        "fee_line": " Комиссия: {p}% (платит продавец).",
        "links": "Полезные ссылки:", "l_support": "🆘 Поддержка", "l_chat": "💬 Чат", "l_news": "📰 Новости",
        "captcha": "🤖 Проверка: выберите число, показанное на картинке",
        "cap_restart": "Отправьте /start, чтобы начать заново", "cap_wrong": "❌ Неверное число, попробуйте ещё раз",
        "cap_ok": "✅ Проверка пройдена!", "cancelled_op": "Отменено.", "use_menu": "Используйте кнопки меню 👇",
        "bal_title": "💰 <b>Ваш баланс: {amt}</b>",
        "bal_held": "🔒 Заблокировано в escrow (ваши текущие покупки): {amt}",
        "bal_recharge": "\n<b>Пополнение:</b>",
        "bal_recharge_default": "Отправьте USDT или билет Transcash администратору вместе с подтверждением оплаты. "
                                "Он пополнит ваш баланс.",
        "bal_id": "Сообщите ему ваш ID: <code>{uid}</code>", "bal_last": "\n<b>Последние операции:</b>",
        "deals_none": "📋 У вас пока нет сделок.\nНажмите «🤝 Новая сделка», чтобы начать.",
        "deals_title": "📋 <b>Ваши сделки</b> (сначала новые):",
        "buy": "покупка", "sell": "продажа",
        "nd_start": "🤝 <b>Новая сделка</b>\n\nВы покупатель или продавец?",
        "nd_role": "Вы — <b>{role}</b>.\n\n👤 Отправьте @ {who} (например, <code>@username</code>).\n"
                   "⚠️ Этот человек должен был запустить этого бота.",
        "of_seller": "продавца", "of_buyer": "покупателя",
        "nd_bad_user": "Отправьте @ другого человека, например <code>@username</code>.",
        "nd_title": "📦 Что является предметом сделки?\n(например: «Аккаунт Netflix на 1 год», «Логотип», «iPhone 13»)",
        "nd_title_short": "Опишите товар в нескольких словах.",
        "nd_amount": "💰 Какая сумма (в {cur})?",
        "nd_bad_amount": "Отправьте корректную сумму, например <code>50</code> или <code>12.5</code>.",
        "nd_recap": "🧾 <b>Итог</b>\n\nВы: <b>{role}</b>\n{otherrole}: @{cp}\nТовар: {title}\nСумма: <b>{amt}</b>",
        "nd_recap_fee": "\nКомиссия {p}% (продавец): {fee}",
        "nd_pick_role": "Сначала выберите «Я покупаю» или «Я продаю» кнопками выше.",
        "nd_cancelled": "Создание сделки отменено.", "toast_cancelled": "Отменено",
        "nd_expired": "Время создания истекло, начните заново.",
        "nd_created": "✅ Сделка создана, второй участник уведомлён.\n\n",
        "wd_low": "💸 Ваш баланс: {bal}. Минимальная сумма вывода: {min}.",
        "wd_start": "💸 <b>Вывод средств</b>\nДоступно: <b>{bal}</b>\n\nСколько вы хотите вывести? (минимум {min})\n"
                    "Отправьте сумму или /cancel.",
        "wd_bad_amount": "Отправьте корректную сумму, например <code>50</code>.",
        "wd_method": "Вывод <b>{amt}</b>. Каким способом?",
        "wd_addr_short": "Отправьте полный адрес для получения.",
        "wd_confirm": "💸 <b>Подтвердите вывод</b>\n\nСумма: <b>{amt}</b>\nСпособ: {method}\nАдрес: <code>{addr}</code>\n\n"
                      "⚠️ Внимательно проверьте адрес: средства, отправленные на неверный адрес, будут потеряны.",
        "wd_cancelled": "Вывод отменён.",
        "wd_addr": "Способ: <b>{method}</b>\n\n📨 Отправьте адрес для получения.",
        "wd_sent": "✅ Заявка на вывод #{wid} отправлена администратору.\n"
                   "Сумма зарезервирована на вашем балансе; вы получите уведомление после отправки.",
        "wd_expired": "Срок заявки истёк, начните заново.",
        "dp_ask": "⚖️ <b>Спор по сделке #{did}</b>\n\nОпишите проблему одним сообщением "
                  "(средства остаются заблокированными, решение примет администратор). Или /cancel.",
        "dp_opened": "⚖️ Спор открыт. Администратор уведомлён.\n\n",
        "deal_nf": "Сделка не найдена",
        "help": "❓ <b>Помощь</b>\n\n"
                "• <b>Новая сделка</b>: выберите, покупаете вы или продаёте, укажите @ другого человека, товар и "
                "сумму. Второй участник должен был запустить этого бота.\n"
                "• Покупатель платит с <b>баланса</b>: деньги блокируются, никто не может их трогать.\n"
                "• Продавец передаёт товар, покупатель подтверждает → продавец получает оплату.\n"
                "• Проблема? «Открыть спор»: решает администратор.\n"
                "• <b>Мой баланс</b>: баланс и способы пополнения.\n"
                "• <b>Вывести</b>: запросить отправку ваших денег (USDT).\n"
                "• <b>👥 Рефералы</b>: ссылка, чтобы приглашать знакомых и получать бонус.\n"
                "• <b>🌐 Язык</b>: сменить язык (8 языков).\n\n"
                "Команды: /start (меню), /cancel (прервать ввод), /language",
        "cmd_start": "Главное меню", "cmd_cancel": "Отменить текущий ввод", "cmd_help": "Как это работает",
        "cmd_lang": "Сменить язык",
        "short_desc": "Безопасные платежи между покупателем и продавцом: деньги заблокированы до получения товара.",
        "desc": "🔒 {name} — надёжный посредник для покупок и продаж в Telegram.\n\n"
                "1. Создайте сделку с @ другого человека\n2. Покупатель платит: деньги блокируются\n"
                "3. Продавец передаёт товар\n4. Покупатель подтверждает → продавец получает оплату\n\n"
                "Если возникнет проблема, решает администратор. Нажмите СТАРТ.",
    },

    # ───────────────────────────── العربية ─────────────────────────────
    "ar": {
        "b_new": "🤝 صفقة جديدة", "b_list": "📋 صفقاتي", "b_bal": "💰 رصيدي", "b_wd": "💸 سحب",
        "b_help": "❓ مساعدة", "b_lang": "🌐 اللغة", "b_ref": "👥 الإحالة",
        "ref": "👥 <b>برنامج الإحالة</b>\n\nادعُ معارفك برابطك الشخصي:\n<code>{link}</code>\n\n"
               "🎁 تربح <b>{bonus}</b> في رصيدك عن كل شخص تدعوه يُكمل أول صفقة ضمان له بقيمة {min} على الأقل.\n\n"
               "👥 المدعوون المسجّلون: <b>{n}</b>\n✅ الإحالات المكافأة: <b>{paid}</b>\n💰 أرباح الإحالة: <b>{earned}</b>",
        "ref_share": "🔒 {name}: اشترِ وبِع بأمان على تيليجرام، المال يبقى محجوزًا حتى التسليم.",
        "k_share": "📤 مشاركة رابطي",
        "n_ref_joined": "👥 إحالة جديدة: انضم {who} إلى البوت عبر رابطك.\n🎁 ستحصل على {amt} بمجرد أن يُكمل أول صفقة "
                        "بقيمة {min} على الأقل.",
        "n_ref_reward": "🎁 مكافأة إحالة: <b>+{amt}</b> في رصيدك، بفضل {who} الذي أكمل أول صفقة له.",
        "tx_parrainage": "مكافأة إحالة",
        "lang_ask": "🌐 اختر لغتك / Choose your language",
        "lang_set": "✅ اللغة: العربية",
        "role_acheteur": "المشتري", "role_vendeur": "البائع", "Role_acheteur": "المشتري", "Role_vendeur": "البائع",
        "st_attente_acceptation": "بانتظار القبول", "st_attente_paiement": "بانتظار الدفع",
        "st_paye": "مدفوعة — المبلغ محجوز", "st_livre": "تم التسليم — بانتظار التأكيد",
        "st_litige": "نزاع مفتوح", "st_termine": "مكتملة", "st_rembourse": "مُستردّة", "st_annule": "ملغاة",
        "tx_escrow_bloque": "دفع ضمان", "tx_escrow_recu": "استلام ضمان", "tx_escrow_rembourse": "استرداد ضمان",
        "tx_retrait": "سحب", "tx_credit": "شحن الرصيد", "tx_retrait_refuse": "سحب مرفوض، أُعيد المبلغ",
        "tx_bonus": "مكافأة التسجيل",
        "btn_view": "🔎 عرض الصفقة #{did}",
        "n_new_deal": "🤝 <b>صفقة ضمان جديدة #{did}</b>\n\n{who} يعرض عليك: <b>{title}</b>\n"
                      "💰 المبلغ: <b>{amt}</b>\nأنت <b>{role}</b>.\n\nافتح الصفقة لقبولها أو رفضها.",
        "n_accepted": "✅ قبل {who} الصفقة {tag}.",
        "n_accepted_pay": "✅ قبل {who} الصفقة {tag}.\n💳 يمكنك الآن دفع {amt}.",
        "n_cancelled": "❌ ألغى {who} الصفقة {tag}.",
        "n_paid": "🔒 دفع {who} مبلغ <b>{amt}</b> مقابل {tag}.\nالمبلغ محجوز في الضمان. "
                  "سلّم الآن ثم اضغط «📦 تم التسليم».",
        "n_delivered": "📦 يقول {who} إنه سلّم {tag}.\nتحقق ثم أكّد الاستلام (أو افتح نزاعًا إذا كانت هناك مشكلة).",
        "n_confirmed": "💰 أكّد {who} استلام {tag}.\n<b>+{net}</b> أُضيفت إلى رصيدك.",
        "n_refunded": "↩️ ألغى {who} الصفقة {tag}: أُعيد <b>{amt}</b> إلى رصيدك.",
        "n_dispute": "⚖️ فتح {who} نزاعًا على {tag}.\nالسبب: {reason}\nسيقرر المسؤول.",
        "n_res_win_seller": "⚖️ قرار المسؤول بشأن {tag}: لصالحك. <b>+{amt}</b>.",
        "n_res_lose_buyer": "⚖️ قرار المسؤول بشأن {tag}: دُفع المبلغ إلى البائع.",
        "n_res_win_buyer": "⚖️ قرار المسؤول بشأن {tag}: لصالحك. أُعيد <b>{amt}</b>.",
        "n_res_lose_seller": "⚖️ قرار المسؤول بشأن {tag}: أُعيد المبلغ إلى المشتري.",
        "n_wd_paid": "✅ تم إرسال سحبك #{wid} بقيمة <b>{amt}</b> ({method}).",
        "n_wd_refused": "❌ رُفض سحبك #{wid}. أُعيد <b>{amt}</b> إلى رصيدك.",
        "n_credited": "💰 تم شحن رصيدك بمبلغ <b>{amt}</b>.\nالرصيد الجديد: <b>{new}</b>",
        "e_role": "دور غير صالح.",
        "e_not_started": "{user} لم يبدأ هذا البوت بعد. اطلب منه فتح البوت وكتابة /start ثم أعد المحاولة.",
        "e_self": "لا يمكنك إنشاء صفقة مع نفسك.",
        "e_not_found": "الصفقة غير موجودة.",
        "e_impossible": "هذا الإجراء غير ممكن في هذه المرحلة.",
        "e_already_paid": "تم الدفع بالفعل: استخدم «استرداد» (البائع) أو افتح نزاعًا.",
        "e_insufficient": "رصيد غير كافٍ: ينقصك {missing}. اشحن رصيدك (💰 رصيدي).",
        "e_unknown": "إجراء غير معروف.",
        "e_no_held": "لا يوجد مبلغ محجوز في هذه الصفقة.",
        "e_wd_min": "الحد الأدنى للسحب: {min}.",
        "e_wd_bal": "رصيد غير كافٍ (لديك {bal}).",
        "no_reason": "غير محدد",
        "c_title": "🤝 <b>الصفقة #{did}</b>", "c_amount": "💰 المبلغ: <b>{amt}</b>",
        "c_buyer": "🛒 المشتري: {u}", "c_seller": "🏷 البائع: {u}",
        "c_fee": "العمولة {p}%: {fee} ← يستلم البائع {net}",
        "c_state": "الحالة: {ico} <b>{label}</b>",
        "h_wait_accept": "⏳ بانتظار قبول {other}.",
        "h_check": "تحقق جيدًا من الشروط قبل القبول.",
        "h_pay": "💳 ادفع {amt} من رصيدك: سيُحجز المبلغ ولن يستلمه البائع إلا بعد تأكيدك.",
        "h_wait_pay": "⏳ بانتظار الدفع من {other}. لا تسلّم أي شيء قبل حجز المبلغ.",
        "h_seller_paid": "🔒 المبلغ محجوز. سلّم الآن ثم اضغط «تم التسليم».",
        "h_seller_delivered": "📦 تم الإبلاغ عن التسليم. بانتظار تأكيد {other}.",
        "h_buyer_delivered": "📦 يقول البائع إنه سلّم. تحقق جيدًا قبل التأكيد: سيُدفع المبلغ إليه.",
        "h_buyer_paid": "🔒 أموالك محجوزة بأمان. لا تؤكد إلا بعد استلام كل شيء.",
        "h_dispute": "⚖️ سيقرر المسؤول.\nالسبب: {reason}",
        "k_cancel": "❌ إلغاء", "k_accept": "✅ قبول", "k_refuse": "❌ رفض", "k_pay": "🔒 ادفع {amt}",
        "k_delivered": "📦 تم التسليم", "k_refund": "↩️ استرداد للمشتري", "k_dispute_s": "⚖️ نزاع",
        "k_confirm": "✅ استلمت — حرّر المبلغ", "k_dispute": "⚖️ فتح نزاع", "k_refresh": "🔄 تحديث",
        "k_yes_confirm": "✅ نعم، تأكيد", "k_back": "↩️ رجوع", "k_yes": "✅ نعم", "k_no": "↩️ لا",
        "k_cancel_plain": "إلغاء", "k_buy": "🛒 أنا أشتري", "k_sell": "📦 أنا أبيع", "k_create": "✅ إنشاء الصفقة",
        "k_wd_confirm": "✅ تأكيد السحب", "k_other_method": "أخرى",
        "cf_pay": "دفع {amt}؟ سيُخصم المبلغ من رصيدك ويُحجز حتى تأكيدك.",
        "cf_confirm": "تأكيد الاستلام؟ سيُدفع المبلغ إلى البائع. هذا نهائي.",
        "cf_refund": "استرداد المبلغ للمشتري وإلغاء الصفقة؟",
        "cf_cancel": "إلغاء هذه الصفقة؟", "cf_delivered": "تأكيد أنك سلّمت؟", "cf_accept": "قبول هذه الصفقة؟",
        "welcome": "🔒 <b>{name}</b> — دفع آمن بين المشتري والبائع\n\n"
                   "🆔 معرّفك: <code>{uid}</code>\n💰 الرصيد: <b>{bal}</b>\n\n<b>طريقة العمل:</b>\n"
                   "1. أنشئ صفقة باستخدام @ الشخص الآخر\n"
                   "2. يقبل، ثم يدفع المشتري: يُصبح المال <b>محجوزًا</b>\n"
                   "3. يسلّم البائع\n4. يؤكد المشتري ← يستلم البائع المال\n"
                   "عند حدوث مشكلة، يحسم المسؤول النزاع.{fee}\n\n"
                   "استخدم الأزرار بالأسفل 👇 (🌐 اللغة / Language)",
        "fee_line": " العمولة: {p}% (يدفعها البائع).",
        "links": "روابط مفيدة:", "l_support": "🆘 الدعم", "l_chat": "💬 الدردشة", "l_news": "📰 الأخبار",
        "captcha": "🤖 تحقق: اختر الرقم الظاهر في الصورة",
        "cap_restart": "اكتب /start للبدء من جديد", "cap_wrong": "❌ رقم خاطئ، حاول مرة أخرى",
        "cap_ok": "✅ تم التحقق!", "cancelled_op": "تم الإلغاء.", "use_menu": "استخدم أزرار القائمة 👇",
        "bal_title": "💰 <b>رصيدك: {amt}</b>",
        "bal_held": "🔒 محجوز في الضمان (مشترياتك الجارية): {amt}",
        "bal_recharge": "\n<b>شحن الرصيد:</b>",
        "bal_recharge_default": "أرسل USDT أو تذكرة Transcash إلى المسؤول مع إثبات الدفع، وسيقوم بشحن رصيدك.",
        "bal_id": "أعطه معرّفك: <code>{uid}</code>", "bal_last": "\n<b>آخر العمليات:</b>",
        "deals_none": "📋 ليس لديك أي صفقة بعد.\nاضغط «🤝 صفقة جديدة» للبدء.",
        "deals_title": "📋 <b>صفقاتك</b> (الأحدث في الأعلى):",
        "buy": "شراء", "sell": "بيع",
        "nd_start": "🤝 <b>صفقة جديدة</b>\n\nهل أنت المشتري أم البائع؟",
        "nd_role": "أنت <b>{role}</b>.\n\n👤 أرسل @ {who} (مثال: <code>@username</code>).\n"
                   "⚠️ يجب أن يكون هذا الشخص قد بدأ هذا البوت.",
        "of_seller": "البائع", "of_buyer": "المشتري",
        "nd_bad_user": "أرسل @ الشخص الآخر، مثال: <code>@username</code>.",
        "nd_title": "📦 ما موضوع الصفقة؟\n(مثال: «حساب نتفليكس لمدة سنة»، «شعار»، «iPhone 13»)",
        "nd_title_short": "صف الغرض ببضع كلمات.",
        "nd_amount": "💰 ما هو المبلغ (بـ {cur})؟",
        "nd_bad_amount": "أرسل مبلغًا صالحًا، مثال: <code>50</code> أو <code>12.5</code>.",
        "nd_recap": "🧾 <b>الملخص</b>\n\nأنت: <b>{role}</b>\n{otherrole}: @{cp}\nالغرض: {title}\nالمبلغ: <b>{amt}</b>",
        "nd_recap_fee": "\nالعمولة {p}% (البائع): {fee}",
        "nd_pick_role": "اختر أولًا «أنا أشتري» أو «أنا أبيع» من الأزرار أعلاه.",
        "nd_cancelled": "تم إلغاء الإنشاء.", "toast_cancelled": "تم الإلغاء",
        "nd_expired": "انتهت صلاحية هذا الإنشاء، ابدأ من جديد.",
        "nd_created": "✅ تم إنشاء الصفقة وإبلاغ الطرف الآخر.\n\n",
        "wd_low": "💸 رصيدك {bal}. الحد الأدنى للسحب {min}.",
        "wd_start": "💸 <b>سحب</b>\nالرصيد المتاح: <b>{bal}</b>\n\nكم تريد أن تسحب؟ (الحد الأدنى {min})\n"
                    "أرسل المبلغ، أو /cancel.",
        "wd_bad_amount": "أرسل مبلغًا صالحًا، مثال: <code>50</code>.",
        "wd_method": "سحب <b>{amt}</b>. بأي وسيلة؟",
        "wd_addr_short": "أرسل عنوان الاستلام كاملًا.",
        "wd_confirm": "💸 <b>أكّد السحب</b>\n\nالمبلغ: <b>{amt}</b>\nالوسيلة: {method}\nالعنوان: <code>{addr}</code>\n\n"
                      "⚠️ تحقق جيدًا من العنوان: الأموال المرسلة إلى عنوان خاطئ تضيع.",
        "wd_cancelled": "تم إلغاء السحب.",
        "wd_addr": "الوسيلة: <b>{method}</b>\n\n📨 أرسل عنوان الاستلام.",
        "wd_sent": "✅ تم إرسال طلب السحب #{wid} إلى المسؤول.\nالمبلغ محجوز من رصيدك؛ سيتم إبلاغك عند الإرسال.",
        "wd_expired": "انتهت صلاحية هذا السحب، ابدأ من جديد.",
        "dp_ask": "⚖️ <b>نزاع على الصفقة #{did}</b>\n\nاشرح المشكلة في رسالة واحدة "
                  "(يبقى المبلغ محجوزًا وسيقرر المسؤول). أو /cancel.",
        "dp_opened": "⚖️ تم فتح النزاع وإبلاغ المسؤول.\n\n",
        "deal_nf": "الصفقة غير موجودة",
        "help": "❓ <b>مساعدة</b>\n\n"
                "• <b>صفقة جديدة</b>: اختر إن كنت تشتري أو تبيع، وأدخل @ الشخص الآخر والغرض والمبلغ. "
                "يجب أن يكون الطرف الآخر قد بدأ هذا البوت.\n"
                "• يدفع المشتري من <b>رصيده</b>: يُحجز المال ولا يمكن لأحد لمسه.\n"
                "• يسلّم البائع، ويؤكد المشتري ← يستلم البائع المال.\n"
                "• مشكلة؟ «فتح نزاع»: المسؤول يقرر.\n"
                "• <b>رصيدي</b>: رؤية رصيدك وطريقة الشحن.\n"
                "• <b>سحب</b>: طلب إرسال أموالك (USDT).\n"
                "• <b>👥 الإحالة</b>: رابطك لدعوة معارفك وربح مكافأة.\n"
                "• <b>🌐 اللغة</b>: تغيير اللغة (8 لغات).\n\n"
                "الأوامر: /start (القائمة)، /cancel (إيقاف الإدخال)، /language",
        "cmd_start": "القائمة الرئيسية", "cmd_cancel": "إلغاء الإدخال الحالي", "cmd_help": "طريقة العمل",
        "cmd_lang": "تغيير اللغة",
        "short_desc": "دفع آمن بين المشتري والبائع: المال يبقى محجوزًا حتى التسليم.",
        "desc": "🔒 {name} — وسيطك الموثوق للشراء والبيع على تيليجرام.\n\n"
                "1. أنشئ صفقة باستخدام @ الشخص الآخر\n2. يدفع المشتري: يُحجز المال\n"
                "3. يسلّم البائع\n4. يؤكد المشتري ← يستلم البائع المال\n\n"
                "عند حدوث مشكلة، يقرر المسؤول. اضغط ابدأ.",
    },

    # ───────────────────────────── Türkçe ─────────────────────────────
    "tr": {
        "b_new": "🤝 Yeni işlem", "b_list": "📋 İşlemlerim", "b_bal": "💰 Bakiyem", "b_wd": "💸 Para çek",
        "b_help": "❓ Yardım", "b_lang": "🌐 Dil", "b_ref": "👥 Davet",
        "ref": "👥 <b>Davet programı</b>\n\nKişisel bağlantınla tanıdıklarını davet et:\n<code>{link}</code>\n\n"
               "🎁 Davet ettiğin ve en az {min} tutarında ilk escrow işlemini tamamlayan her kişi için bakiyene "
               "<b>{bonus}</b> eklenir.\n\n👥 Kayıtlı davetliler: <b>{n}</b>\n✅ Ödül kazandıran davetliler: <b>{paid}</b>\n"
               "💰 Davet kazancı: <b>{earned}</b>",
        "ref_share": "🔒 {name}: Telegram'da güvenle al ve sat, para teslimata kadar bloke kalır.",
        "k_share": "📤 Bağlantımı paylaş",
        "n_ref_joined": "👥 Yeni davetli: {who} bağlantınla bota katıldı.\n🎁 En az {min} tutarındaki ilk işlemini "
                        "tamamladığında {amt} alacaksın.",
        "n_ref_reward": "🎁 Davet bonusu: ilk işlemini tamamlayan {who} sayesinde bakiyene <b>+{amt}</b> eklendi.",
        "tx_parrainage": "Davet bonusu",
        "lang_ask": "🌐 Dilini seç / Choose your language",
        "lang_set": "✅ Dil: Türkçe",
        "role_acheteur": "alıcı", "role_vendeur": "satıcı", "Role_acheteur": "Alıcı", "Role_vendeur": "Satıcı",
        "st_attente_acceptation": "Onay bekleniyor", "st_attente_paiement": "Ödeme bekleniyor",
        "st_paye": "Ödendi — para bloke", "st_livre": "Teslim edildi — onay bekleniyor",
        "st_litige": "Anlaşmazlık açık", "st_termine": "Tamamlandı", "st_rembourse": "İade edildi", "st_annule": "İptal edildi",
        "tx_escrow_bloque": "Escrow ödemesi", "tx_escrow_recu": "Escrow tahsilatı", "tx_escrow_rembourse": "Escrow iadesi",
        "tx_retrait": "Para çekme", "tx_credit": "Bakiye yükleme", "tx_retrait_refuse": "Para çekme reddedildi, iade edildi",
        "tx_bonus": "Kayıt bonusu",
        "btn_view": "🔎 İşlemi gör #{did}",
        "n_new_deal": "🤝 <b>Yeni escrow işlemi #{did}</b>\n\n{who} sana teklif ediyor: <b>{title}</b>\n"
                      "💰 Tutar: <b>{amt}</b>\nSen <b>{role}</b> konumundasın.\n\nKabul etmek veya reddetmek için işlemi aç.",
        "n_accepted": "✅ {who}, {tag} işlemini kabul etti.",
        "n_accepted_pay": "✅ {who}, {tag} işlemini kabul etti.\n💳 Artık {amt} ödeyebilirsin.",
        "n_cancelled": "❌ {who}, {tag} işlemini iptal etti.",
        "n_paid": "🔒 {who}, {tag} için <b>{amt}</b> ödedi.\nPara escrow'da bloke. "
                  "Şimdi teslim et, sonra «📦 Teslim ettim» düğmesine bas.",
        "n_delivered": "📦 {who}, {tag} işlemini teslim ettiğini bildiriyor.\nKontrol et ve teslim aldığını onayla "
                       "(sorun varsa anlaşmazlık aç).",
        "n_confirmed": "💰 {who}, {tag} için teslim aldığını onayladı.\nBakiyene <b>+{net}</b> eklendi.",
        "n_refunded": "↩️ {who}, {tag} işlemini iptal etti: <b>{amt}</b> bakiyene iade edildi.",
        "n_dispute": "⚖️ {who}, {tag} için anlaşmazlık açtı.\nSebep: {reason}\nYönetici karar verecek.",
        "n_res_win_seller": "⚖️ Yöneticinin {tag} kararı: senin lehine. <b>+{amt}</b>.",
        "n_res_lose_buyer": "⚖️ Yöneticinin {tag} kararı: para satıcıya ödendi.",
        "n_res_win_buyer": "⚖️ Yöneticinin {tag} kararı: senin lehine. <b>{amt}</b> iade edildi.",
        "n_res_lose_seller": "⚖️ Yöneticinin {tag} kararı: alıcıya iade yapıldı.",
        "n_wd_paid": "✅ <b>{amt}</b> tutarındaki #{wid} numaralı para çekme talebin gönderildi ({method}).",
        "n_wd_refused": "❌ #{wid} numaralı para çekme talebin reddedildi. <b>{amt}</b> bakiyene iade edildi.",
        "n_credited": "💰 Bakiyene <b>{amt}</b> yüklendi.\nYeni bakiye: <b>{new}</b>",
        "e_role": "Geçersiz rol.",
        "e_not_started": "{user} bu botu henüz başlatmadı. Ondan botu açıp /start yazmasını iste, sonra tekrar dene.",
        "e_self": "Kendinle işlem yapamazsın.",
        "e_not_found": "İşlem bulunamadı.",
        "e_impossible": "Bu aşamada bu işlem yapılamaz.",
        "e_already_paid": "Ödeme zaten yapıldı: «İade et» (satıcı) kullan veya anlaşmazlık aç.",
        "e_insufficient": "Yetersiz bakiye: {missing} eksik. Bakiyeni yükle (💰 Bakiyem).",
        "e_unknown": "Bilinmeyen işlem.",
        "e_no_held": "Bu işlemde bloke para yok.",
        "e_wd_min": "Minimum para çekme: {min}.",
        "e_wd_bal": "Yetersiz bakiye (bakiyen {bal}).",
        "no_reason": "Belirtilmedi",
        "c_title": "🤝 <b>İşlem #{did}</b>", "c_amount": "💰 Tutar: <b>{amt}</b>",
        "c_buyer": "🛒 Alıcı: {u}", "c_seller": "🏷 Satıcı: {u}",
        "c_fee": "Komisyon %{p}: {fee} → satıcı {net} alır",
        "c_state": "Durum: {ico} <b>{label}</b>",
        "h_wait_accept": "⏳ {other} kişisinin kabul etmesi bekleniyor.",
        "h_check": "Kabul etmeden önce şartları dikkatlice kontrol et.",
        "h_pay": "💳 {amt} tutarını bakiyenden öde: para bloke edilir ve satıcı ancak sen onayladıktan sonra alır.",
        "h_wait_pay": "⏳ {other} kişisinden ödeme bekleniyor. Para bloke edilmeden hiçbir şey teslim etme.",
        "h_seller_paid": "🔒 Para bloke edildi. Şimdi teslim et, sonra «Teslim ettim» düğmesine bas.",
        "h_seller_delivered": "📦 Teslimat bildirildi. {other} kişisinin onayı bekleniyor.",
        "h_buyer_delivered": "📦 Satıcı teslim ettiğini söylüyor. Onaylamadan önce iyice kontrol et: para ona ödenecek.",
        "h_buyer_paid": "🔒 Paran güvenle bloke edildi. Her şeyi teslim aldığında onayla.",
        "h_dispute": "⚖️ Yönetici karar verecek.\nSebep: {reason}",
        "k_cancel": "❌ İptal et", "k_accept": "✅ Kabul et", "k_refuse": "❌ Reddet", "k_pay": "🔒 {amt} öde",
        "k_delivered": "📦 Teslim ettim", "k_refund": "↩️ Alıcıya iade et", "k_dispute_s": "⚖️ Anlaşmazlık",
        "k_confirm": "✅ Teslim aldım — parayı serbest bırak", "k_dispute": "⚖️ Anlaşmazlık aç", "k_refresh": "🔄 Yenile",
        "k_yes_confirm": "✅ Evet, onayla", "k_back": "↩️ Geri", "k_yes": "✅ Evet", "k_no": "↩️ Hayır",
        "k_cancel_plain": "İptal", "k_buy": "🛒 Alıyorum", "k_sell": "📦 Satıyorum", "k_create": "✅ İşlemi oluştur",
        "k_wd_confirm": "✅ Para çekmeyi onayla", "k_other_method": "Diğer",
        "cf_pay": "{amt} ödensin mi? Para bakiyenden düşülür ve sen onaylayana kadar bloke kalır.",
        "cf_confirm": "Teslim aldığını onaylıyor musun? Para satıcıya ödenecek. Bu kesindir.",
        "cf_refund": "Alıcıya iade edilip işlem iptal edilsin mi?",
        "cf_cancel": "Bu işlem iptal edilsin mi?", "cf_delivered": "Teslim ettiğini onaylıyor musun?",
        "cf_accept": "Bu işlemi kabul ediyor musun?",
        "welcome": "🔒 <b>{name}</b> — alıcı ile satıcı arasında güvenli ödeme\n\n"
                   "🆔 ID'n: <code>{uid}</code>\n💰 Bakiye: <b>{bal}</b>\n\n<b>Nasıl çalışır:</b>\n"
                   "1. Diğer kişinin @ adıyla bir işlem oluştur\n"
                   "2. O kabul eder, ardından alıcı öder: para <b>bloke</b> edilir\n"
                   "3. Satıcı teslim eder\n4. Alıcı onaylar → satıcı parayı alır\n"
                   "Sorun çıkarsa anlaşmazlığı yönetici çözer.{fee}\n\n"
                   "Aşağıdaki düğmeleri kullan 👇 (🌐 Dil / Language)",
        "fee_line": " Komisyon: %{p} (satıcı öder).",
        "links": "Faydalı bağlantılar:", "l_support": "🆘 Destek", "l_chat": "💬 Sohbet", "l_news": "📰 Haberler",
        "captcha": "🤖 Doğrulama: resimde gösterilen sayıyı seç",
        "cap_restart": "Yeniden başlamak için /start yaz", "cap_wrong": "❌ Yanlış sayı, tekrar dene",
        "cap_ok": "✅ Doğrulandı!", "cancelled_op": "İptal edildi.", "use_menu": "Menü düğmelerini kullan 👇",
        "bal_title": "💰 <b>Bakiyen: {amt}</b>",
        "bal_held": "🔒 Escrow'da bloke (devam eden alımların): {amt}",
        "bal_recharge": "\n<b>Bakiye yükleme:</b>",
        "bal_recharge_default": "USDT'ni veya Transcash biletini ödeme kanıtıyla birlikte yöneticiye gönder. "
                                "Bakiyeni o yükleyecek.",
        "bal_id": "Ona ID'ni ver: <code>{uid}</code>", "bal_last": "\n<b>Son hareketler:</b>",
        "deals_none": "📋 Henüz hiç işlemin yok.\nBaşlamak için «🤝 Yeni işlem» düğmesine bas.",
        "deals_title": "📋 <b>İşlemlerin</b> (en yeniler üstte):",
        "buy": "alım", "sell": "satış",
        "nd_start": "🤝 <b>Yeni işlem</b>\n\nAlıcı mısın, satıcı mı?",
        "nd_role": "Sen <b>{role}</b> konumundasın.\n\n👤 {who} @ adını gönder (örn. <code>@kullanici</code>).\n"
                   "⚠️ Bu kişinin botu başlatmış olması gerekir.",
        "of_seller": "Satıcının", "of_buyer": "Alıcının",
        "nd_bad_user": "Diğer kişinin @ adını gönder, örneğin <code>@kullanici</code>.",
        "nd_title": "📦 İşlemin konusu nedir?\n(örn. «Netflix hesabı 1 yıl», «Logo», «iPhone 13»)",
        "nd_title_short": "Ürünü birkaç kelimeyle anlat.",
        "nd_amount": "💰 Tutar nedir ({cur} cinsinden)?",
        "nd_bad_amount": "Geçerli bir tutar gönder, örneğin <code>50</code> veya <code>12.5</code>.",
        "nd_recap": "🧾 <b>Özet</b>\n\nSen: <b>{role}</b>\n{otherrole}: @{cp}\nÜrün: {title}\nTutar: <b>{amt}</b>",
        "nd_recap_fee": "\nKomisyon %{p} (satıcı): {fee}",
        "nd_pick_role": "Önce yukarıdaki düğmelerle «Alıyorum» veya «Satıyorum» seç.",
        "nd_cancelled": "Oluşturma iptal edildi.", "toast_cancelled": "İptal edildi",
        "nd_expired": "Bu oluşturmanın süresi doldu, yeniden başla.",
        "nd_created": "✅ İşlem oluşturuldu, diğer kişiye bildirildi.\n\n",
        "wd_low": "💸 Bakiyen {bal}. Minimum para çekme tutarı {min}.",
        "wd_start": "💸 <b>Para çekme</b>\nKullanılabilir bakiye: <b>{bal}</b>\n\nNe kadar çekmek istiyorsun? "
                    "(minimum {min})\nTutarı gönder veya /cancel.",
        "wd_bad_amount": "Geçerli bir tutar gönder, örneğin <code>50</code>.",
        "wd_method": "<b>{amt}</b> çekiliyor. Hangi yöntemle?",
        "wd_addr_short": "Tam alıcı adresini gönder.",
        "wd_confirm": "💸 <b>Para çekmeyi onayla</b>\n\nTutar: <b>{amt}</b>\nYöntem: {method}\nAdres: <code>{addr}</code>\n\n"
                      "⚠️ Adresi iyice kontrol et: yanlış adrese gönderilen para kaybolur.",
        "wd_cancelled": "Para çekme iptal edildi.",
        "wd_addr": "Yöntem: <b>{method}</b>\n\n📨 Alıcı adresini gönder.",
        "wd_sent": "✅ #{wid} numaralı para çekme talebi yöneticiye gönderildi.\n"
                   "Tutar bakiyende ayrıldı; gönderildiğinde bilgilendirileceksin.",
        "wd_expired": "Bu para çekme talebinin süresi doldu, yeniden başla.",
        "dp_ask": "⚖️ <b>#{did} numaralı işlem için anlaşmazlık</b>\n\nSorunu tek bir mesajla açıkla "
                  "(para bloke kalır ve yönetici karar verir). Veya /cancel.",
        "dp_opened": "⚖️ Anlaşmazlık açıldı. Yöneticiye bildirildi.\n\n",
        "deal_nf": "İşlem bulunamadı",
        "help": "❓ <b>Yardım</b>\n\n"
                "• <b>Yeni işlem</b>: alıcı mı satıcı mı olduğunu seç, diğer kişinin @ adını, ürünü ve tutarı gir. "
                "Diğer kişinin botu başlatmış olması gerekir.\n"
                "• Alıcı <b>bakiyesiyle</b> öder: para bloke edilir, kimse dokunamaz.\n"
                "• Satıcı teslim eder, alıcı onaylar → satıcı parasını alır.\n"
                "• Sorun mu var? «Anlaşmazlık aç»: yönetici karar verir.\n"
                "• <b>Bakiyem</b>: bakiyeni ve nasıl yükleyeceğini gör.\n"
                "• <b>Para çek</b>: paranın gönderilmesini iste (USDT).\n"
                "• <b>👥 Davet</b>: tanıdıklarını davet edip bonus kazanman için bağlantın.\n"
                "• <b>🌐 Dil</b>: dili değiştir (8 dil).\n\n"
                "Komutlar: /start (menü), /cancel (girişi durdur), /language",
        "cmd_start": "Ana menü", "cmd_cancel": "Mevcut girişi iptal et", "cmd_help": "Nasıl çalışır",
        "cmd_lang": "Dili değiştir",
        "short_desc": "Alıcı ile satıcı arasında güvenli ödeme: para teslimata kadar bloke kalır.",
        "desc": "🔒 {name} — Telegram'da alım satım için güvenilir aracın.\n\n"
                "1. Diğer kişinin @ adıyla bir işlem oluştur\n2. Alıcı öder: para bloke edilir\n"
                "3. Satıcı teslim eder\n4. Alıcı onaylar → satıcı parasını alır\n\n"
                "Sorun çıkarsa yönetici karar verir. BAŞLAT'a dokun.",
    },

    # ───────────────────────────── 中文（简体） ─────────────────────────────
    "zh": {
        "b_new": "🤝 新建交易", "b_list": "📋 我的交易", "b_bal": "💰 我的余额", "b_wd": "💸 提现",
        "b_help": "❓ 帮助", "b_lang": "🌐 语言", "b_ref": "👥 邀请",
        "ref": "👥 <b>邀请计划</b>\n\n用你的专属链接邀请好友：\n<code>{link}</code>\n\n"
               "🎁 每位被邀请人完成首笔金额不低于 {min} 的担保交易后，你的余额将获得 <b>{bonus}</b>。\n\n"
               "👥 已邀请：<b>{n}</b>\n✅ 已奖励：<b>{paid}</b>\n💰 邀请收益：<b>{earned}</b>",
        "ref_share": "🔒 {name}：在 Telegram 上安全买卖，资金在交付前一直处于锁定状态。",
        "k_share": "📤 分享我的链接",
        "n_ref_joined": "👥 新的被邀请人：{who} 通过你的链接加入了机器人。\n🎁 当其完成首笔不低于 {min} 的交易后，"
                        "你将获得 {amt}。",
        "n_ref_reward": "🎁 邀请奖励：{who} 完成了首笔交易，你的余额 <b>+{amt}</b>。",
        "tx_parrainage": "邀请奖励",
        "lang_ask": "🌐 选择语言 / Choose your language",
        "lang_set": "✅ 语言：中文",
        "role_acheteur": "买家", "role_vendeur": "卖家", "Role_acheteur": "买家", "Role_vendeur": "卖家",
        "st_attente_acceptation": "等待对方接受", "st_attente_paiement": "等待付款",
        "st_paye": "已付款 — 资金已锁定", "st_livre": "已交付 — 等待确认",
        "st_litige": "争议处理中", "st_termine": "已完成", "st_rembourse": "已退款", "st_annule": "已取消",
        "tx_escrow_bloque": "担保付款", "tx_escrow_recu": "担保收款", "tx_escrow_rembourse": "担保退款",
        "tx_retrait": "提现", "tx_credit": "充值", "tx_retrait_refuse": "提现被拒，已退回余额",
        "tx_bonus": "注册奖励",
        "btn_view": "🔎 查看交易 #{did}",
        "n_new_deal": "🤝 <b>新的担保交易 #{did}</b>\n\n{who} 向你发起：<b>{title}</b>\n"
                      "💰 金额：<b>{amt}</b>\n你是<b>{role}</b>。\n\n打开交易以接受或拒绝。",
        "n_accepted": "✅ {who} 已接受交易 {tag}。",
        "n_accepted_pay": "✅ {who} 已接受交易 {tag}。\n💳 你现在可以支付 {amt}。",
        "n_cancelled": "❌ {who} 已取消交易 {tag}。",
        "n_paid": "🔒 {who} 已为 {tag} 支付 <b>{amt}</b>。\n资金已锁定在担保中。请立即交付，然后点击「📦 我已交付」。",
        "n_delivered": "📦 {who} 表示已交付 {tag}。\n请检查后确认收货（如有问题请发起争议）。",
        "n_confirmed": "💰 {who} 已确认收到 {tag}。\n你的余额 <b>+{net}</b>。",
        "n_refunded": "↩️ {who} 已取消 {tag}：<b>{amt}</b> 已退回你的余额。",
        "n_dispute": "⚖️ {who} 对 {tag} 发起了争议。\n原因：{reason}\n管理员将作出裁决。",
        "n_res_win_seller": "⚖️ 管理员对 {tag} 的裁决：支持你。<b>+{amt}</b>。",
        "n_res_lose_buyer": "⚖️ 管理员对 {tag} 的裁决：资金已支付给卖家。",
        "n_res_win_buyer": "⚖️ 管理员对 {tag} 的裁决：支持你。已退还 <b>{amt}</b>。",
        "n_res_lose_seller": "⚖️ 管理员对 {tag} 的裁决：已退款给买家。",
        "n_wd_paid": "✅ 你的提现 #{wid}（<b>{amt}</b>）已发出（{method}）。",
        "n_wd_refused": "❌ 你的提现 #{wid} 被拒绝。<b>{amt}</b> 已退回你的余额。",
        "n_credited": "💰 你的余额已充值 <b>{amt}</b>。\n新余额：<b>{new}</b>",
        "e_role": "角色无效。",
        "e_not_started": "{user} 还没有启动这个机器人。请让对方打开机器人并发送 /start，然后再试一次。",
        "e_self": "不能和自己交易。",
        "e_not_found": "未找到该交易。",
        "e_impossible": "当前阶段无法执行此操作。",
        "e_already_paid": "已经付款：请使用「退款」（卖家）或发起争议。",
        "e_insufficient": "余额不足：还差 {missing}。请充值（💰 我的余额）。",
        "e_unknown": "未知操作。",
        "e_no_held": "该交易没有锁定的资金。",
        "e_wd_min": "最低提现金额：{min}。",
        "e_wd_bal": "余额不足（你有 {bal}）。",
        "no_reason": "未说明",
        "c_title": "🤝 <b>交易 #{did}</b>", "c_amount": "💰 金额：<b>{amt}</b>",
        "c_buyer": "🛒 买家：{u}", "c_seller": "🏷 卖家：{u}",
        "c_fee": "手续费 {p}%：{fee} → 卖家实收 {net}",
        "c_state": "状态：{ico} <b>{label}</b>",
        "h_wait_accept": "⏳ 等待 {other} 接受。",
        "h_check": "接受前请仔细核对条件。",
        "h_pay": "💳 用余额支付 {amt}：资金将被锁定，只有在你确认后卖家才能收到。",
        "h_wait_pay": "⏳ 等待 {other} 付款。资金锁定前请勿交付任何东西。",
        "h_seller_paid": "🔒 资金已锁定。请立即交付，然后点击「我已交付」。",
        "h_seller_delivered": "📦 已标记交付。等待 {other} 确认。",
        "h_buyer_delivered": "📦 卖家表示已交付。确认前请仔细检查：资金将支付给卖家。",
        "h_buyer_paid": "🔒 你的资金已安全锁定。请在全部收到后再确认。",
        "h_dispute": "⚖️ 管理员将作出裁决。\n原因：{reason}",
        "k_cancel": "❌ 取消", "k_accept": "✅ 接受", "k_refuse": "❌ 拒绝", "k_pay": "🔒 支付 {amt}",
        "k_delivered": "📦 我已交付", "k_refund": "↩️ 退款给买家", "k_dispute_s": "⚖️ 争议",
        "k_confirm": "✅ 已收到 — 放款", "k_dispute": "⚖️ 发起争议", "k_refresh": "🔄 刷新",
        "k_yes_confirm": "✅ 是的，确认", "k_back": "↩️ 返回", "k_yes": "✅ 是", "k_no": "↩️ 否",
        "k_cancel_plain": "取消", "k_buy": "🛒 我是买家", "k_sell": "📦 我是卖家", "k_create": "✅ 创建交易",
        "k_wd_confirm": "✅ 确认提现", "k_other_method": "其他",
        "cf_pay": "支付 {amt}？资金将从你的余额扣除并锁定，直到你确认。",
        "cf_confirm": "确认收货？资金将支付给卖家，此操作不可撤销。",
        "cf_refund": "退款给买家并取消交易？",
        "cf_cancel": "取消这笔交易？", "cf_delivered": "确认你已交付？", "cf_accept": "接受这笔交易？",
        "welcome": "🔒 <b>{name}</b> — 买卖双方之间的安全支付\n\n"
                   "🆔 你的 ID：<code>{uid}</code>\n💰 余额：<b>{bal}</b>\n\n<b>使用方法：</b>\n"
                   "1. 使用对方的 @ 创建交易\n"
                   "2. 对方接受后，买家付款：资金被<b>锁定</b>\n"
                   "3. 卖家交付\n4. 买家确认 → 卖家收到款项\n"
                   "如有问题，由管理员裁决争议。{fee}\n\n"
                   "请使用下方按钮 👇（🌐 语言 / Language）",
        "fee_line": " 手续费：{p}%（由卖家支付）。",
        "links": "常用链接：", "l_support": "🆘 客服", "l_chat": "💬 群聊", "l_news": "📰 公告",
        "captcha": "🤖 验证：请选择图片中显示的数字",
        "cap_restart": "发送 /start 重新开始", "cap_wrong": "❌ 数字错误，请重试",
        "cap_ok": "✅ 验证成功！", "cancelled_op": "已取消。", "use_menu": "请使用菜单按钮 👇",
        "bal_title": "💰 <b>你的余额：{amt}</b>",
        "bal_held": "🔒 担保中锁定（进行中的购买）：{amt}",
        "bal_recharge": "\n<b>充值：</b>",
        "bal_recharge_default": "请将 USDT 或 Transcash 券连同付款凭证发送给管理员，由其为你充值。",
        "bal_id": "请提供你的 ID：<code>{uid}</code>", "bal_last": "\n<b>最近记录：</b>",
        "deals_none": "📋 你还没有任何交易。\n点击「🤝 新建交易」开始。",
        "deals_title": "📋 <b>你的交易</b>（最新的在上方）：",
        "buy": "买入", "sell": "卖出",
        "nd_start": "🤝 <b>新建交易</b>\n\n你是买家还是卖家？",
        "nd_role": "你是<b>{role}</b>。\n\n👤 请发送{who}的 @（例如 <code>@username</code>）。\n"
                   "⚠️ 对方必须已经启动过这个机器人。",
        "of_seller": "卖家", "of_buyer": "买家",
        "nd_bad_user": "请发送对方的 @，例如 <code>@username</code>。",
        "nd_title": "📦 交易内容是什么？\n（例如「Netflix 账号 1 年」「Logo」「iPhone 13」）",
        "nd_title_short": "请用几个词描述商品。",
        "nd_amount": "💰 金额是多少（{cur}）？",
        "nd_bad_amount": "请发送有效金额，例如 <code>50</code> 或 <code>12.5</code>。",
        "nd_recap": "🧾 <b>摘要</b>\n\n你是：<b>{role}</b>\n{otherrole}：@{cp}\n商品：{title}\n金额：<b>{amt}</b>",
        "nd_recap_fee": "\n手续费 {p}%（卖家）：{fee}",
        "nd_pick_role": "请先用上方按钮选择「我是买家」或「我是卖家」。",
        "nd_cancelled": "已取消创建。", "toast_cancelled": "已取消",
        "nd_expired": "本次创建已过期，请重新开始。",
        "nd_created": "✅ 交易已创建，已通知对方。\n\n",
        "wd_low": "💸 你的余额为 {bal}。最低提现金额为 {min}。",
        "wd_start": "💸 <b>提现</b>\n可用余额：<b>{bal}</b>\n\n你想提现多少？（最低 {min}）\n请发送金额，或 /cancel。",
        "wd_bad_amount": "请发送有效金额，例如 <code>50</code>。",
        "wd_method": "提现 <b>{amt}</b>。选择哪种方式？",
        "wd_addr_short": "请发送完整的收款地址。",
        "wd_confirm": "💸 <b>确认提现</b>\n\n金额：<b>{amt}</b>\n方式：{method}\n地址：<code>{addr}</code>\n\n"
                      "⚠️ 请仔细核对地址：发送到错误地址的资金将无法找回。",
        "wd_cancelled": "已取消提现。",
        "wd_addr": "方式：<b>{method}</b>\n\n📨 请发送你的收款地址。",
        "wd_sent": "✅ 提现申请 #{wid} 已发送给管理员。\n该金额已从你的余额中预留；发出后会通知你。",
        "wd_expired": "本次提现已过期，请重新开始。",
        "dp_ask": "⚖️ <b>交易 #{did} 的争议</b>\n\n请用一条消息说明问题（资金保持锁定，由管理员裁决）。或 /cancel。",
        "dp_opened": "⚖️ 争议已提交，已通知管理员。\n\n",
        "deal_nf": "未找到该交易",
        "help": "❓ <b>帮助</b>\n\n"
                "• <b>新建交易</b>：选择你是买家还是卖家，填写对方的 @、商品和金额。对方必须已经启动过这个机器人。\n"
                "• 买家用<b>余额</b>付款：资金被锁定，任何人都无法动用。\n"
                "• 卖家交付，买家确认 → 卖家收到款项。\n"
                "• 有问题？「发起争议」：由管理员裁决。\n"
                "• <b>我的余额</b>：查看余额及充值方式。\n"
                "• <b>提现</b>：申请提取你的资金（USDT）。\n"
                "• <b>👥 邀请</b>：用你的链接邀请好友并获得奖励。\n"
                "• <b>🌐 语言</b>：切换语言（8 种语言）。\n\n"
                "命令：/start（菜单）、/cancel（停止输入）、/language",
        "cmd_start": "主菜单", "cmd_cancel": "取消当前输入", "cmd_help": "使用方法", "cmd_lang": "切换语言",
        "short_desc": "买卖双方之间的安全支付：资金在交付前一直锁定。",
        "desc": "🔒 {name} — 你在 Telegram 上买卖的可靠中间人。\n\n"
                "1. 使用对方的 @ 创建交易\n2. 买家付款：资金被锁定\n"
                "3. 卖家交付\n4. 买家确认 → 卖家收到款项\n\n"
                "如有问题，由管理员裁决。点击「开始」。",
    },
}

# Nom de chaque langue dans le menu de choix (dans sa propre langue)
LANG_LABELS = {
    "fr": "🇫🇷 Français", "en": "🇬🇧 English", "es": "🇪🇸 Español", "pt": "🇵🇹 Português",
    "ru": "🇷🇺 Русский", "ar": "🇸🇦 العربية", "tr": "🇹🇷 Türkçe", "zh": "🇨🇳 中文",
}
