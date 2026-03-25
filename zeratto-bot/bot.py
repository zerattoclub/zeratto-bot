import os
import re
import discord
from discord.ext import commands
from discord import app_commands
from urllib.parse import urlparse, urlencode, parse_qs, urlunsplit, urlencode
import urllib.parse

# ── Config ──────────────────────────────────────────────────────────────────
TOKEN       = os.environ["DISCORD_TOKEN"]
PROMO_CODE  = "d41ec17ad0258413"
CSSBUY_BASE = "https://www.cssbuy.com"

# Domínios que o bot deve detectar automaticamente no chat
WATCH_DOMAINS = [
    "1688.com", "taobao.com", "2.taobao.com", "weidian.com",
    "goofish.com", "xianyu.com", "cssbuy.com"
]

# ── Conversor ────────────────────────────────────────────────────────────────
def convert_link(raw: str) -> tuple[str | None, str | None]:
    """
    Converte um link para CSSBuy com promotionCode.
    Retorna (link_convertido, plataforma) ou (None, mensagem_de_erro).
    """
    raw = raw.strip()
    if not raw.startswith("http"):
        raw = "https://" + raw

    try:
        url = urllib.parse.urlparse(raw)
    except Exception:
        return None, "Link inválido."

    host = url.hostname or ""
    host = host.replace("www.", "")
    params = urllib.parse.parse_qs(url.query)

    def first(key):
        return params.get(key, [None])[0]

    result = None
    platform = None

    # ── 1688 ────────────────────────────────────────────────────────────────
    if "1688.com" in host:
        m = re.search(r"/offer/(\d+)\.html", url.path)
        if m:
            result = f"{CSSBUY_BASE}/item-1688-{m.group(1)}.html?promotionCode={PROMO_CODE}"
            platform = "1688"

    # ── Xianyu (2.taobao.com) ───────────────────────────────────────────────
    elif host == "2.taobao.com":
        item_id = first("id")
        if item_id:
            result = f"{CSSBUY_BASE}/item-xianyu-{item_id}.html?promotionCode={PROMO_CODE}"
            platform = "Xianyu"

    # ── Taobao ──────────────────────────────────────────────────────────────
    elif "taobao.com" in host:
        item_id = first("id")
        if item_id:
            result = f"{CSSBUY_BASE}/item-taobao-{item_id}.html?promotionCode={PROMO_CODE}"
            platform = "Taobao"

    # ── Weidian ─────────────────────────────────────────────────────────────
    elif "weidian.com" in host:
        item_id = first("itemID") or first("id")
        if item_id:
            result = f"{CSSBUY_BASE}/item-weidian-{item_id}.html?promotionCode={PROMO_CODE}"
            platform = "Weidian"

    # ── Xianyu / Goofish direto ─────────────────────────────────────────────
    elif "goofish.com" in host or "xianyu.com" in host:
        m = re.search(r"/item/(\d+)", url.path)
        if m:
            result = f"{CSSBUY_BASE}/item-xianyu-{m.group(1)}.html?promotionCode={PROMO_CODE}"
            platform = "Xianyu"
        else:
            item_id = first("id")
            if item_id:
                result = f"{CSSBUY_BASE}/item-xianyu-{item_id}.html?promotionCode={PROMO_CODE}"
                platform = "Xianyu"

    # ── CSSBuy (adicionar/trocar código) ────────────────────────────────────
    elif "cssbuy.com" in host:
        parsed = urllib.parse.urlparse(raw)
        q = urllib.parse.parse_qs(parsed.query, keep_blank_values=True)
        q["promotionCode"] = [PROMO_CODE]
        new_query = urllib.parse.urlencode({k: v[0] for k, v in q.items()})
        result = urllib.parse.urlunparse(parsed._replace(query=new_query))
        platform = "CSSBuy"

    if not result:
        return None, (
            "Não consegui extrair o ID do produto.\n"
            "Certifique-se de que o link é de: **1688, Taobao, Weidian, Xianyu ou CSSBuy**."
        )

    return result, platform


def extract_urls(text: str) -> list[str]:
    """Extrai todas as URLs de um texto."""
    return re.findall(r'https?://[^\s<>"\']+', text)


def is_watched_domain(url: str) -> bool:
    try:
        host = urllib.parse.urlparse(url).hostname or ""
        host = host.replace("www.", "")
        return any(d in host for d in WATCH_DOMAINS)
    except Exception:
        return False


# ── Embed builder ────────────────────────────────────────────────────────────
PLATFORM_EMOJI = {
    "1688":    "🏷️",
    "Taobao":  "🛍️",
    "Xianyu":  "♻️",
    "Weidian": "🏪",
    "CSSBuy":  "📦",
}

def build_embed(converted: str, platform: str, original: str) -> discord.Embed:
    emoji = PLATFORM_EMOJI.get(platform, "🔗")
    embed = discord.Embed(
        title=f"{emoji} Link CSSBuy com Cashback",
        description=f"**Plataforma:** `{platform}`\n\n🛒 [**Clique aqui para abrir no CSSBuy**]({converted})",
        color=0xFF3C5E,
    )
    embed.add_field(
        name="🔗 Link convertido",
        value=f"```{converted}```",
        inline=False,
    )
    embed.add_field(
        name="💰 Cashback",
        value=(
            "Depositado automaticamente após **1 mês** da compra,\n"
            "com o item em **No Armazém** ou **Enviado**."
        ),
        inline=False,
    )
    embed.set_footer(text="Zeratto Hub · Powered by CSSBuy")
    return embed


# ── Bot Setup ────────────────────────────────────────────────────────────────
intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)
tree = bot.tree


@bot.event
async def on_ready():
    await tree.sync()
    print(f"✅  {bot.user} online! Comandos sincronizados.")


# ── Slash command: /converter ────────────────────────────────────────────────
@tree.command(name="converter", description="Converte um link para CSSBuy com cashback")
@app_commands.describe(link="Cole aqui o link do produto (1688, Taobao, Weidian, Xianyu, CSSBuy)")
async def converter(interaction: discord.Interaction, link: str):
    await interaction.response.defer(ephemeral=False)

    converted, platform = convert_link(link)

    if not converted:
        embed = discord.Embed(
            title="❌ Não foi possível converter",
            description=platform,
            color=0xFF3C5E,
        )
        await interaction.followup.send(embed=embed)
        return

    embed = build_embed(converted, platform, link)
    await interaction.followup.send(embed=embed)


# ── Auto-detect links no chat ────────────────────────────────────────────────
@bot.event
async def on_message(message: discord.Message):
    if message.author.bot:
        return

    urls = extract_urls(message.content)
    watched = [u for u in urls if is_watched_domain(u)]

    for url in watched:
        converted, platform = convert_link(url)
        if converted and platform:
            embed = build_embed(converted, platform, url)
            await message.reply(embed=embed, mention_author=False)

    await bot.process_commands(message)


# ── Prefix command: !converter ───────────────────────────────────────────────
@bot.command(name="converter")
async def converter_prefix(ctx: commands.Context, *, link: str = ""):
    if not link:
        await ctx.reply("❗ Use: `!converter <link>`", mention_author=False)
        return

    converted, platform = convert_link(link)

    if not converted:
        embed = discord.Embed(
            title="❌ Não foi possível converter",
            description=platform,
            color=0xFF3C5E,
        )
        await ctx.reply(embed=embed, mention_author=False)
        return

    embed = build_embed(converted, platform, link)
    await ctx.reply(embed=embed, mention_author=False)


bot.run(TOKEN)
