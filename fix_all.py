import os
import re

BOT_FILE = "rubika_bot.py"
src = open(BOT_FILE, "r", encoding="utf-8").read()

# 1) غیرفعال کردن پیام پیش‌فرض کتابخانه (پیام تکراری "پیام شما دریافت شد")
if "auto_reply = False" not in src:
    src = src.replace(
        "bot = Bot(token=TOKEN)",
        "bot = Bot(token=TOKEN)\ntry:\n    bot.auto_reply = False\nexcept Exception:\n    pass\ntry:\n    bot.send_welcome = False\nexcept Exception:\n    pass",
        1
    )

if "dp.auto_reply = False" not in src:
    src = src.replace(
        "dp = Dispatcher(bot)",
        "dp = Dispatcher(bot)\ntry:\n    dp.auto_reply = False\nexcept Exception:\n    pass",
        1
    )

# 2) زیباتر کردن چالش روزانه (ماژول 48) به فارسی
old_daily = '''    elif num == 48:
        challenge = load_json(DAILY_CHALLENGE_FILE, {})
        today = datetime.now().strftime("%Y-%m-%d")
        if challenge.get("date") != today:
            challenge = {"date": today, "word": random.choice(["root", "shell", "cipher", "ghost", "access"]), "reward": 7}
            save_json(DAILY_CHALLENGE_FILE, challenge)
        STATE[uid] = {"mode": "daily", "answer": challenge["word"]}
        message.answer(f"[DAILY_CHALLENGE]\\nscrambled: {' '.join(random.sample(challenge['word'], len(challenge['word'])))}\\nreward: {challenge['reward']}")'''

new_daily = '''    elif num == 48:
        challenge = load_json(DAILY_CHALLENGE_FILE, {})
        today = datetime.now().strftime("%Y-%m-%d")
        if challenge.get("date") != today:
            challenge = {"date": today, "word": random.choice(["root", "shell", "cipher", "ghost", "access"]), "reward": 7}
            save_json(DAILY_CHALLENGE_FILE, challenge)
        STATE[uid] = {"mode": "daily", "answer": challenge["word"]}
        w = challenge["word"]
        scrambled = "".join(random.sample(w, len(w)))
        message.answer(
            "🎯 چالش روزانه\\n"
            f"🔤 کلمه‌ی به‌هم‌ریخته: {scrambled}\\n"
            f"🏆 جایزه: {challenge['reward']} امتیاز\\n"
            "✍️ حدس خودت رو بفرست:"
        )'''

if "[DAILY_CHALLENGE]" in src:
    src = src.replace(old_daily, new_daily, 1)

# 3) زیباتر کردن جواب درست/غلط چالش روزانه
src = src.replace(
    'message.answer("[DAILY_CHALLENGE: PASSED] +7")',
    'message.answer("✅ آفرین! درست بود. +7 امتیاز گرفتی.")'
)
src = src.replace(
    'message.answer("[DAILY_CHALLENGE: FAILED]")',
    'message.answer("❌ اشتباه بود! دوباره تلاش کن.")'
)

# 4) زیباتر کردن بازی حدس (ماژول 28)
old_guess = '''    elif num == 28:
        items = get_list("gallery") + get_list("video") + get_list("music") + get_list("book")
        if items:
            it = random.choice(items)
            title = it.get("title", "untitled")
            scrambled = " ".join(random.sample(title, len(title)))
            STATE[uid] = {"mode": "guess", "answer": title}
            message.answer(f"[GUESS_PROTOCOL]\\n{scrambled}")
        else:
            message.answer("[GUESS_PROTOCOL] no data")'''

new_guess = '''    elif num == 28:
        items = get_list("gallery") + get_list("video") + get_list("music") + get_list("book")
        if items:
            it = random.choice(items)
            title = it.get("title", "untitled")
            scrambled = "".join(random.sample(title, len(title)))
            STATE[uid] = {"mode": "guess", "answer": title}
            message.answer(
                "🎮 بازی حدس\\n"
                f"🔤 عنوان به‌هم‌ریخته: {scrambled}\\n"
                "✍️ حدس خودت رو بفرست:"
            )
        else:
            message.answer("🎮 بازی حدس: هنوز محتوایی در آرشیو نیست.")'''

if "[GUESS_PROTOCOL]" in src:
    src = src.replace(old_guess, new_guess, 1)

# 5) زیباتر کردن جواب بازی حدس
src = src.replace(
    'message.answer("[GUESS_PROTOCOL: CORRECT] +5")',
    'message.answer("✅ درست حدس زدی! +5 امتیاز گرفتی.")'
)
src = src.replace(
    'message.answer("[GUESS_PROTOCOL: WRONG]")',
    'message.answer("❌ اشتباه بود! دوباره تلاش کن.")'
)

open(BOT_FILE, "w", encoding="utf-8").write(src)
print("✅ همه‌ی اصلاحات با موفقیت اعمال شد.")
