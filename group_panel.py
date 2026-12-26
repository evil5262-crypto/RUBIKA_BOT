import os, json, time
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
        lines.append(f"\n{g['id']}. {g['title']}\n   {g.get('desc','')}\n   🔗 {g['link']}\n   👆 کلیک‌ها: {g.get('clicks',0)}")
    return "\n".join(lines)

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
    return f"📢 {g['title']}\n{g.get('desc','')}\n\n🔗 {g['link']}\n\n(برای دیدن همه گروه‌ها عدد 50 رو بفرست)"
