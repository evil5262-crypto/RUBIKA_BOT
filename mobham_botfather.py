import os
import json
import re
import asyncio
import time
import random
from datetime import datetime
from collections import defaultdict
from PIL import Image, ImageDraw, ImageFont

# ================== TOKEN ==================
BOT_TOKEN = os.environ.get("BOT_TOKEN", "").strip()
if not BOT_TOKEN and os.path.exists("bot_token.txt"):
    try:
        BOT_TOKEN = open("bot_token.txt", "r", encoding="utf-8").read().strip()
    except Exception:
        BOT_TOKEN = ""
if not BOT_TOKEN:
    BOT_TOKEN = input("🔑 توکن BotFather را وارد کنید: ").strip()
    if BOT_TOKEN:
        try:
            open("bot_token.txt", "w", encoding="utf-8").write(BOT_TOKEN)
        except Exception:
            pass

if not BOT_TOKEN:
    print("❌ توکن وارد نشد.")
    raise SystemExit(1)

# ================== CLIENT ==================
from attapy import Robot
bot = Robot(BOT_TOKEN)

SETTINGS_FILE = os.path.expanduser("~/group_settings_botfather.json")
GIF_FONT_PATH = "/data/data/com.termux/files/usr/share/fonts/TTF/DejaVuSans.ttf"

THEMES = {
    "default": {"bg": (10, 10, 20), "frame": (0, 255, 150), "text": (220, 255, 240), "sig": (0, 180, 120)},
    "matrix": {"bg": (0, 10, 0), "frame": (0, 255, 0), "text": (180, 255, 180), "sig": (0, 200, 0)},
    "cyberpunk": {"bg": (15, 0, 25), "frame": (255, 0, 200), "text": (255, 220, 255), "sig": (180, 0, 255)},
    "red_alert": {"bg": (25, 0, 0), "frame": (255, 40, 40), "text": (255, 200, 200), "sig": (200, 0, 0)},
    "ice": {"bg": (0, 15, 25), "frame": (0, 200, 255), "text": (220, 250, 255), "sig": (0, 150, 220)},
}
CURRENT_THEME = "matrix"
USER_THEMES = {}

GROUP_SETTINGS = defaultdict(lambda: {
    "bad_words": [],
    "anti_link": True,
    "anti_bad_word": True,
    "anti_username": True,
    "anti_forward": True,
    "anti_spam": True,
    "locked": False,
    "speak_mode": False,
    "welcome": True,
    "ban_on_link": True,
    "ban_on_bad_word": True,
    "max_warns": 2,
    "spam_threshold": 5,
    "gif_mode": False,
})

WARN_COUNTS = defaultdict(int)
SPAM_TIMESTAMPS = defaultdict(list)
STATE_BAD_WORD = {}
STATE_REMOVE_WORD = {}
LAST_MESSAGES = defaultdict(list)
gif_lock = asyncio.Lock()

def load_settings():
    if os.path.exists(SETTINGS_FILE):
        try:
            data = json.load(open(SETTINGS_FILE, "r", encoding="utf-8"))
            for k, v in data.items():
                GROUP_SETTINGS[k].update(v)
        except Exception as e:
            print(f"ERR load_settings: {e}")

def save_settings():
    try:
        data = {str(cid): dict(s) for cid, s in GROUP_SETTINGS.items()}
        json.dump(data, open(SETTINGS_FILE, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"ERR save_settings: {e}")

def get_user_theme(user_id):
    return USER_THEMES.get(str(user_id), CURRENT_THEME)

def get_font(size):
    for path in [
        GIF_FONT_PATH,
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/TTF/DejaVuSans.ttf",
    ]:
        try:
            return ImageFont.truetype(path, size)
        except Exception:
            continue
    return ImageFont.load_default()

def draw_matrix_background(draw, W, H, offset=0, theme=None):
    theme = theme or THEMES[CURRENT_THEME]
    draw.rectangle([0, 0, W, H], fill=theme["bg"])
    frame = theme["frame"]
    step = 26
    f_small = get_font(12)
    for x in range(0, W, step):
        for y in range(0, H, step):
            if random.random() < 0.35:
                alpha = random.randint(40, 140)
                col = (
                    min(255, frame[0] // 3 + alpha // 3),
                    min(255, frame[1] // 3 + alpha // 2),
                    min(255, frame[2] // 3 + alpha // 3),
                )
                yy = (y + offset) % H
                draw.text((x, yy), random.choice("01"), fill=col, font=f_small)

def make_card_image(text, quote=None, frame_index=0, theme_name=None, sender_name=None, path="frame.png"):
    theme = THEMES.get(theme_name or CURRENT_THEME, THEMES["matrix"])
    W, H = 640, 360
    img = Image.new("RGB", (W, H), theme["bg"])
    draw = ImageDraw.Draw(img)
    draw_matrix_background(draw, W, H, offset=frame_index * 12, theme=theme)
    draw.rectangle([10, 10, W - 10, H - 10], outline=theme["frame"], width=3)
    f_main = get_font(22)
    f_sig = get_font(14)
    draw.text((30, 60), (text or "")[:28], fill=theme["text"], font=f_main)
    if quote:
        draw.text((30, 120), (quote or "")[:36], fill=theme["sig"], font=f_sig)
    if sender_name:
        draw.text((30, H - 50), f"user: {sender_name}", fill=theme["sig"], font=f_sig)
    draw.text((30, H - 28), f"frame {frame_index}", fill=theme["frame"], font=f_sig)
    img.save(path)
    return img

async def make_neon_gif(text, quote=None, frames=6, duration=140, theme_name=None, sender_name=None, path=None):
    theme_name = theme_name or CURRENT_THEME
    if frames <= 1:
        return make_card_image(text, quote=quote, frame_index=0, theme_name=theme_name, sender_name=sender_name, path="secret.png")
    async with gif_lock:
        gif_frames = []
        for i in range(frames):
            frame_path = f"frame_{i}.png"
            make_card_image(text, quote=quote, frame_index=i, theme_name=theme_name, sender_name=sender_name, path=frame_path)
            gif_frames.append(Image.open(frame_path))
        gif_path = path or f"mobham_{int(time.time() * 1000)}.gif"
        gif_frames[0].save(gif_path, save_all=True, append_images=gif_frames[1:], duration=duration, loop=0, optimize=False)
        return gif_path

def menu_text():
    return (
        "[MOBHAM // SOROUSH BOT v6.0]\n"
        "── GROUP MANAGEMENT (ADMIN ONLY) ─────────\n"
        "1  ANTI_LINK        // ضد لینک\n"
        "2  ANTI_BAD_WORD    // ضد کلمه بد\n"
        "3  ANTI_USERNAME    // ضد یوزرنیم\n"
        "4  ANTI_FORWARD     // ضد فوروارد\n"
        "5  ANTI_SPAM        // ضد اسپم\n"
        "6  LOCK_GROUP       // قفل گروه\n"
        "7  SPEAK_MODE       // حالت صحبت\n"
        "8  WELCOME          // خوش‌آمدگویی\n"
        "9  WARN_USER        // اخطار کاربر\n"
        "10 BAN_USER         // بن کاربر\n"
        "11 DEL_MESSAGE      // حذف پیام\n"
        "12 GROUP_STATS      // آمار گروه\n"
        "13 SET_BAD_WORDS    // تنظیم کلمات بد\n"
        "14 ADMIN_LIST       // لیست ادمین‌ها\n"
        "15 ROOT_AUTH        // احراز ادمین\n"
        "16 GIF_LOOP         // شروع تبدیل مداوم به گیف\n"
        "17 GIF_MODE         // خاموش/روشن گیف\n"
        "18 DEL_LAST         // حذف آخرین پیام\n"
        "19 SET_THEME        // تغییر تم\n"
        "20 THEME_LIST       // لیست تم‌ها\n"
        "21 REMOVE_BAD_WORD  // حذف کلمه بد\n\n"
        "> send module id"
    )

async def send_reply(event, text):
    try:
        chat_id = getattr(event, "chat_id", None)
        if hasattr(event, "reply"):
            await event.reply(text)
        elif hasattr(event, "answer"):
            await event.answer(text)
        elif chat_id:
            await bot.send_message(chat_id, text)
    except Exception as e:
        print(f"[SEND_ERR] {e}")

async def delete_event(event):
    try:
        if hasattr(event, "delete"):
            await event.delete()
            return True
        if hasattr(event, "message_id") and hasattr(bot, "delete_message"):
            chat_id = getattr(event, "chat_id", None)
            if chat_id:
                await bot.delete_message(chat_id, event.message_id)
                return True
    except Exception as e:
        print(f"[DEL_ERR] {e}")
    return False

async def send_gif(chat_id, gif_path_or_img):
    try:
        if hasattr(bot, "send_animation"):
            await bot.send_animation(chat_id, gif_path_or_img)
            return True
        elif hasattr(bot, "send_document"):
            await bot.send_document(chat_id, gif_path_or_img, file_name="mobham.gif")
            return True
        elif hasattr(bot, "send_photo"):
            await bot.send_photo(chat_id, gif_path_or_img)
            return True
    except Exception as e:
        print(f"[GIF_ERR] {e}")
    return False

def extract_ids(event):
    chat_id = None
    uid = None
    for attr in ("chat_id", "peer_id", "from_id", "dialog_id"):
        if hasattr(event, attr):
            val = getattr(event, attr)
            if val is not None:
                if chat_id is None:
                    chat_id = val
                if uid is None:
                    uid = val
    if hasattr(event, "sender_id") and getattr(event, "sender_id"):
        uid = getattr(event, "sender_id")
    if hasattr(event, "chat") and getattr(event, "chat"):
        chat = getattr(event, "chat")
        if hasattr(chat, "id"):
            chat_id = chat.id
    if hasattr(event, "from_user") and getattr(event, "from_user"):
        u = getattr(event, "from_user")
        if hasattr(u, "id"):
            uid = u.id
    return str(chat_id or "unknown"), str(uid or "unknown")

async def is_group_admin(chat_id, user_id, event=None):
    """تشخیص ادمین گروه از طریق API یا ویژگی‌های رویداد"""
    # 1) ویژگی‌های مستقیم رویداد
    if event is not None:
        for attr in ("is_admin", "isAdmin"):
            if hasattr(event, attr) and getattr(event, attr):
                return True
        for sub in ("sender", "from_user", "user"):
            obj = getattr(event, sub, None)
            if obj is not None:
                for attr in ("is_admin", "isAdmin", "is_creator"):
                    if hasattr(obj, attr) and getattr(obj, attr):
                        return True
                role = getattr(obj, "role", None) or getattr(obj, "status", None)
                if role and str(role).lower() in ("creator", "administrator", "admin", "owner"):
                    return True
        role = getattr(event, "role", None) or getattr(event, "status", None)
        if role and str(role).lower() in ("creator", "administrator", "admin", "owner"):
            return True

    # 2) از طریق API
    try:
        member = None
        if hasattr(bot, "get_chat_member"):
            member = await bot.get_chat_member(chat_id, user_id)
        elif hasattr(bot, "getChatMember"):
            member = await bot.getChatMember(chat_id, user_id)
        if member is not None:
            status = getattr(member, "status", None) or getattr(member, "role", None)
            if status and str(status).lower() in ("creator", "administrator", "admin", "owner"):
                return True
            if hasattr(member, "is_admin") and getattr(member, "is_admin"):
                return True
    except Exception as e:
        print(f"[ADMIN_CHECK_ERR] {e}")

    return False


async def get_reply_target_id(event):
    """گرفتن آیدی کاربری که روی پیامش ریپلای شده"""
    try:
        if hasattr(event, "reply_to_message") and getattr(event, "reply_to_message"):
            rt = getattr(event, "reply_to_message")
            if hasattr(rt, "from_user") and getattr(rt.from_user):
                return getattr(rt.from_user, "id", None)
            if hasattr(rt, "sender_id"):
                return getattr(rt, "sender_id")
            if hasattr(rt, "from_id"):
                return getattr(rt, "from_id")
            if hasattr(rt, "user_id"):
                return getattr(rt, "user_id")
        if hasattr(event, "reply_to") and getattr(event, "reply_to"):
            rt = getattr(event, "reply_to")
            for attr in ("from_user", "sender_id", "from_id", "user_id"):
                if hasattr(rt, attr):
                    val = getattr(rt, attr)
                    if hasattr(val, "id"):
                        return val.id
                    return val
    except Exception as e:
        print(f"[REPLY_TARGET_ERR] {e}")
    return None

async def do_ban(chat_id, user_id):
    """تلاش برای بن کردن کاربر با متدهای مختلف"""
    methods = [
        ("ban_chat_member", (chat_id, user_id)),
        ("banChatMember", (chat_id, user_id)),
        ("kick_chat_member", (chat_id, user_id)),
        ("kickChatMember", (chat_id, user_id)),
    ]
    for name, args in methods:
        if hasattr(bot, name):
            try:
                await getattr(bot, name)(*args)
                return True, name
            except Exception as e:
                print(f"[BAN_ERR] {name}: {e}")
    return False, None

async def do_mute(chat_id, user_id):
    """تلاش برای سکوت کردن کاربر"""
    methods = [
        ("restrict_chat_member", (chat_id, user_id, {"can_send_messages": False})),
        ("restrictChatMember", (chat_id, user_id, {"can_send_messages": False})),
        ("mute_chat_member", (chat_id, user_id)),
        ("muteChatMember", (chat_id, user_id)),
    ]
    for name, args in methods:
        if hasattr(bot, name):
            try:
                await getattr(bot, name)(*args)
                return True, name
            except Exception as e:
                print(f"[MUTE_ERR] {name}: {e}")
    return False, None

async def main_handler(event):
    text = (getattr(event, "text", "") or "").strip()
    low = text.lower()
    chat_id, uid = extract_ids(event)
    settings = GROUP_SETTINGS[chat_id]

    LAST_MESSAGES[chat_id].append({"uid": uid, "text": text, "ts": datetime.now().isoformat()})
    if len(LAST_MESSAGES[chat_id]) > 50:
        LAST_MESSAGES[chat_id] = LAST_MESSAGES[chat_id][-50:]

    is_admin = await is_group_admin(chat_id, uid, event)

    # پردازش حذف کلمه بد
    if STATE_REMOVE_WORD.get(chat_id):
        if low in ["لغو", "cancel", "خروج"]:
            STATE_REMOVE_WORD.pop(chat_id, None)
            await send_reply(event, "[REMOVE_BAD_WORD] canceled")
            return
        word = text.strip()
        if word:
            if word in settings["bad_words"]:
                settings["bad_words"].remove(word)
                save_settings()
                await send_reply(event, f"[REMOVE_BAD_WORD] removed: {word}")
            else:
                await send_reply(event, f"[REMOVE_BAD_WORD] not found: {word}")
        STATE_REMOVE_WORD.pop(chat_id, None)
        return

    # پردازش افزودن کلمات بد (با فاصله)
    if STATE_BAD_WORD.get(chat_id):
        if low in ["لغو", "cancel", "خروج", "cancel_bad_words"]:
            STATE_BAD_WORD.pop(chat_id, None)
            await send_reply(event, "[SET_BAD_WORDS] canceled")
            return
        words = [w.strip() for w in text.split() if w.strip()]
        if words:
            settings["bad_words"].extend(words)
            save_settings()
            await send_reply(event, f"[BAD_WORDS] added: {', '.join(words)}")
        STATE_BAD_WORD.pop(chat_id, None)
        return

    # پردازش دستورات متنی بن و سکوت (فقط ادمین)
    if is_admin:
        ban_triggers = ["بن", "ban", "بند", "بند کن"]
        mute_triggers = ["سکوت", "mute", "سکوت کن", "خفه"]
        if low in ban_triggers or any(low == t for t in ban_triggers):
            target_id = await get_reply_target_id(event)
            if not target_id:
                await send_reply(event, "[BAN] reply to a user's message")
                return
            ok, method = await do_ban(chat_id, target_id)
            if ok:
                await send_reply(event, f"[BAN] user {target_id} banned via {method}")
            else:
                await send_reply(event, "[BAN] failed: method not supported by API")
            return
        if low in mute_triggers or any(low == t for t in mute_triggers):
            target_id = await get_reply_target_id(event)
            if not target_id:
                await send_reply(event, "[MUTE] reply to a user's message")
                return
            ok, method = await do_mute(chat_id, target_id)
            if ok:
                await send_reply(event, f"[MUTE] user {target_id} muted via {method}")
            else:
                await send_reply(event, "[MUTE] failed: method not supported by API")
            return

    # منو و همه دستورات مدیریتی فقط برای ادمین
    if low in ["menu", "منو"]:
        if not is_admin:
            await send_reply(event, "[ACCESS DENIED] admin only")
            return
        await send_reply(event, menu_text())
        return

    if text.isdigit():
        if not is_admin:
            await send_reply(event, "[ACCESS DENIED] admin only")
            return
        num = int(text)
        if num == 1:
            settings["anti_link"] = not settings["anti_link"]; save_settings()
            await send_reply(event, f"[ANTI_LINK] {'ON' if settings['anti_link'] else 'OFF'}")
        elif num == 2:
            settings["anti_bad_word"] = not settings["anti_bad_word"]; save_settings()
            await send_reply(event, f"[ANTI_BAD_WORD] {'ON' if settings['anti_bad_word'] else 'OFF'}")
        elif num == 3:
            settings["anti_username"] = not settings["anti_username"]; save_settings()
            await send_reply(event, f"[ANTI_USERNAME] {'ON' if settings['anti_username'] else 'OFF'}")
        elif num == 4:
            settings["anti_forward"] = not settings["anti_forward"]; save_settings()
            await send_reply(event, f"[ANTI_FORWARD] {'ON' if settings['anti_forward'] else 'OFF'}")
        elif num == 5:
            settings["anti_spam"] = not settings["anti_spam"]; save_settings()
            await send_reply(event, f"[ANTI_SPAM] {'ON' if settings['anti_spam'] else 'OFF'}")
        elif num == 6:
            settings["locked"] = not settings["locked"]; save_settings()
            await send_reply(event, f"[LOCK_GROUP] {'ON' if settings['locked'] else 'OFF'}")
        elif num == 7:
            settings["speak_mode"] = not settings["speak_mode"]; save_settings()
            await send_reply(event, f"[SPEAK_MODE] {'ON' if settings['speak_mode'] else 'OFF'}")
        elif num == 8:
            settings["welcome"] = not settings["welcome"]; save_settings()
            await send_reply(event, f"[WELCOME] {'ON' if settings['welcome'] else 'OFF'}")
        elif num == 9:
            WARN_COUNTS[uid] += 1
            await send_reply(event, f"[WARN] user={uid} count={WARN_COUNTS[uid]}/{settings['max_warns']}")
        elif num == 10:
            await send_reply(event, f"[BAN] user={uid}")
        elif num == 11:
            deleted = await delete_event(event)
            await send_reply(event, f"[DEL_MESSAGE] {'deleted' if deleted else 'not supported'}")
        elif num == 12:
            await send_reply(event, f"[GROUP_STATS]\nanti_link: {settings['anti_link']}\nanti_spam: {settings['anti_spam']}\nlocked: {settings['locked']}\ngif_mode: {settings['gif_mode']}\ntheme: {get_user_theme(uid)}")
        elif num == 13:
            await send_reply(event, "[SET_BAD_WORDS] send words separated by comma")
        elif num == 14:
            await send_reply(event, "[ADMIN_LIST] use API to fetch admins")
        elif num == 15:
            await send_reply(event, "[ROOT_AUTH] admin check is automatic via API")
        elif num == 16:
            settings["gif_mode"] = True
            save_settings()
            theme = get_user_theme(uid)
            gif = await make_neon_gif(text, frames=6, duration=140, theme_name=theme, sender_name=uid)
            ok = await send_gif(chat_id, gif)
            await send_reply(event, f"[GIF_MODE] ON (loop active)\n[MAKE_GIF] {'sent' if ok else 'failed'} theme={theme}\n> send STOP to disable")
        elif num == 17:
            settings["gif_mode"] = not settings["gif_mode"]
            save_settings()
            await send_reply(event, f"[GIF_MODE] {'ON' if settings['gif_mode'] else 'OFF'}")
        elif num == 18:
            deleted = await delete_event(event)
            await send_reply(event, f"[DEL_LAST] {'deleted' if deleted else 'not supported'}")
        elif num == 19:
            await send_reply(event, f"[SET_THEME] send: theme <name>\navailable: {', '.join(THEMES.keys())}")
        elif num == 20:
            await send_reply(event, "[THEME_LIST]\n" + "\n".join(THEMES.keys()))
        elif num == 21:
            STATE_REMOVE_WORD[chat_id] = True
            await send_reply(event, "[REMOVE_BAD_WORD] send the word to remove")
        else:
            await send_reply(event, "[SYSTEM] invalid module id")
        return

    if low in ["stop", "off", "0"]:
        if not is_admin:
            return
        settings["gif_mode"] = False
        save_settings()
        await send_reply(event, "[GIF_MODE] OFF")
        return

    if low.startswith("theme "):
        if not is_admin:
            return
        name = low.split(" ", 1)[1].strip()
        if name in THEMES:
            USER_THEMES[uid] = name
            await send_reply(event, f"[THEME] set to {name}")
        else:
            await send_reply(event, f"[THEME] invalid. available: {', '.join(THEMES.keys())}")
        return

    if low in THEMES:
        if not is_admin:
            return
        USER_THEMES[uid] = low
        await send_reply(event, f"[THEME] set to {low}")
        return

    # اگر حالت GIF خودکار فعال است و ادمین قبلاً روشنش کرده، روی همه پیام‌ها اعمال شود
    if settings["gif_mode"] and text and not text.startswith("/"):
        await delete_event(event)
        theme = get_user_theme(uid)
        gif = await make_neon_gif(text, frames=6, duration=140, theme_name=theme, sender_name=uid)
        await send_gif(chat_id, gif)
        return

    # محدودیت‌های خودکار گروه (فقط اگر ادمین قبلاً فعال کرده باشد)
    if settings["anti_link"] and re.search(r"https?://|t\.me|splus\.ir", text, re.I):
        await send_reply(event, "[ANTI_LINK] link detected")
        return

    if settings["anti_bad_word"]:
        low = text.lower()
        for w in settings["bad_words"]:
            if w and w.lower() in low:
                await delete_event(event)
                await send_reply(event, f"[ANTI_BAD_WORD] word={w} deleted")
                return

    if settings["anti_username"] and "@" in text:
        await send_reply(event, "[ANTI_USERNAME] username detected")
        return

    if settings["anti_spam"]:
        now = datetime.now().timestamp()
        SPAM_TIMESTAMPS[uid].append(now)
        SPAM_TIMESTAMPS[uid] = [t for t in SPAM_TIMESTAMPS[uid] if now - t < 10]
        if len(SPAM_TIMESTAMPS[uid]) >= settings["spam_threshold"]:
            await send_reply(event, f"[ANTI_SPAM] user={uid} spamming")
            return

    if settings["welcome"] and low in ["سلام", "hi", "hello"]:
        await send_reply(event, f"[WELCOME] خوش آمدی {uid}")
        return

    if settings["locked"] and not text.startswith("/"):
        return

    if settings["speak_mode"]:
        await send_reply(event, "[SPEAK_MODE] active")

load_settings()

def register_handler():
    if hasattr(bot, "on_message"):
        @bot.on_message()
        async def _wrap(event):
            await main_handler(event)
        return
    if hasattr(bot, "message_handler"):
        @bot.message_handler()
        async def _wrap(event):
            await main_handler(event)
        return

async def run_bot():
    print("[BOOT] Mobham Soroush Bot v6.0 starting...")
    register_handler()
    try:
        await bot.poll()
    except TypeError:
        try:
            await bot.start()
        except Exception as e:
            print(f"[START_ERR] {e}")
            import traceback
            traceback.print_exc()
    except Exception as e:
        print(f"[POLL_ERR] {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(run_bot())
