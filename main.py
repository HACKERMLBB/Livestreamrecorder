import os
import asyncio
import threading
import glob
import json
import requests
import subprocess
import logging
from flask import Flask
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
import yt_dlp

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

TOKEN = "9293777822:AAFhroPKh2xjDdhRJx5aViivhiOyYH4Pmag"
CHANNEL_ID = "-1003855454152"
MIXDROP_API_KEY = "7XWBFLVG92gjsKnc"
MIXDROP_EMAIL = "mllegend249@gmail.com"
PORT = 10000

# ==============================
# 👇 YOUR LINKS HERE - EDIT THIS
# ==============================
LINKS = [ "https://chaturbate.com/juanita_tay",
    "https://chaturbate.com/skinny_laura",
    "https://chaturbate.com/aisha_funny",
"https://www.cam4.com/boby_brown2023",
"https://www.cam4.com/urmeltingpoint",
"https://www.cam4.com/yelsha_29",
"https://www.cam4.com/itastemypee",
"https://chaturbate.com/xxnewsweetasianxx",
"https://chaturbate.com/chlooee_",
"https://chaturbate.com/sexy_butterfly_1",
"https://chaturbate.com/gotoroom",
"https://chaturbate.com/hannaasweet",
"https://chaturbate.com/emily_greco",
"https://chaturbate.com/megann_williamss",
"https://chaturbate.com/gabriela_jak_",
"https://bongacams.com/Natashaa-",
"https://www.cam4.com/gelai20",
"https://www.cam4.com/meli_jones69_",
         "https://www.cam4.com/explodingpussy",
         "https://bongacams.com/EmySandoval",
         "https://bongacams.com/marianaxx",
    "https://bongacams.com/Lexy-tay",
    "https://www.cam4.com/violet_smileex",
         "https://bongacams.com/dakotamilf-hot",
         
         "https://www.camsoda.com/aliceluna",
         "https://www.camsoda.com/kinkyhousewifee",
         "https://www.camsoda.com/yessikabustamante",

"https://bongacams.com/tiny-couple",
         "https://chaturbate.com/annieberlin",
         "https://chaturbate.com/celestte_evans_1",
         "https://chaturbate.com/pucca7",
         "https://chaturbate.com/amelia_lov3",
         "https://bongacams.com/Pinayslut",
         "https://bongacams.com/pinaymaniac69",
         "https://chaturbate.com/_natasha18_",
         "https://chaturbate.com/_mishelle",
         "https://www.cam4.com/sexyaubrey",
         "https://www.cam4.com/Ohmysweetlips",
         "https://www.cam4.com/Hot_liza09",
         "https://www.cam4.com/mitsybunny",
         "https://www.cam4.com/Urfantacyjean",
         "https://www.cam4.com/emilysex_118",
         "https://www.cam4.com/Madamepearl777",
         "https://www.cam4.com/mia_xx1",
         "https://www.cam4.com/Imaray_1_",
         "https://www.cam4.com/Valen_Rosh",
         "https://www.cam4.com/la_diabla_1",
         "https://www.cam4.com/AFRODITA_69",
         "https://www.cam4.com/Tayrasiny",
         "https://www.cam4.com/Linda_Rouss",
         "https://www.cam4.com/Tiana_27",
         "https://www.cam4.com/Melly_whatson",
         "https://www.cam4.com/agata18_",
         "https://bongacams.com/Meegan",
         "https://bongacams.com/Kendalmiller",
         "https://www.cam4.com/karla_palacios",
         "https://www.cam4.com/londrax",
         
         


         
         
]
# ==============================

WATCH_FILE = "watchlist.json"
recording_tasks = {}
bot_app = None

app_web = Flask(__name__)

@app_web.route('/')
def home():
    return "🤖 Bot is Alive! ✨"

@app_web.route('/health')
def health():
    return "OK ✅", 200

@app_web.route('/ping')
def ping():
    return "Pong! 🏓 Bot Alive! ✨", 200

def run_web():
    app_web.run(host="0.0.0.0", port=PORT)

def load_watchlist():
    data = []
    seen = set()
    if os.path.exists(WATCH_FILE):
        try:
            with open(WATCH_FILE, 'r') as f:
                data = json.load(f)
                for item in data:
                    seen.add(item['url'])
        except:
            data = []
    # 👇 LINKS එකේ තියෙන ඒවාත් එකතු කරනවා
    for url in LINKS:
        if url and url not in seen and "example.com" not in url:
            data.append({'url': url, 'title': 'Live'})
            seen.add(url)
    return data

def save_watchlist(data):
    with open(WATCH_FILE, 'w') as f:
        json.dump(data, f, indent=2)

def get_m3u8_link(url):
    try:
        result = subprocess.run(
            ['yt-dlp', '-g', '--no-warnings', '--no-playlist',
             '-S', 'res:480', url],
            capture_output=True, text=True, timeout=30
        )
        out = result.stdout.strip()
        if not out:
            return None
        m3u8 = out.split('\n')[0]
        return m3u8 if m3u8.startswith('http') else None
    except:
        return None

def get_title(url):
    try:
        with yt_dlp.YoutubeDL({'quiet': True, 'no_warnings': True, 'noplaylist': True}) as ydl:
            info = ydl.extract_info(url, download=False)
            return info.get('title', 'Live'), info.get('thumbnail', None)
    except:
        return "Live", None

# ======================================================
# 🔥 MIXDROP UPLOAD - මේක විතරයි හදලා තියෙන්නේ ✅
# ======================================================
def upload_to_mixdrop(file_path):
    try:
        url = "https://ul.mixdrop.ag/api"
        with open(file_path, 'rb') as f:
            files = {'file': (os.path.basename(file_path), f)}
            data = {'email': MIXDROP_EMAIL, 'key': MIXDROP_API_KEY}
            r = requests.post(url, files=files, data=data, timeout=600)
            print(f"MixDrop Response: {r.text}")
            res = r.json()
            if res.get('success'):
                return f"https://mixdrop.ag/f/{res['result']['fileref']}"
            print(f"MixDrop Failed: {res}")
            return None
    except Exception as e:
        print(f"Upload Failed: {e}")
        return None

async def upload_part(bot, title, part_file, part_num):
    link = upload_to_mixdrop(part_file)
    try:
        with open(part_file, 'rb') as vid:
            await bot.send_video(
                chat_id=CHANNEL_ID,
                video=vid,
                caption=f"🎬 {title}\n\n📦 Part {part_num} ✨\n💾 45MB | 🔴 LIVE RECORD\n\n❤️ Enjoy! 🍿"
            )
    except Exception as e:
        print(f"Telegram Upload Failed: {e}")
        try:
            with open(part_file, 'rb') as doc:
                await bot.send_document(chat_id=CHANNEL_ID, document=doc, caption=f"🎬 {title} - 📦 Part {part_num} ✨")
        except:
            pass
    return link

async def record_live(url, title):
    part_num = 0
    mix_links = []
    fail_count = 0
    os.makedirs('downloads', exist_ok=True)
    print(f"🔴 Recording Started: {title}")

    if bot_app:
        try:
            await bot_app.bot.send_message(chat_id=CHANNEL_ID, text=f"🔴 LIVE STARTED! 🎬✨\n\n🎥 {title}\n\n⏺️ Auto Recording Started... 🚀\n📦 45MB Parts Coming Soon! 🍿\n⚡ Auto Reconnect: 3 Sec 🔄")
        except:
            pass

    while True:
        m3u8 = get_m3u8_link(url)
        if not m3u8:
            fail_count += 1
            print(f"⚠️ m3u8 Not Found! Retry {fail_count}/10 in 3 sec - {title}")
            if fail_count >= 10:
                print(f"🏁 Live Ended: {title}")
                break
            await asyncio.sleep(3)
            continue

        fail_count = 0
        part_num += 1
        safe_title = "".join(c for c in title if c.isalnum() or c in (' ', '-', '_')).strip()[:30]
        part_file = f"downloads/{safe_title}_part{part_num}.mp4"

        cmd = [
            'ffmpeg', '-y',
            '-reconnect', '1',
            '-reconnect_streamed', '1',
            '-reconnect_delay_max', '3',
            '-i', m3u8,
            '-fs', '45M',
            '-c', 'copy',
            '-bsf:a', 'aac_adtstoasc',
            part_file
        ]
        print(f"🎥 Recording Part {part_num}...")
        try:
            subprocess.run(cmd, capture_output=True, timeout=7200)
        except subprocess.TimeoutExpired:
            print(f"⏰ Part {part_num} Timeout")

        if not os.path.exists(part_file) or os.path.getsize(part_file) < 100000:
            print(f"⚠️ Part {part_num} Empty! Retrying in 3 sec... 🔄")
            if os.path.exists(part_file):
                try:
                    os.remove(part_file)
                except:
                    pass
            part_num -= 1
            await asyncio.sleep(3)
            continue

        link = await upload_part(bot_app.bot, title, part_file, part_num)
        if link:
            mix_links.append(link)

        try:
            os.remove(part_file)
        except:
            pass

        await asyncio.sleep(3)

    if bot_app:
        text = f"🏁 LIVE ENDED! 🎬✨\n\n🎥 {title}\n\n📦 Total Parts: {part_num} 📁\n💾 45MB Each\n\n"
        if mix_links:
            text += "🔗 MixDrop Links: 📥\n\n"
            for i, link in enumerate(mix_links, 1):
                text += f"▶️ Part {i}: {link}\n"
        text += "\n✨ Recording Complete! 🎉\n❤️ Thanks for Watching! 🍿"
        try:
            await bot_app.bot.send_message(chat_id=CHANNEL_ID, text=text)
        except:
            pass
    print(f"✅ Recording Finished: {title} - {part_num} Parts")

async def monitor_loop():
    await asyncio.sleep(10)
    while True:
        try:
            watchlist = load_watchlist()
            for item in watchlist:
                url = item['url']
                title = item.get('title', 'Live')
                if url in recording_tasks:
                    continue
                m3u8 = get_m3u8_link(url)
                if m3u8:
                    real_title, _ = get_title(url)
                    if real_title and real_title != "Live":
                        title = real_title
                    task = asyncio.create_task(record_live(url, title))
                    recording_tasks[url] = task
                    task.add_done_callback(lambda t, u=url: recording_tasks.pop(u, None))
        except Exception as e:
            print(f"Monitor Error: {e}")
        await asyncio.sleep(10)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message
    if not msg:
        return
    await msg.reply_text(
        "👋 Welcome! 🤖✨\n\n"
        "🎬 Cartoon Live Auto Record Bot! 🍿\n\n"
        "📋 Commands:\n"
        "➕ /add <link> - Add Site 📌\n"
        "📃 /list - List Sites 👀\n"
        "➖ /remove <link> - Remove Site 🗑️\n"
        "📺 /live - Check Live 🔴\n\n"
        "🔴 Live Started = Auto Record! ⏺️\n"
        "📦 45MB Parts = MixDrop + Channel! ☁️📢\n"
        "⚡ Broken? 3 Sec Auto Reconnect! 🔄\n"
        "🏁 Live End = Auto Stop! ✅\n\n"
        "🚀 Ready! Send /add to Start! ✨"
    )

async def add_site(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message
    if not msg or not context.args:
        await msg.reply_text("❌ Usage: /add <link> 📌\n\nEx: /add https://example.com/live 🔗")
        return
    url = context.args[0].strip()
    watchlist = load_watchlist()
    for item in watchlist:
        if item['url'] == url:
            await msg.reply_text("⚠️ Already Added! 👀")
            return
    title, _ = get_title(url)
    watchlist.append({'url': url, 'title': title})
    save_watchlist(watchlist)
    await msg.reply_text(f"✅ Added Successfully! 🎉\n\n🎬 {title}\n🔗 {url}\n\n🔴 Live Started = Auto Record! ⏺️✨")

async def list_sites(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message
    watchlist = load_watchlist()
    if not watchlist:
        await msg.reply_text("📭 No Sites Added Yet! 😅\n\n➕ /add <link> to Add! 📌")
        return
    text = "📋 Watchlist: 👀✨\n\n"
    for i, item in enumerate(watchlist, 1):
        status = "🔴 RECORDING ⏺️" if item['url'] in recording_tasks else "⚪ Waiting... 💤"
        text += f"{i}. 🎬 {item.get('title','Live')}\n{status}\n🔗 {item['url']}\n\n"
    await msg.reply_text(text)

async def remove_site(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message
    if not msg or not context.args:
        await msg.reply_text("❌ Usage: /remove <link> 🗑️")
        return
    url = context.args[0].strip()
    watchlist = load_watchlist()
    new_list = [x for x in watchlist if x['url'] != url]
    if len(new_list) == len(watchlist):
        await msg.reply_text("❌ Not Found! 😅")
        return
    save_watchlist(new_list)
    await msg.reply_text(f"✅ Removed! 🗑️\n🔗 {url}")

async def live_now(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message
    watchlist = load_watchlist()
    if not watchlist:
        await msg.reply_text("📭 Watchlist Empty! 😅")
        return
    await msg.reply_text("🔍 Checking Live... ⏳✨")
    text = "📺 Live Status: 👀\n\n"
    for item in watchlist:
        m3u8 = get_m3u8_link(item['url'])
        if m3u8:
            text += f"🔴 LIVE - 🎬 {item.get('title','Live')}\n"
        else:
            text += f"⚪ OFFLINE - 🎬 {item.get('title','Live')}\n"
    await msg.reply_text(text)

# ======================================================
# 👇 අලුතින් එකතු කරපු එක විතරයි - VIDEO -> CHANNEL
# ======================================================
async def handle_user_video(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message
    if not msg:
        return
    try:
        # Video එකක් විදියට එව්වොත්
        if msg.video:
            await context.bot.send_video(
                chat_id=CHANNEL_ID,
                video=msg.video.file_id,
                caption=None
            )
        # File එකක් විදියට එව්වොත් (Document video)
        elif msg.document and msg.document.mime_type and msg.document.mime_type.startswith('video'):
            await context.bot.send_document(
                chat_id=CHANNEL_ID,
                document=msg.document.file_id,
                caption=None
            )
        else:
            return
    except Exception as e:
        print(f"Video Forward Failed: {e}")

def main():
    global bot_app
    threading.Thread(target=run_web, daemon=True).start()
    app = ApplicationBuilder().token(TOKEN).build()
    bot_app = app
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("add", add_site))
    app.add_handler(CommandHandler("list", list_sites))
    app.add_handler(CommandHandler("remove", remove_site))
    app.add_handler(CommandHandler("live", live_now))
    # 👇 අලුතින් එකතු කරපු handler එක විතරයි
    app.add_handler(MessageHandler(filters.VIDEO | filters.Document.VIDEO, handle_user_video))
    print(f"🤖 Bot Started on Port {PORT}... ✨")
    loop = asyncio.get_event_loop()
    loop.create_task(monitor_loop())
    app.run_polling(drop_pending_updates=True, allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    asyncio.set_event_loop(asyncio.new_event_loop())
    main()
