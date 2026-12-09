import datetime
import json
import os
import random
import threading
import discord
from discord import app_commands
from discord.ext import commands, tasks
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

CONFIG_FILE = "daily_zodiac_config.json"
TW_TZ = datetime.timezone(datetime.timedelta(hours=8))
FOOTER_HINT = "💡 在訊息欄輸入 / 即可呼叫：/運勢、/塔羅、/星座、/每日星座、/問答"

# (等級, 說明, 顏色)
FORTUNES = [
    ("🌟 大吉", "諸事順遂，心想事成！適合大膽嘗試新計畫。", discord.Color.gold()),
    ("✨ 中吉", "平穩向上，保持耐心就能看到好結果。", discord.Color.teal()),
    ("🍀 小吉", "生活中有小確幸，多留意身邊的細節。", discord.Color.green()),
    ("☁️ 末吉", "凡事求穩不求快，先把手邊的事做好。", discord.Color.blurple()),
    ("⚡ 小凶", "今天容易粗心或遇到小阻礙，出門與做事多檢查兩遍。", discord.Color.orange()),
]

LUCKY_COLORS = [
    "星空紫", "奶油白", "薄荷綠", "櫻花粉", "深海藍",
    "琥珀金", "石墨黑", "珊瑚橘", "薰衣草灰", "霧霾藍"
]

FORTUNE_TIPS = [
    "今天適合把拖延的小任務收尾，會很有成就感。",
    "遇到選擇題時，相信第一直覺往往最準確。",
    "適度放慢步調、喝杯喜歡的飲料再出發。",
    "多留意身邊人的提醒，可能藏著關鍵資訊。",
    "保持好心情，好運會比想像中更快靠近。",
]

# (牌名, 正位解析, 逆位解析)
TAROT_CARDS = [
    (
        "愚者 (The Fool)",
        "新的開始、冒險精神、保持開放的心態，勇敢踏出第一步。",
        "魯莽行事、缺乏計畫、猶豫不決，行動前先看清腳下的路。",
    ),
    (
        "魔術師 (The Magician)",
        "資源充足、創造力爆發、掌握主導權，把想法化為現實的時機。",
        "溝通不良、能力受限、缺乏自信，別低估自己已經擁有的實力。",
    ),
    (
        "女祭司 (The High Priestess)",
        "直覺敏銳、冷靜觀察、適合靜下心思考，答案就在內心深處。",
        "情緒波動、忽略內心聲音、表面化，先別急著做重大決定。",
    ),
    (
        "女皇 (The Empress)",
        "豐盛滋養、創作靈感湧現、人際與生活氛圍溫馨和諧。",
        "過度付出、感到疲憊或缺乏動力，記得先照顧好自己的狀態。",
    ),
    (
        "皇帝 (The Emperor)",
        "秩序建立、理性決策、穩固根基，適合制定清楚的計畫與目標。",
        "過於固執、控制欲強或壓力太大，試著給自己一點彈性空間。",
    ),
    (
        "戀人 (The Lovers)",
        "和諧關係、重要抉擇、情感交流順暢，傾聽真實的心意。",
        "意見分歧、逃避選擇、關係失衡，需要坦誠溝通來釐清想法。",
    ),
    (
        "戰車 (The Chariot)",
        "意志堅定、克服困難、全力衝刺，朝目標前進的動力很強。",
        "失去方向、急躁失控、遇到瓶頸，先穩住節奏再重新出發。",
    ),
    (
        "力量 (The Strength)",
        "溫柔而堅定的內在力量、包容與耐心，能以柔克剛化解難題。",
        "自我懷疑、容易煩躁或精力透支，給自己多一點鼓勵與休息。",
    ),
    (
        "隱者 (The Hermit)",
        "獨處沉澱、自我對話、尋找深層方向，適合整理思緒與充電。",
        "過度封閉、感到孤單或鑽牛角尖，適度向外求助也很重要。",
    ),
    (
        "命運之輪 (Wheel of Fortune)",
        "轉機出現、好運降臨、順應變化，事情正往新的階段推進。",
        "計畫趕不上變化、暫時的停滯，保持彈性就能接住下一個機會。",
    ),
    (
        "星星 (The Star)",
        "希望重燃、靈感清晰、療癒與指引，對未來保持樂觀與信念。",
        "信心不足、覺得目標遙遠，先把眼前的小步驟做好就好。",
    ),
    (
        "太陽 (The Sun)",
        "明朗順利、活力滿滿、好消息與肯定，整體能量非常正向。",
        "樂觀過頭、忽略細節或短暫低潮，陽光仍在只是被雲遮了一下。",
    ),
]

YES_NO_ANSWERS = [
    ("☀️ 答案是肯定的", "能量與時機都站在你這邊，放心去做吧！", discord.Color.green()),
    ("🌤️ 傾向正向", "大方向是可行的，但細節還是要留意一下。", discord.Color.teal()),
    ("🌫️ 暫時不明朗", "現在變數還太多，建議先觀望、收集更多資訊。", discord.Color.light_grey()),
    ("🌙 先緩一緩", "目前還不是最佳時機，等狀態更穩再決定會更好。", discord.Color.purple()),
    ("⚡ 建議三思", "這件事可能會有阻力或不符合期待，多評估風險。", discord.Color.red()),
]

ZODIAC_LIST = [
    ("♈ 白羊座（3/21 - 4/19）", "白羊座", "火象星座｜行動力與熱情"),
    ("♉ 金牛座（4/20 - 5/20）", "金牛座", "土象星座｜穩健與質感"),
    ("♊ 雙子座（5/21 - 6/21）", "雙子座", "風象星座｜機智與好奇"),
    ("♋ 巨蟹座（6/22 - 7/22）", "巨蟹座", "水象星座｜細膩與守護"),
    ("♌ 獅子座（7/23 - 8/22）", "獅子座", "火象星座｜自信與光芒"),
    ("♍ 處女座（8/23 - 9/22）", "處女座", "土象星座｜專注與秩序"),
    ("♎ 天秤座（9/23 - 10/23）", "天秤座", "風象星座｜優雅與平衡"),
    ("♏ 天蠍座（10/24 - 11/22）", "天蠍座", "水象星座｜直覺與深邃"),
    ("♐ 射手座（11/23 - 12/21）", "射手座", "火象星座｜自由與探索"),
    ("♑ 摩羯座（12/22 - 1/19）", "摩羯座", "土象星座｜務實與遠見"),
    ("♒ 水瓶座（1/20 - 2/18）", "水瓶座", "風象星座｜靈感與獨特"),
    ("♓ 雙魚座（2/19 - 3/20）", "雙魚座", "水象星座｜浪漫與共感"),
]

ZODIAC_DAILY_ONE_LINER = [
    "靈感爆發，適合主動出擊爭取機會！",
    "貴人運佳，多和朋友或同學交流會有驚喜。",
    "步調穩健，把眼前的小事做好就大功告成。",
    "直覺很準，遇到選擇相信第一念頭。",
    "心情放鬆的一天，適合吃頓好的犒賞自己。",
    "效率超高，難題都能順利迎刃而解。",
    "人際互動順暢，真誠表達會特別加分。",
    "適合整理思緒與環境，好運隨之而來。",
    "小確幸降臨，留意身邊細微的美好。",
    "保持耐心不急躁，好消息正在路上。",
    "創造力十足，想到好點子快記下來。",
    "魅力值提升，自然做自己最吸引人。",
]

ZODIAC_LOVE_NOTES = [
    "真誠表達想法會讓彼此距離更近，別把心事全悶在心裡。",
    "適合輕鬆聊天或分享生活小事，自然互動最有魅力。",
    "給彼此一點空間與信任，感情會在穩定的節奏中升溫。",
    "有機會收到在意的人的訊息，保持愉快心情回應吧。",
    "先把自己照顧好、散發好狀態，自然會吸引同頻的人。",
]

ZODIAC_WORK_NOTES = [
    "思緒清晰、效率不錯，適合一口氣解決難度較高的任務。",
    "團隊合作或與同學討論時會有好點子，多交流很加分。",
    "按部就班把細節檢查一遍，能避免不必要的返工。",
    "靈感湧現的一天，想到什麼好主意記得馬上寫下來。",
    "進度稍微放慢沒關係，把基礎打穩比趕時間更重要。",
]

ZODIAC_MONEY_NOTES = [
    "理性消費的一天，買東西前先想三秒能省下一筆開銷。",
    "有機會發現划算的小優惠，或買到物超所值的好物。",
    "財務狀態平穩，適合整理一下近期的記帳與預算分配。",
    "避免衝動跟風購物，把錢花在真正能提升生活品質的地方。",
]

LUCKY_ITEMS = [
    "無線耳機", "手搖飲", "筆記本", "香氛護手霜", "保溫杯",
    "銀色飾品", "帆布袋", "太陽眼鏡", "造型鑰匙圈", "薄荷糖"
]


def load_config() -> dict:
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {"channels": [], "last_sent_date": ""}
    return {"channels": [], "last_sent_date": ""}


def save_config(data: dict):
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def get_tw_today() -> str:
    return datetime.datetime.now(TW_TZ).strftime("%Y-%m-%d")


def star_bar(score: int) -> str:
    return "★" * score + "☆" * (5 - score)


def draw_single_tarot():
    card_name, upright, reversed_desc = random.choice(TAROT_CARDS)
    is_upright = random.choice([True, False])
    position = "正位" if is_upright else "逆位"
    meaning = upright if is_upright else reversed_desc
    return f"**{card_name} — {position}**", meaning


def build_daily_zodiac_embed(date_str: str) -> discord.Embed:
    rng = random.Random(f"daily-all-{date_str}")
    unique_notes = rng.sample(ZODIAC_DAILY_ONE_LINER, k=len(ZODIAC_LIST))
    daily_results = []

    for (label, short_name, _), note in zip(ZODIAC_LIST, unique_notes):
        emoji_name = label.split("（")[0]
        score = rng.randint(2, 5)
        color = rng.choice(LUCKY_COLORS)
        daily_results.append((score, emoji_name, color, note))

    sorted_results = sorted(daily_results, key=lambda x: x[0], reverse=True)
    top_sign = sorted_results[0][1]

    embed = discord.Embed(
        title=f"🌟 {date_str} 每日 12 星座運勢總覽",
        description=f"👑 **今日好運王：{top_sign}**\n想看個人愛情／事業／財運詳解，請輸入 `/星座` 查詢！",
        color=discord.Color.gold(),
    )

    lines = []
    for score, emoji_name, color, note in daily_results:
        lines.append(f"**{emoji_name}**｜{star_bar(score)}｜幸運色：{color}\n└ {note}")

    embed.add_field(name="✨ 上半年星座（白羊～處女）", value="\n".join(lines[:6]), inline=False)
    embed.add_field(name="🌙 下半年星座（天秤～雙魚）", value="\n".join(lines[6:]), inline=False)
    embed.set_footer(text=FOOTER_HINT)
    return embed


@tasks.loop(time=datetime.time(hour=8, minute=0, tzinfo=TW_TZ))
async def daily_zodiac_task():
    today_str = get_tw_today()
    config = load_config()
    if config.get("last_sent_date") == today_str:
        return

    channels = config.get("channels", [])
    if not channels:
        return

    embed = build_daily_zodiac_embed(today_str)
    for ch_id in channels:
        channel = bot.get_channel(ch_id)
        if channel is not None:
            try:
                await channel.send(embed=embed)
            except Exception as e:
                print(f"發送每日星座到頻道 {ch_id} 失敗：{e}")

    config["last_sent_date"] = today_str
    save_config(config)


@bot.event
async def on_ready():
    synced = await bot.tree.sync()
    if not daily_zodiac_task.is_running():
        daily_zodiac_task.start()

    activity = discord.Activity(
        type=discord.ActivityType.playing,
        name="輸入 / 開始占卜",
    )
    await bot.change_presence(activity=activity)
    print(f"已登入為 {bot.user}，共同步 {len(synced)} 個斜線指令！")


@bot.event
async def on_message(message: discord.Message):
    if message.author.bot:
        return

    content = message.content.strip().lower()
    if content in ["占卜", "指令", "幫助", "!help", "/"]:
        await message.reply(
            "🔮 占卜指令都在斜線選單裡喔！\n"
            "請直接在下方訊息欄輸入 **`/`**，就會跳出 **`/運勢`、`/塔羅`、`/星座`、`/每日星座`、`/問答`** 可以點選～",
            mention_author=False,
        )
        return

    await bot.process_commands(message)


@bot.tree.command(name="設定每日星座頻道", description="設定每天早上 08:00 自動播報每日 12 星座運勢的頻道")
async def set_daily_zodiac_channel(interaction: discord.Interaction):
    config = load_config()
    channels = config.get("channels", [])
    ch_id = interaction.channel_id

    if ch_id in channels:
        channels.remove(ch_id)
        config["channels"] = channels
        save_config(config)
        await interaction.response.send_message(
            f"🔕 已取消在 <#{ch_id}> 每日早上 08:00 自動播報星座運勢。"
        )
    else:
        channels.append(ch_id)
        config["channels"] = channels
        save_config(config)
        await interaction.response.send_message(
            f"✅ 設定成功！之後每天台灣時間 **早上 08:00** 都會在 <#{ch_id}> 自動發送今日 12 星座運勢總覽。\n（再輸入一次此指令可取消自動播報）"
        )


@bot.tree.command(name="每日星座", description="查看今天 12 星座完整運勢總覽")
async def daily_horoscope(interaction: discord.Interaction):
    embed = build_daily_zodiac_embed(get_tw_today())
    await interaction.response.send_message(embed=embed)


@bot.tree.command(name="星座", description="查看單一星座今日詳細運勢（愛情、事業、財運）")
@app_commands.describe(星座="選擇你的星座")
@app_commands.choices(
    星座=[
        app_commands.Choice(name=label, value=name)
        for label, name, _ in ZODIAC_LIST
    ]
)
async def horoscope(interaction: discord.Interaction, 星座: str):
    tw_today = get_tw_today()
    rng = random.Random(f"{tw_today}-{interaction.user.id}-{星座}")

    zodiac_info = next((item for item in ZODIAC_LIST if item[1] == 星座), ZODIAC_LIST[0])
    display_label, short_name, trait = zodiac_info

    overall_score = rng.randint(3, 5)
    love_score = rng.randint(2, 5)
    work_score = rng.randint(3, 5)
    money_score = rng.randint(2, 5)

    other_signs = [z[1] for z in ZODIAC_LIST if z[1] != short_name]
    match_sign = rng.choice(other_signs)
    lucky_color = rng.choice(LUCKY_COLORS)
    lucky_item = rng.choice(LUCKY_ITEMS)

    love_text = rng.choice(ZODIAC_LOVE_NOTES)
    work_text = rng.choice(ZODIAC_WORK_NOTES)
    money_text = rng.choice(ZODIAC_MONEY_NOTES)

    embed = discord.Embed(
        title=f"✨ {display_label} 今日星座運勢",
        description=f"*{trait}*｜日期：{tw_today}",
        color=discord.Color.magenta(),
    )
    embed.add_field(
        name="📊 運勢指數",
        value=(
            f"整體：{star_bar(overall_score)}\n"
            f"愛情：{star_bar(love_score)}\n"
            f"事業／學業：{star_bar(work_score)}\n"
            f"財運：{star_bar(money_score)}"
        ),
        inline=False,
    )
    embed.add_field(name="💕 愛情運勢", value=love_text, inline=False)
    embed.add_field(name="📚 事業與學業", value=work_text, inline=False)
    embed.add_field(name="💰 財富指引", value=money_text, inline=False)
    embed.add_field(name="🤝 速配星座", value=match_sign, inline=True)
    embed.add_field(name="🎨 幸運色", value=lucky_color, inline=True)
    embed.add_field(name="🎒 幸運小物", value=lucky_item, inline=True)
    embed.set_footer(text=FOOTER_HINT)

    await interaction.response.send_message(embed=embed)


@bot.tree.command(name="運勢", description="抽取今日運勢籤詩、幸運色與開運建議")
async def fortune(interaction: discord.Interaction):
    level, desc, color = random.choice(FORTUNES)
    lucky_color = random.choice(LUCKY_COLORS)
    lucky_number = random.randint(1, 99)
    tip = random.choice(FORTUNE_TIPS)

    embed = discord.Embed(
        title=f"🔮 {interaction.user.display_name} 的今日運勢",
        description=f"**結果：{level}**\n{desc}",
        color=color,
    )
    embed.add_field(name="🎨 幸運色", value=lucky_color, inline=True)
    embed.add_field(name="🔢 幸運數字", value=str(lucky_number), inline=True)
    embed.add_field(name="💡 今日建議", value=tip, inline=False)
    embed.set_footer(text=FOOTER_HINT)
    await interaction.response.send_message(embed=embed)


@bot.tree.command(name="塔羅", description="針對一個問題抽塔羅牌（支援單張或過去・現在・未來）")
@app_commands.describe(
    問題="你想占卜的問題（選填）",
    牌陣="選擇單張牌或三張牌陣（預設為單張指引）",
)
@app_commands.choices(
    牌陣=[
        app_commands.Choice(name="單張指引（1張）", value="single"),
        app_commands.Choice(name="過去・現在・未來（3張）", value="three"),
    ]
)
async def tarot(
    interaction: discord.Interaction,
    問題: str = "近期整體指引",
    牌陣: str = "single",
):
    embed = discord.Embed(
        title="🃏 塔羅牌占卜結果",
        color=discord.Color.purple(),
    )
    embed.add_field(name="占卜問題", value=問題, inline=False)

    if 牌陣 == "three":
        positions = ["⏳ 過去", "📍 現在", "✨ 未來"]
        picked_cards = random.sample(TAROT_CARDS, k=3)
        for label, (card_name, upright, reversed_desc) in zip(positions, picked_cards):
            is_upright = random.choice([True, False])
            pos_text = "正位" if is_upright else "逆位"
            meaning = upright if is_upright else reversed_desc
            embed.add_field(
                name=f"{label}｜{card_name}（{pos_text}）",
                value=meaning,
                inline=False,
            )
    else:
        card_title, meaning = draw_single_tarot()
        embed.add_field(name="抽出的牌", value=card_title, inline=False)
        embed.add_field(name="牌義解析", value=meaning, inline=False)

    embed.set_footer(text=FOOTER_HINT)
    await interaction.response.send_message(embed=embed)


@bot.tree.command(name="問答", description="針對是非題進行占卜指引")
@app_commands.describe(問題="輸入你想問的是非題")
async def ask_yes_no(interaction: discord.Interaction, 問題: str):
    verdict, reason, color = random.choice(YES_NO_ANSWERS)
    embed = discord.Embed(
        title="🎱 靈感問答占卜",
        color=color,
    )
    embed.add_field(name="你的問題", value=問題, inline=False)
    embed.add_field(name="占卜指引", value=f"**{verdict}**\n{reason}", inline=False)
    embed.set_footer(text=FOOTER_HINT)
    await interaction.response.send_message(embed=embed)


TOKEN = os.getenv("DISCORD_TOKEN")
if not TOKEN:
    raise RuntimeError("找不到 DISCORD_TOKEN 環境變數，請先設定後再啟動機器人！")

bot.run(TOKEN)
