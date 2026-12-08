import os
import random
import threading
import discord
from discord import app_commands
from discord.ext import commands
from flask import Flask

app = Flask(__name__)

@app.route("/")
def home():
    return "Bot is alive!"

def run_web():
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)

threading.Thread(target=run_web, daemon=True).start()

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

FORTUNES = [
    ("🌟 大吉", "諸事順遂，心想事成！適合大膽嘗試新計畫。"),
    ("✨ 中吉", "平穩向上，保持耐心就能看到好結果。"),
    ("🍀 小吉", "生活中有小確幸，多留意身邊的細節。"),
    ("☁️ 末吉", "凡事求穩不求快，先把手邊的事做好。"),
    ("⚡ 小凶", "今天容易粗心或遇到小阻礙，出門與做事多檢查兩遍。"),
]

TAROT_CARDS = [
    ("愚者 (The Fool)", "正位：新的開始、冒險精神、保持開放的心態。", "逆位：魯莽行事、缺乏計畫、猶豫不決。"),
    ("魔術師 (The Magician)", "正位：資源充足、創造力爆發、掌握主導權。", "逆位：溝通不良、能力受限、缺乏自信。"),
    ("女祭司 (The High Priestess)", "正位：直覺敏銳、冷靜觀察、適合靜下心思考。", "逆位：情緒波動、忽略內心聲音、表面化。"),
    ("戀人 (The Lovers)", "正位：和諧關係、重要抉擇、情感交流順暢。", "逆位：意見分歧、逃避選擇、關係失衡。"),
    ("戰車 (The Chariot)", "正位：意志堅定、克服困難、全力衝刺。", "逆位：失去方向、急躁失控、遇到瓶頸。"),
    ("命運之輪 (Wheel of Fortune)", "正位：轉機出現、好運降臨、順應變化。", "逆位：計畫趕不上變化、暫時的停滯。"),
]

@bot.event
async def on_ready():
    synced = await bot.tree.sync()
    print(f"已登入為 {bot.user}，共同步 {len(synced)} 個斜線指令！")

@bot.tree.command(name="運勢", description="抽取今日運勢籤詩")
async def fortune(interaction: discord.Interaction):
    level, desc = random.choice(FORTUNES)
    embed = discord.Embed(
        title=f"🔮 {interaction.user.display_name} 的今日運勢",
        description=f"**結果：{level}**\n{desc}",
        color=discord.Color.gold()
    )
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="塔羅", description="針對一個問題抽一張塔羅牌")
@app_commands.describe(問題="你想占卜的問題（選填）")
async def tarot(interaction: discord.Interaction, 問題: str = "近期整體指引"):
    card_name, upright, reversed_desc = random.choice(TAROT_CARDS)
    is_upright = random.choice([True, False])
    meaning = upright if is_upright else reversed_desc

    embed = discord.Embed(
        title="🃏 塔羅牌占卜結果",
        color=discord.Color.purple()
    )
    embed.add_field(name="占卜問題", value=問題, inline=False)
    embed.add_field(name="抽出的牌", value=f"**{card_name}**", inline=False)
    embed.add_field(name="牌義解析", value=meaning, inline=False)
    await interaction.response.send_message(embed=embed)
import os

TOKEN = os.getenv("DISCORD_TOKEN")
if not TOKEN:
    raise RuntimeError("找不到 DISCORD_TOKEN 環境變數，請先設定後再啟動機器人！")

bot.run(TOKEN)
