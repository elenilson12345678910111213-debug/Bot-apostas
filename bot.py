import discord
import random
import os
import json
from datetime import datetime, timedelta
import threading
from http.server import BaseHTTPRequestHandler, HTTPServerimport discord
from discord.ext import commands



class H(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Bot online!")
    def log_message(self, *a):
        pass

def manter_vivo():
    porta = int(os.environ.get("PORT", 10000))
    HTTPServer(("0.0.0.0", porta), H).serve_forever()

threading.Thread(target=manter_vivo, daemon=True).start()

carteira = {}
ultimo_daily = {}

bot = commands.Bot(command_prefix="!", intents=discord.Intents.all())

@bot.event
async def on_ready():
    print(f"Bot online como {bot.user}")
    await bot.tree.sync()

@bot.command()
async def saldo(ctx):
    s = carteira.get(ctx.author.id, 1000)
    await ctx.send(f"{ctx.author.mention} 💰 Você tem **{s} coins**!")

@bot.command()
async def daily(ctx):
    agora = datetime.now()
    ultimo = ultimo_daily.get(ctx.author.id)
    if ultimo and (agora - ultimo).total_seconds() < 86400:
        await ctx.send("Você já pegou seu daily hoje! Volta amanhã.")
        return
    carteira[ctx.author.id] = carteira.get(ctx.author.id, 1000) + 500
    ultimo_daily[ctx.author.id] = agora
    await ctx.send(f"{ctx.author.mention} 🎁 Você ganhou **+500 coins** de daily! Saldo: {carteira[ctx.author.id]}")

@bot.command()
async def apostar(ctx, valor: int, escolha: str):
    escolha = escolha.lower()
    s = carteira.get(ctx.author.id, 1000)
    if valor <= 0:
        await ctx.send("Aposta tem que ser maior que 0!")
        return
    if valor > s:
        await ctx.send("Você não tem coins suficientes!")
        return
    resultado = random.choice(["cara", "coroa"])
    if escolha == resultado:
        carteira[ctx.author.id] = s + valor
        await ctx.send(f"🎉 Deu **{resultado}**! Você GANHOU +{valor} coins! Saldo: {carteira[ctx.author.id]}")
    else:
        carteira[ctx.author.id] = s - valor
        await ctx.send(f"😢 Deu **{resultado}**! Você PERDEU -{valor} coins! Saldo: {carteira[ctx.author.id]}")

@bot.command()
async def top(ctx):
    if not carteira:
        await ctx.send("Ninguém tem coins ainda!")
        return
    ranking = sorted(carteira.items(), key=lambda x: x[1], reverse=True)[:5]
    texto = "🏆 **TOP RICOS**\n"
    for i, (uid, valor) in enumerate(ranking, 1):
        user = await bot.fetch_user(uid)
        texto += f"{i}º {user.name} - {valor} coins\n"
    await ctx.send(texto)

bot.run(os.getenv("TOKEN"))
