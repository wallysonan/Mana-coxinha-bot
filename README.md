# Maná Coxinha — robô do WhatsApp Business

Responde sozinho no WhatsApp da Maná Coxinha, com os preços certos:
25 por R$12, 50 por R$24, 75 por R$36, com maionese caseira grátis.

## O que ele responde

- **Oi / qualquer mensagem** — manda o menu com os preços
- **preço / valor / quanto** — manda só os preços
- **25 / 50 / 75** — anota o pedido e pede nome e endereço
- **entrega** — "Seu pedido saiu para entrega!"
- **obrigado / valeu** — agradece

## Colocar no ar (Render, grátis)

1. Cria uma conta no Render (render.com) e sobe esta pasta, ou cria um
   repositório no GitHub com estes 3 arquivos e conecta no Render.
2. New > Web Service
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `gunicorn app:app`
3. Em Environment, adiciona:
   - `WHATSAPP_TOKEN` — o token gerado no Meta for Developers, no app Maná coxinha
   - `PHONE_NUMBER_ID` — o ID do número de telefone, que aparece na Etapa 1
   - `VERIFY_TOKEN` — uma senha que tu inventar, por exemplo `mana-coxinha-123`
4. Copia a URL do serviço, tipo `https://mana-coxinha.onrender.com`

## Ligar no Meta for Developers

No app Maná coxinha, em Personalizar > Etapa 2. Configuração da produção > Webhooks:

- Callback URL: `https://mana-coxinha.onrender.com/webhook`
- Verify token: o mesmo `VERIFY_TOKEN` que tu colocou no Render
- Marca o campo `messages` e salva.

Depois manda uma mensagem de teste pro número. O robô tem que responder
com o menu da Maná Coxinha.

## Segurança

Nunca manda o `WHATSAPP_TOKEN` pra ninguém, nem em print. Quem tem ele
consegue mandar mensagem pelo teu número. Se vazar, gera um novo token
no Meta for Developers e troca no Render.
