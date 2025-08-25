import discord
from discord import app_commands
from discord.ext import commands
import time
import random
import json
import os

TOKEN = "MTQwOTQ4NDE0NDE0NDAyMzYzNA.G6t9gq.xhuHdalWh9pyGcOFdm6kknG6v02B6OSUsh2NdU"  # Wstaw swój token
COOLDOWN = 15 * 60
OWNER_ID = 907304367995113534

# Pliki JSON
TOTAL_GEN_FILE = "total_gen.json"
USER_GEN_FILE = "user_gen.json"

# Wczytaj dane z pliku
def load_json(filename):
    if not os.path.exists(filename):
        return {}
    with open(filename, "r") as f:
        return json.load(f)

def save_json(filename, data):
    with open(filename, "w") as f:
        json.dump(data, f)

total_generated = load_json(TOTAL_GEN_FILE)
user_generated = load_json(USER_GEN_FILE)

def get_account(game):
    try:
        with open(f"{game}.txt", "r", encoding="utf-8") as f:
            lines = [line.strip() for line in f if line.strip()]
        if not lines:
            return None
        return random.choice(lines)
    except FileNotFoundError:
        return None

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)
last_used = {}

@bot.event
async def on_ready():
    await bot.tree.sync()
    print(f"✅ Zalogowano jako {bot.user}")

@bot.tree.command(name="gen", description="Wygeneruj konto do gry")
@app_commands.describe(game="Wpisz nazwę gry (np. fortnite)")
async def gen(interaction: discord.Interaction, game: str):
    user_id = str(interaction.user.id)
    now = time.time()

    game = game.lower()

    if game != "fortnite":
        await interaction.response.send_message("❌ Na razie dostępna tylko gra: fortnite", ephemeral=True)
        return

    # Cooldown
    if user_id != str(OWNER_ID) and user_id in last_used and now - last_used[user_id] < COOLDOWN:
        remaining = int((COOLDOWN - (now - last_used[user_id])) // 60)
        await interaction.response.send_message(f"⏳ Możesz generować za {remaining} minut.", ephemeral=True)
        return

    account = get_account(game)
    if not account:
        await interaction.response.send_message("❌ Brak dostępnych kont w pliku.", ephemeral=True)
        return

    # Wyślij konto na DM
    try:
        await interaction.user.send(
            f"✅ WYGNEROWANO KONTO {game.upper()}!\n\n"
            f"Twój login: ||{account}||\n"
            f"Miłej gry! 🎮"
        )
    except discord.Forbidden:
        await interaction.response.send_message(
            "❌ Nie mogę wysłać Ci wiadomości prywatnej! Włącz wiadomości prywatne.",
            ephemeral=True
        )
        return

    # Liczniki
    total_generated[game] = total_generated.get(game, 0) + 1
    user_generated[user_id] = user_generated.get(user_id, 0) + 1
    save_json(TOTAL_GEN_FILE, total_generated)
    save_json(USER_GEN_FILE, user_generated)
    last_used[user_id] = now

    # Format embed
    czas = time.strftime('%d.%m.%Y, %H:%M', time.localtime(now))

    embed = discord.Embed(
        title="✅ WYGENEROWANO KONTO FORTNITE!",
        description="",
        color=discord.Color.green()
    )
    embed.add_field(name="Użytkownik:", value=f"<@{user_id}>", inline=False)
    embed.add_field(name="Pomyślnie", value="Wygenerował konto **Fortnite**", inline=False)
    embed.add_field(name="Łącznie wygenerowano kont:", value=f"`{total_generated[game]}`", inline=False)
    embed.add_field(name="Wygenerowane konta przez użytkownika:", value=f"`{user_generated[user_id]}`", inline=False)
    embed.add_field(
        name="\u200b",
        value="> Aby wygenerować konto, \n"
              "\n"
              "wpisz na tym kanale:\n"
              "```!gen fortnite```",
        inline=False
    )
    embed.set_footer(text=f" • {czas}")

    await interaction.response.send_message(embed=embed)

bot.run(TOKEN)
