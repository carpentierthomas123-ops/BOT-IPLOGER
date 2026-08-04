import aiohttp
import os
import discord
from discord.ext import commands
from discord import app_commands
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("DISCORD_TOKEN")
OWNER_ID = 1528075228100427898
intents = discord.Intents.default()

bot = commands.Bot(
    command_prefix="!",
    intents=intents
)

bot_active = True


@bot.event
async def on_ready():
    print(f"Connecté en tant que {bot.user}")

    try:
        synced = await bot.tree.sync()
        print(f"{len(synced)} commandes synchronisées")
    except Exception as e:
        print(e)


@bot.tree.command(name="status", description="Voir le statut du bot")
async def status(interaction: discord.Interaction):

    texte = "🟢 Bot actif" if bot_active else "🔴 Bot désactivé"

    embed = discord.Embed(
        title="📊 Statut du bot",
        description=texte
    )

    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="enable", description="Activer le bot")
async def enable(interaction: discord.Interaction):

    global bot_active

    if interaction.user.id != OWNER_ID:
        await interaction.response.send_message(
            "❌ Tu n'es pas autorisé à utiliser cette commande.",
            ephemeral=True
        )
        return

    bot_active = True

    await interaction.response.send_message(
        "✅ Bot activé."
    )

@bot.tree.command(name="disable", description="Désactiver le bot")
async def disable(interaction: discord.Interaction):

    global bot_active

    if interaction.user.id != OWNER_ID:
        await interaction.response.send_message(
            "❌ Tu n'es pas autorisé à utiliser cette commande.",
            ephemeral=True
        )
        return

    bot_active = False

    await interaction.response.send_message(
        "🛑 Bot désactivé."
    )

@bot.tree.command(name="iplocation", description="Informations publiques sur une IP")
@app_commands.describe(ip="Adresse IP à vérifier")
async def iplocation(interaction: discord.Interaction, ip: str):

    if not bot_active:
        await interaction.response.send_message(
            "🛑 Le bot est désactivé.",
            ephemeral=True
        )
        return

    await interaction.response.defer()

    try:
        url = f"https://ipwho.is/{ip}"

        async with aiohttp.ClientSession() as session:
            async with session.get(url) as response:
                data = await response.json()

        if not data.get("success"):
            await interaction.followup.send(
                "❌ Adresse IP invalide ou introuvable."
            )
            return

        embed = discord.Embed(
            title="🌍 Localisation IP",
            description=f"Informations pour `{ip}`"
        )

        embed.add_field(
            name="Pays",
            value=data.get("country", "Inconnu"),
            inline=True
        )

        embed.add_field(
            name="Ville",
            value=data.get("city", "Inconnu"),
            inline=True
        )

        embed.add_field(
            name="Région",
            value=data.get("region", "Inconnu"),
            inline=True
        )

        embed.add_field(
            name="Organisation",
            value=data.get("connection", {}).get("org", "Inconnu"),
            inline=False
        )

        embed.add_field(
            name="Fuseau horaire",
            value=data.get("timezone", {}).get("id", "Inconnu"),
            inline=False
        )

        await interaction.followup.send(embed=embed)

    except Exception as e:
        await interaction.followup.send(
            f"❌ Erreur : {e}"
        )

bot.run(TOKEN)
