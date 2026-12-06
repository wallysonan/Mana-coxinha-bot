"""
Maná Coxinha - robô de resposta automática para WhatsApp Business (Cloud API)
-----------------------------------------------------------------------------
Como usar:
  1. No Render (grátis): New > Web Service > conecta este repositório/pasta
     Build: pip install -r requirements.txt
     Start: gunicorn app:app
  2. Nas variáveis de ambiente do Render, coloca:
     WHATSAPP_TOKEN = o token gerado no Meta for Developers (não compartilha com ninguém)
     PHONE_NUMBER_ID = o ID do número de telefone do app Maná coxinha
     VERIFY_TOKEN = uma senha que tu inventar, ex: mana-coxinha-123
  3. No Meta for Developers, no app Maná coxinha, em Etapa 2 / Webhooks:
     Callback URL = https://SEU-SERVICO.onrender.com/webhook
     Verify token = o mesmo VERIFY_TOKEN de cima
     Marca: messages
  4. Pronto. Quando um cliente mandar mensagem, o robô responde sozinho.
     Ele só responde texto. Pedido, endereço e pagamento continuam contigo.
"""
import os
import requests
from flask import Flask, request

app = Flask(__name__)

TOKEN = os.environ.get("WHATSAPP_TOKEN", "")
PHONE_NUMBER_ID = os.environ.get("PHONE_NUMBER_ID", "")
VERIFY_TOKEN = os.environ.get("VERIFY_TOKEN", "mana-coxinha-123")
GRAPH_URL = f"https://graph.facebook.com/v21.0/{PHONE_NUMBER_ID}/messages"

PREÇOS = (
    "25 por R$12\n"
    "50 por R$24\n"
    "75 por R$36\n"
    "Com maionese caseira GRÁTIS!"
)

MENU = (
    "Fala, patrão! Aqui é a Maná Coxinha, Brasiléia.\n"
    "Hoje tem mini coxinha quentinha e crocante, com maionese caseira grátis!\n\n"
    f"{PREÇOS}\n\n"
    "Me diz quantas tu quer?\n"
    "Escreve: 25, 50 ou 75 — ou escreve PREÇO pra ver os preços de novo."
)


def resposta_para(texto: str) -> str:
    t = (texto or "").strip().lower()
    if t in ("25", "25 coxinhas", "quero 25"):
        return "Pedido anotado! 25 mini coxinhas por R$12, com maionese caseira grátis. Me manda teu nome e o endereço pra entrega?"
    if t in ("50", "50 coxinhas", "quero 50"):
        return "Pedido anotado! 50 mini coxinhas por R$24, com maionese caseira grátis. Me manda teu nome e o endereço pra entrega?"
    if t in ("75", "75 coxinhas", "quero 75"):
        return "Pedido anotado! 75 mini coxinhas por R$36, com maionese caseira grátis. Me manda teu nome e o endereço pra entrega?"
    if "preço" in t or "preco" in t or "valor" in t or "quanto" in t:
        return f"Os preços da Maná Coxinha são:\n\n{PREÇOS}\n\nMe diz quantas tu quer? 25, 50 ou 75?"
    if "entrega" in t:
        return "Seu pedido saiu para entrega! Chega quentinho aí. Obrigado!"
    if "obrigado" in t or "valeu" in t:
        return "Obrigado! A Maná Coxinha agradece, patrão!"
    if "horário" in t or "horario" in t or "aberto" in t or "abre" in t:
        return "A Maná Coxinha atende por aqui no WhatsApp. Me diz quantas coxinhas tu quer que eu já anoto teu pedido!"
    return MENU


def enviar_whatsapp(para: str, texto: str) -> None:
    if not TOKEN or not PHONE_NUMBER_ID:
        print("Faltam WHATSAPP_TOKEN ou PHONE_NUMBER_ID nas variáveis de ambiente.")
        return
    r = requests.post(
        GRAPH_URL,
        headers={"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json"},
        json={
            "messaging_product": "whatsapp",
            "to": para,
            "type": "text",
            "text": {"body": texto},
        },
        timeout=20,
    )
    print("Resposta enviada:", r.status_code, r.text[:200])


@app.route("/webhook", methods=["GET"])
def verificar():
    # A Meta chama esta URL para confirmar que o servidor é teu.
    mode = request.args.get("hub.mode")
    token = request.args.get("hub.verify_token")
    challenge = request.args.get("hub.challenge")
    if mode == "subscribe" and token == VERIFY_TOKEN:
        return challenge or "", 200
    return "Token de verificação errado.", 403


@app.route("/webhook", methods=["POST"])
def receber():
    dados = request.get_json(silent=True) or {}
    try:
        for entrada in dados.get("entry", []):
            for mudança in entrada.get("changes", []):
                valor = mudança.get("value", {})
                for mensagem in valor.get("messages", []):
                    if mensagem.get("type") != "text":
                        continue
                    de = mensagem.get("from")
                    texto = mensagem.get("text", {}).get("body", "")
                    print("Mensagem de", de, ":", texto)
                    enviar_whatsapp(de, resposta_para(texto))
    except Exception as e:  # não deixa o webhook cair por uma mensagem estranha
        print("Erro ao processar mensagem:", e)
    return "OK", 200


@app.route("/", methods=["GET"])
def home():
    return "Maná Coxinha - robô do WhatsApp Business no ar!", 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "5000")))
