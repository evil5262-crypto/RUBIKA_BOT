import re

path = "rubika_bot.py"
src = open(path, "r", encoding="utf-8").read()

# 1) حذف کامل بلوک ماژول 48 (چالش روزانه) - هر چیزی بین elif num == 48 تا elif بعدی یا else
src = re.sub(
    r'    elif num == 48:.*?(?=    elif num ==|    else:\n        message\.answer\("\[SYSTEM\] invalid module id"\))',
    '',
    src,
    flags=re.DOTALL
)

# 2) افزودن بلوک جدید ماژول 48 (فارسی تمیز)
new_48 = '''    elif num == 48:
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
        )
'''
src = src.replace(
    '    else:\n        message.answer("[SYSTEM] invalid module id")',
    new_48 + '    else:\n        message.answer("[SYSTEM] invalid module id")',
    1
)

# 3) حذف کامل بلوک ماژول 28 (بازی حدس) و جایگزینی
src = re.sub(
    r'    elif num == 28:.*?(?=    elif num ==|    else:\n        message\.answer\("\[SYSTEM\] invalid module id"\))',
    '',
    src,
    flags=re.DOTALL
)

new_28 = '''    elif num == 28:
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
            message.answer("🎮 بازی حدس: هنوز محتوایی در آرشیو نیست.")
'''
src = src.replace(
    '    else:\n        message.answer("[SYSTEM] invalid module id")',
    new_28 + '    else:\n        message.answer("[SYSTEM] invalid module id")',
    1
)

# 4) تعویض پیام‌های قدیمی درست/غلط
src = re.sub(r'message\.answer\("\[DAILY_CHALLENGE: PASSED\] \+7"\)', 'message.answer("✅ آفرین! درست بود. +7 امتیاز گرفتی.")', src)
src = re.sub(r'message\.answer\("\[DAILY_CHALLENGE: FAILED\]"\)', 'message.answer("❌ اشتباه بود! دوباره تلاش کن.")', src)
src = re.sub(r'message\.answer\("\[GUESS_PROTOCOL: CORRECT\] \+5"\)', 'message.answer("✅ درست حدس زدی! +5 امتیاز گرفتی.")', src)
src = re.sub(r'message\.answer\("\[GUESS_PROTOCOL: WRONG\]"\)', 'message.answer("❌ اشتباه بود! دوباره تلاش کن.")', src)

# 5) حذف خطوط تکراری
lines = src.splitlines(keepends=True)
seen = set()
out = []
for l in lines:
    s = l.strip()
    if s in seen and s.startswith("message.answer("):
        continue
    if s:
        seen.add(s)
    out.append(l)
src = "".join(out)

open(path, "w", encoding="utf-8").write(src)
print("✅ بازنویسی کامل شد. تعداد خطوط:", len(src.splitlines()))
