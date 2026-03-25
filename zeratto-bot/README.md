# 🤖 Zeratto Hub — Bot Discord

Converte links de **1688, Taobao, Weidian, Xianyu e CSSBuy** automaticamente com seu código de cashback.

---

## ✅ Funcionalidades

| Modo | Como funciona |
|---|---|
| **Auto-detect** | Alguém cola um link no chat → bot responde com o link convertido |
| **Slash command** | `/converter <link>` → resposta com embed |
| **Prefix command** | `!converter <link>` → resposta com embed |

---

## 🚀 Passo a passo para subir no Railway

### 1. Criar o bot no Discord

1. Acesse https://discord.com/developers/applications
2. Clique em **New Application** → dê um nome (ex: `Zeratto Hub`)
3. Vá em **Bot** → clique em **Add Bot**
4. Em **Privileged Gateway Intents**, ative:
   - ✅ `MESSAGE CONTENT INTENT`
5. Clique em **Reset Token** → copie o token (guarde com segurança!)
6. Vá em **OAuth2 → URL Generator**:
   - Scopes: `bot` + `applications.commands`
   - Permissões: `Read Messages`, `Send Messages`, `Embed Links`, `Read Message History`
7. Copie a URL gerada e abra no navegador para adicionar o bot ao seu servidor

---

### 2. Subir no Railway

1. Acesse https://railway.app e faça login com GitHub
2. Clique em **New Project → Deploy from GitHub repo**
3. Selecione este repositório (ou faça upload dos arquivos)
4. Vá em **Variables** e adicione:

```
DISCORD_TOKEN = seu_token_aqui
```

5. Railway detecta o `Procfile` automaticamente e inicia o bot
6. O bot vai aparecer online no seu servidor! ✅

---

### 3. Subir no Render (alternativa)

1. Acesse https://render.com → **New → Background Worker**
2. Conecte seu repositório GitHub
3. Build Command: `pip install -r requirements.txt`
4. Start Command: `python bot.py`
5. Em **Environment Variables**, adicione:
   ```
   DISCORD_TOKEN = seu_token_aqui
   ```
6. Clique em **Create Background Worker**

---

## 🔗 Links suportados

| Plataforma | Exemplo de link |
|---|---|
| 1688 | `https://detail.1688.com/offer/890674882959.html` |
| Taobao | `https://item.taobao.com/item.htm?id=123456789` |
| Xianyu | `https://2.taobao.com/item/...?id=123456789` |
| Weidian | `https://weidian.com/item.html?itemID=123456789` |
| CSSBuy | `https://www.cssbuy.com/item-...html` |

---

## 💰 Cashback

O cashback é depositado automaticamente após **1 mês** da compra,
quando o item estiver em status **No Armazém** ou **Enviado**.

---

## 📁 Estrutura de arquivos

```
zeratto-bot/
├── bot.py           # Código principal do bot
├── requirements.txt # Dependências Python
├── Procfile         # Instrução de start para Railway
└── README.md        # Este arquivo
```
