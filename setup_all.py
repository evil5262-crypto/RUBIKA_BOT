import os, json

GROUPS_FILE = "groups.json"
BOT_FILE = "rubika_bot.py"
LINK = "https://rubika.ir/joing/BCCHCIBDH0TAFLWMGTZIELILNUISWURX"

# 1) ساخت groups.json
groups = [
    {
        "id": 1,
        "title": "ROOT | GAP",
        "link": LINK,
        "desc": "Join the official GAP group",
        "category": "general",
        "active": True,
        "clicks": 0,
        "created": "2026-12-25T00:00:00"
    }
]
json.dump(groups, open(GROUPS_FILE, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("✅ groups.json ساخته شد.")

# 2) ساخت group_panel.py
panel_code = '''import os, json, time
from datetime import datetime

GROUPS_FILE = "groups.json"

def load_groups():
    if os.path.exists(GROUPS_FILE):
        try:
            return json.load(open(GROUPS_FILE, "r", encoding="utf-8"))
        except Exception:
            return []
    return []

def save_groups(groups):
    json.dump(groups, open(GROUPS_FILE, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

def add_group(title, link, desc="", category="general"):
    groups = load_groups()
    groups.append({
        "id": len(groups) + 1, "title": title, "link": link, "desc": desc,
        "category": category, "active": True, "clicks": 0,
        "created": datetime.now().isoformat()
    })
    save_groups(groups)

def remove_group(gid):
    groups = [g for g in load_groups() if g["id"] != gid]
    save_groups(groups)

def toggle_group(gid):
    groups = load_groups()
    for g in groups:
        if g["id"] == gid: g["active"] = not g["active"]
    save_groups(groups)

def render_groups(only_active=True):
    groups = load_groups()
    if only_active:
        groups = [g for g in groups if g.get("active", True)]
    if not groups: return "📭 هنوز گروهی ثبت نشده."
    lines = ["📢 لیست گروه‌ها:"]
    for g in groups:
        lines.append(f"\\n{g['id']}. {g['title']}\\n   {g.get('desc','')}\\n   🔗 {g['link']}\\n   👆 کلیک‌ها: {g.get('clicks',0)}")
    return "\\n".join(lines)

_last_promo = {}
def should_show_promo(uid, cooldown_seconds=86400):
    now = time.time()
    if now - _last_promo.get(uid, 0) < cooldown_seconds: return False
    _last_promo[uid] = now
    return True

def promo_message():
    groups = [g for g in load_groups() if g.get("active", True)]
    if not groups: return None
    g = groups[0]
    return f"📢 {g['title']}\\n{g.get('desc','')}\\n\\n🔗 {g['link']}\\n\\n(برای دیدن همه گروه‌ها عدد 50 رو بفرست)"
'''
open("group_panel.py", "w", encoding="utf-8").write(panel_code)
print("✅ group_panel.py ساخته شد.")

# 3) اتصال به rubika_bot.py
if os.path.exists(BOT_FILE):
    src = open(BOT_FILE, "r", encoding="utf-8").read()
    
    if "import group_panel as gp" not in src:
        src = src.replace("from rubikabot.types import Message", "from rubikabot.types import Message\nimport group_panel as gp", 1)
        print("✅ import اضافه شد.")
        
    # افزودن شماره 50 به dispatch
    needle_50 = '    else:\n        message.answer("[SYSTEM] invalid module id")'
    rep_50 = '    elif num == 50:\n        message.answer(gp.render_groups())\n    else:\n        message.answer("[SYSTEM] invalid module id")'
    if "elif num == 50:" not in src and needle_50 in src:
        src = src.replace(needle_50, rep_50, 1)
        print("✅ ماژول 50 اضافه شد.")
        
    # افزودن تبلیغ و دستورات ادمین
    needle_main = "USER_ACTIVITY[uid].append(text)"
    rep_main = (
        "USER_ACTIVITY[uid].append(text)\n"
        "    if len(USER_ACTIVITY[uid]) % 10 == 0 and gp.should_show_promo(uid):\n"
        "        _p = gp.promo_message()\n"
        "        if _p: message.answer(_p)\n"
        "    if is_admin(message) and low.startswith('addgroup '):\n"
        "        _parts = text.split(' ', 2)\n"
        "        if len(_parts) >= 2:\n"
        "            gp.add_group(_parts[1], _parts[2] if len(_parts) > 2 else '')\n"
        "            message.answer(f'✅ گروه {_parts[1]} اضافه شد.')\n"
        "        return\n"
        "    if is_admin(message) and low.startswith('delgroup '):\n"
        "        try: gp.remove_group(int(text.split(' ', 1)[1])); message.answer('✅ حذف شد.')\n"
        "        except: message.answer('❌ فرمت: delgroup <id>')\n"
        "        return\n"
        "    if is_admin(message) and low.startswith('toggle '):\n"
        "        try: gp.toggle_group(int(text.split(' ', 1)[1])); message.answer('🔄 تغییر کرد.')\n"
        "        except: message.answer('❌ فرمت: toggle <id>')\n"
        "        return"
    )
    if "gp.should_show_promo" not in src and needle_main in src:
        src = src.replace(needle_main, rep_main, 1)
        print("✅ تبلیغ خودکار و دستورات ادمین اضافه شد.")
        
    open(BOT_FILE, "w", encoding="utf-8").write(src)
    print("✅ rubika_bot.py به‌روزرسانی شد.")
else:
    print("⚠️ rubika_bot.py پیدا نشد!")
