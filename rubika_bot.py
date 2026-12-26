import os
import json
import time
import random
import hashlib
import base64
import binascii
import threading
import socket
from datetime import datetime
from collections import defaultdict
import requests
from rubikabot import Bot, Dispatcher, Router
from rubikabot.types import Message
import group_panel as gp

SITE_URL = "https://root-site.evil5262.workers.dev"
MASTER_KEY = "Lakposht5262@@"
ADMINS_FILE = "admins.json"
SCORES_FILE = "scores.json"
SUBSCRIBERS_FILE = "subscribers.json"
AUDIT_LOG = "audit.log"
VAULT_DB = "vault.db"
MESSAGES_VAULT = "messages.dat"
SUSPICIOUS_WORDS = ["hack", "admin", "password", "exploit", "root", "sudo", "token"]
AI_ENDPOINT = SITE_URL + "/api/ai"
IDS_REPORT_FILE = "ids_report.json"
DAILY_CHALLENGE_FILE = "daily_challenge.json"

TOKEN = os.environ.get("RUBIKA_TOKEN", "").strip()
if not TOKEN:
    TOKEN = input("RUBIKA_TOKEN: ").strip()

bot = Bot(token=TOKEN)
try:
    bot.auto_reply = False
except Exception:
    pass
try:
    bot.send_welcome = False
except Exception:
    pass
dp = Dispatcher(bot)
try:
    dp.auto_reply = False
except Exception:
    pass
router = Router()

STATE = {}
ACTIVE_TASKS = defaultdict(dict)
USER_ACTIVITY = defaultdict(list)

# --- تایمر خودکار ارسال لینک گروه هر 10 دقیقه ---
def _auto_send_group_link():
    import time as _t
    while True:
        _t.sleep(600)  # 10 دقیقه
        try:
            promo = gp.promo_message()
            if not promo:
                continue
            active_users = list(USER_ACTIVITY.keys())
            for u in active_users:
                try:
                    bot.send_message(u, promo)
                except Exception:
                    pass
        except Exception as e:
            print("[AUTO_GROUP_LINK ERR]", e)

if "_auto_send_group_link_thread" not in globals():
    import threading as _th
    _auto_send_group_link_thread = _th.Thread(target=_auto_send_group_link, daemon=True)
    _auto_send_group_link_thread.start()

LAST_MESSAGE = {}

def load_json(path, default):
    if os.path.exists(path):
        try:
            return json.load(open(path, "r", encoding="utf-8"))
        except Exception:
            return default
    return default

def save_json(path, data):
    json.dump(data, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

def get_user_id(message):
    return str(getattr(message, "sender_id", getattr(message, "from_id", "unknown")))

def load_admins():
    return set(load_json(ADMINS_FILE, []))

def save_admins(admins):
    save_json(ADMINS_FILE, list(admins))

def is_admin(message):
    return get_user_id(message) in load_admins()

def add_score(uid, amount=1):
    scores = load_json(SCORES_FILE, {})
    scores[uid] = scores.get(uid, 0) + amount
    save_json(SCORES_FILE, scores)

def log_audit(uid, action):
    with open(AUDIT_LOG, "a", encoding="utf-8") as f:
        f.write(f"{datetime.now().isoformat()} | {uid} | {action}\n")

def get_list(content_type):
    try:
        r = requests.get(f"{SITE_URL}/api/list?type={content_type}", timeout=10)
        data = r.json()
        return data if isinstance(data, list) else []
    except Exception as e:
        print(f"ERR get_list: {e}")
        return []

def get_content_count():
    return {t: len(get_list(t)) for t in ["gallery", "video", "music", "book"]}

def xor_encrypt(text, key="ROOTKEY"):
    return base64.b64encode(bytes([ord(c) ^ ord(key[i % len(key)]) for i, c in enumerate(text)])).decode()

def xor_decrypt(enc, key="ROOTKEY"):
    try:
        data = base64.b64decode(enc)
        return "".join(chr(b ^ ord(key[i % len(key)])) for i, b in enumerate(data))
    except Exception:
        return ""

def menu_text():
    return (
        "[ROOT-SEC CONSOLE // v5.3.0]\n"
        "[UPLINK: ESTABLISHED] [NODE: CF-EDGE]\n"
        "[USER: UNVERIFIED] [CLEARANCE: GUEST]\n\n"
        "── CORE MODULES ─────────────\n"
        "1  AUTH_HANDSHAKE        // احراز نشست\n"
        "2  MANUAL_INDEX          // راهنما\n"
        "3  NODE_ENDPOINT         // آدرس گره\n"
        "4  TELEMETRY_SUMMARY     // خلاصه آمار\n"
        "5  MEDIA_ARCHIVE:GALLERY // آرشیو تصویر\n"
        "6  MEDIA_ARCHIVE:VIDEO   // آرشیو ویدیو\n"
        "7  MEDIA_ARCHIVE:AUDIO   // آرشیو صدا\n"
        "8  MEDIA_ARCHIVE:DOCS    // آرشیو سند\n"
        "9  KEEPALIVE_PROBE       // تست اتصال\n"
        "10 SYSTEM_CLOCK          // ساعت سیستم\n\n"
        "── DEEP / RESTRICTED ────────\n"
        "11 SHELL_ACCESS          // دسترسی شل [ADMIN]\n"
        "12 GHOST_PROTOCOL        // حالت خودتخریبی\n"
        "13 ENCRYPTED_VAULT       // گاوصندوق رمز\n"
        "14 IDENTITY_HASH         // اثر انگشت نشست\n"
        "15 PURGE_LOGS   [ADMIN]  // پاکسازی لاگ\n"
        "16 EDGE_RECON            // رادار گره (LOOP)\n"
        "17 CIPHER_TRANSCODER     // مبدل رمز\n"
        "18 PERSONA_OVERRIDE      // تغییر هویت\n"
        "19 CTF_CHALLENGE         // چالش رمزگشایی\n"
        "20 INTRUSION_MONITOR     // رصد نفوذ (LOOP)\n"
        "21 LIVE_TELEMETRY        // داشبورد زنده (LOOP)\n"
        "22 DEEP_QUERY            // جستجوی عمیق\n"
        "23 RANDOM_SELECT         // انتخاب تصادفی\n"
        "24 OPERATOR_PROFILE      // پروفایل کاربر\n"
        "25 RANK_TABLE            // جدول رتبه\n"
        "26 SCHEDULE_ALERT        // یادآور\n"
        "27 COUNTDOWN             // تایمر معکوس (LOOP)\n"
        "28 GUESS_PROTOCOL        // بازی حدس\n"
        "29 DAILY_DIGEST          // خلاصه روزانه\n"
        "30 ADMIN_CONSOLE  [ROOT] // کنسول مدیریت\n\n"
        "── ADVANCED / v5 ────────────\n"
        "31 TRACE_USER            // ردیابی کاربر\n"
        "32 HIDDEN_PROFILE        // پروفایل مخفی\n"
        "33 ACTIVITY_LOG          // لاگ فعالیت [ADMIN]\n"
        "34 AI_FALLBACK           // پاسخ هوشمند\n"
        "35 PORT_SCAN             // اسکن پورت/دامنه\n"
        "36 WHOIS_LITE            // اطلاعات دامنه\n"
        "37 OTP_AUTH              // غیرفعال شد\n"
        "38 VAULT_STORE           // ذخیره در گاوصندوق\n"
        "39 VAULT_KEYS            // لیست کلیدها [ADMIN]\n"
        "40 IDS_V2                // رصد نفوذ پیشرفته\n"
        "41 IDS_REPORT            // گزارش هشدارها [ADMIN]\n"
        "42 SELF_DESTRUCT  [ROOT] // خودتخریبی کامل\n"
        "43 WEB_DASHBOARD         // لینک داشبورد وب\n"
        "44 BEHAVIOR_FINGERPRINT  // اثر انگشت رفتاری\n"
        "45 CRON_SCHEDULE  [ADMIN]// زمان‌بند داخلی\n"
        "46 MESSAGE_VAULT         // آرشیو پیام‌ها\n"
        "47 READ_VAULT     [ADMIN]// خواندن آرشیو\n"
        "48 DAILY_CHALLENGE       // چالش روزانه\n\n"
        "> send module id\n"
        "> send STOP to terminate active loops"
    )

def stop_all_tasks(uid, message=None):
    tasks = ACTIVE_TASKS.get(uid, {})
    for name, data in list(tasks.items()):
        data["event"].set()
    ACTIVE_TASKS[uid] = {}
    if message:
        message.answer("[SYSTEM] all active modules terminated.")

def stop_task(uid, name, message=None):
    tasks = ACTIVE_TASKS.get(uid, {})
    if name in tasks:
        tasks[name]["event"].set()
        del tasks[name]
        if message:
            message.answer(f"[{name}: TERMINATED]")
    elif message:
        message.answer("[SYSTEM] module not active.")

def start_loop_task(uid, name, func, interval, message):
    if name in ACTIVE_TASKS.get(uid, {}):
        message.answer(f"[{name}: ALREADY ACTIVE]")
        return
    stop_event = threading.Event()

    def runner():
        try:
            func(message, uid)
        except Exception as e:
            print(f"[{name}] init err: {e}")
        while not stop_event.wait(interval):
            try:
                func(message, uid)
            except Exception as e:
                print(f"[{name}] loop err: {e}")

    t = threading.Thread(target=runner, daemon=True)
    t.start()
    ACTIVE_TASKS[uid][name] = {"event": stop_event, "thread": t}
    message.answer(f"[{name}: ACTIVE] interval={interval}s\n> send STOP to terminate")

def dashboard_func(message, uid):
    c = get_content_count()
    message.answer(
        "[LIVE_TELEMETRY]\n"
        f"gallery: {c['gallery']}\n"
        f"video: {c['video']}\n"
        f"audio: {c['music']}\n"
        f"docs: {c['book']}\n"
        f"timestamp: {datetime.now().strftime('%H:%M:%S')}"
    )

def recon_func(message, uid):
    try:
        t0 = time.time()
        r = requests.get(SITE_URL, timeout=10)
        lat = int((time.time() - t0) * 1000)
        message.answer(
            "[EDGE_RECON]\n"
            f"status: {r.status_code}\n"
            f"latency: {lat}ms\n"
            f"cf-ray: {r.headers.get('CF-Ray','N/A')}"
        )
    except Exception as e:
        message.answer(f"[EDGE_RECON: FAILED] {e}")

def ids_func(message, uid):
    message.answer(
        "[INTRUSION_MONITOR]\n"
        "status: ACTIVE\n"
        f"last_scan: {datetime.now().strftime('%H:%M:%S')}\n"
        f"anomalies: {len(load_json(IDS_REPORT_FILE, []))}"
    )

def countdown_func(message, uid):
    info = ACTIVE_TASKS[uid].get("COUNTDOWN", {})
    end_ts = info.get("end_ts")
    if not end_ts:
        return
    remaining = int(end_ts - time.time())
    if remaining <= 0:
        message.answer("[COUNTDOWN] time expired.")
        stop_task(uid, "COUNTDOWN")
        return
    message.answer(f"[COUNTDOWN] {remaining}s remaining")

def dispatch_number(message, num, uid):
    restricted = (11, 15, 16, 20, 21, 30, 33, 39, 41, 42, 45, 47)
    if num in restricted and not is_admin(message):
        message.answer("[ACCESS DENIED] root clearance required")
        return

    if num == 1:
        message.answer("[AUTH_HANDSHAKE] session initialized.\n> send module id")
    elif num == 2:
        message.answer(menu_text())
    elif num == 3:
        message.answer(f"[NODE_ENDPOINT] {SITE_URL}")
    elif num == 4:
        c = get_content_count()
        message.answer(f"[TELEMETRY_SUMMARY]\ngallery:{c['gallery']}\nvideo:{c['video']}\naudio:{c['music']}\ndocs:{c['book']}")
    elif num in (5, 6, 7, 8):
        t = {5: "gallery", 6: "video", 7: "music", 8: "book"}[num]
        title = {5: "GALLERY", 6: "VIDEO", 7: "AUDIO", 8: "DOCS"}[num]
        items = get_list(t)
        if not items:
            message.answer(f"[{title}: EMPTY]")
        else:
            text = f"[{title}]\n" + "\n".join(
                f"{i}. {it.get('title') or 'untitled'}\n{SITE_URL}{it.get('url','')}"
                for i, it in enumerate(items[:10], 1)
            )
            message.answer(text)
    elif num == 9:
        message.answer("[KEEPALIVE_PROBE] pong")
    elif num == 10:
        message.answer(f"[SYSTEM_CLOCK] {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    elif num == 11:
        STATE[uid] = {"mode": "terminal"}
        message.answer("[SHELL_ACCESS: GRANTED]\nroot@evil5262:~#\nallowed: scan | netstat | whoami | ls | cat | sudo | exit")
    elif num == 12:
        STATE[uid] = {"ghost": True}
        message.answer("[GHOST_PROTOCOL: ON] outbound messages will be redacted")
    elif num == 13:
        STATE[uid] = {"mode": "vault"}
        message.answer("[ENCRYPTED_VAULT: LOCKED]\nprovide session key:")
    elif num == 14:
        fp = hashlib.sha256(uid.encode()).hexdigest()
        message.answer(f"[IDENTITY_HASH] {fp[:16]}...\ntrust: {random.randint(10,99)}%\nstatus: MONITORED")
    elif num == 15:
        code = str(random.randint(100000, 999999))
        STATE[uid] = {"mode": "nuke", "code": code}
        message.answer(f"[PURGE_LOGS: PENDING]\nconfirmation token: {code}")
    elif num == 16:
        start_loop_task(uid, "EDGE_RECON", recon_func, 20, message)
    elif num == 17:
        STATE[uid] = {"mode": "encode"}
        message.answer("[CIPHER_TRANSCODER] send text")
    elif num == 18:
        STATE[uid] = {"mode": "persona"}
        message.answer("[PERSONA_OVERRIDE] choose: dark | ghost | ai")
    elif num == 19:
        STATE[uid] = {"mode": "ctf"}
        message.answer("[CTF_CHALLENGE] decode: " + base64.b64encode(b"ROOT_FLAG").decode())
    elif num == 20:
        start_loop_task(uid, "INTRUSION_MONITOR", ids_func, 10, message)
    elif num == 21:
        start_loop_task(uid, "LIVE_TELEMETRY", dashboard_func, 30, message)
    elif num == 22:
        STATE[uid] = {"mode": "search"}
        message.answer("[DEEP_QUERY] send keyword")
    elif num == 23:
        items = []
        for t in ["gallery", "video", "music", "book"]:
            items.extend(get_list(t))
        if items:
            it = random.choice(items)
            message.answer(f"[RANDOM_SELECT]\n{it.get('title','untitled')}\n{SITE_URL}{it.get('url','')}")
        else:
            message.answer("[RANDOM_SELECT] archive empty")
    elif num == 24:
        scores = load_json(SCORES_FILE, {})
        message.answer(f"[OPERATOR_PROFILE] uid={uid}\nscore={scores.get(uid,0)}")
    elif num == 25:
        scores = load_json(SCORES_FILE, {})
        top = sorted(scores.items(), key=lambda x: x[1], reverse=True)[:10]
        message.answer("[RANK_TABLE]\n" + "\n".join(f"{i}. {u} -> {s}" for i, (u, s) in enumerate(top, 1)))
    elif num == 26:
        STATE[uid] = {"mode": "remind"}
        message.answer("[SCHEDULE_ALERT] format: 10m text")
    elif num == 27:
        STATE[uid] = {"mode": "countdown_input"}
        message.answer("[COUNTDOWN] send duration (e.g. 60s)")
    elif num == 29:
        subs = load_json(SUBSCRIBERS_FILE, [])
        if uid not in subs:
            subs.append(uid)
            save_json(SUBSCRIBERS_FILE, subs)
            message.answer("[DAILY_DIGEST] subscribed")
        else:
            message.answer("[DAILY_DIGEST] already subscribed")
    elif num == 30:
        message.answer(
            "[ADMIN_CONSOLE: OPEN]
"
            f"active_tasks: {len(ACTIVE_TASKS.get(uid, {}))}
"
            f"total_scores: {len(load_json(SCORES_FILE, {}))}
"
            f"subscribers: {len(load_json(SUBSCRIBERS_FILE, []))}
"
            "status: operational"
        )
    elif num == 31:
        acts = USER_ACTIVITY.get(uid, [])
        last = acts[-1] if acts else "none"
        message.answer(f"[TRACE_USER]\nuid: {uid}\nsessions: {len(acts)}\nlast_action: {last}\nstatus: TRACKED")
    elif num == 32:
        fp = hashlib.sha256(uid.encode()).hexdigest()
        trust = random.randint(10, 99)
        status = "TRUSTED" if trust > 70 else ("FLAGGED" if trust < 30 else "MONITORED")
        message.answer(f"[HIDDEN_PROFILE]\nfp: {fp[:24]}...\ntrust: {trust}%\nstatus: {status}")
    elif num == 33:
        lines = []
        if os.path.exists(AUDIT_LOG):
            lines = open(AUDIT_LOG, encoding="utf-8").readlines()[-20:]
        message.answer("[ACTIVITY_LOG]\n" + ("".join(lines) if lines else "no entries"))
    elif num == 34:
        STATE[uid] = {"mode": "ai"}
        message.answer("[AI_FALLBACK] online. send query.")
    elif num == 35:
        try:
            ip = socket.gethostbyname("root-site.evil5262.workers.dev")
            ports = []
            for p in (80, 443):
                s = socket.socket()
                s.settimeout(2)
                if s.connect_ex((ip, p)) == 0:
                    ports.append(f"{p}/tcp open")
                s.close()
            message.answer(f"[PORT_SCAN]\nhost: {ip}\n" + ("\n".join(ports) if ports else "no open ports"))
        except Exception as e:
            message.answer(f"[PORT_SCAN: FAILED] {e}")
    elif num == 36:
        try:
            ip = socket.gethostbyname("root-site.evil5262.workers.dev")
            message.answer(f"[WHOIS_LITE]\nhost: root-site.evil5262.workers.dev\nip: {ip}\nregistrar: cloudflare")
        except Exception as e:
            message.answer(f"[WHOIS_LITE: FAILED] {e}")
    elif num == 37:
        message.answer("[OTP_AUTH: DISABLED]")
    elif num == 38:
        STATE[uid] = {"mode": "vault_store"}
        message.answer("[VAULT_STORE] send key=value")
    elif num == 39:
        db = load_json(VAULT_DB, {})
        message.answer("[VAULT_KEYS]\n" + ("\n".join(db.keys()) if db else "empty"))
    elif num == 40:
        STATE[uid] = {"ids": True}
        message.answer("[IDS_V2: ACTIVE] monitoring input stream")
    elif num == 41:
        reports = load_json(IDS_REPORT_FILE, [])
        text = "\n".join(f"{r.get('ts')} | {r.get('uid')} | {r.get('word')}" for r in reports[-20:])
        message.answer("[IDS_REPORT]\n" + (text if text else "no alerts"))
    elif num == 42:
        STATE[uid] = {"mode": "self_destruct"}
        message.answer("[SELF_DESTRUCT: ARMED]\nsend DESTROY-ALL to confirm")
    elif num == 43:
        message.answer(f"[WEB_DASHBOARD]\n{SITE_URL}/dashboard")
    elif num == 44:
        acts = USER_ACTIVITY.get(uid, [])
        freq = len(acts)
        sig = hashlib.sha256("".join(acts[-5:]).encode()).hexdigest()[:16]
        message.answer(f"[BEHAVIOR_FINGERPRINT]\nfreq: {freq}\nsig: {sig}\npattern: {'rapid' if freq > 10 else 'normal'}")
    elif num == 45:
        STATE[uid] = {"mode": "cron"}
        message.answer("[CRON_SCHEDULE] format: 60s text")
    elif num == 46:
        msg = message.text or ""
        open(MESSAGES_VAULT, "a", encoding="utf-8").write(xor_encrypt(msg) + "\n")
        message.answer("[MESSAGE_VAULT] stored")
    elif num == 47:
        lines = []
        if os.path.exists(MESSAGES_VAULT):
            lines = [xor_decrypt(l.strip()) for l in open(MESSAGES_VAULT, encoding="utf-8").readlines()[-20:]]
        message.answer("[READ_VAULT]\n" + ("\n".join(lines) if lines else "empty"))
    elif num == 48:
        challenge = load_json(DAILY_CHALLENGE_FILE, {})
        today = datetime.now().strftime("%Y-%m-%d")
        if challenge.get("date") != today:
            challenge = {"date": today, "word": random.choice(["root", "shell", "cipher", "ghost", "access"]), "reward": 7}
            save_json(DAILY_CHALLENGE_FILE, challenge)
        STATE[uid] = {"mode": "daily", "answer": challenge["word"]}
        w = challenge["word"]
        scrambled = "".join(random.sample(w, len(w)))
            "🎯 چالش روزانه\n"
            f"🔤 کلمه‌ی به‌هم‌ریخته: {scrambled}\n"
            f"🏆 جایزه: {challenge['reward']} امتیاز\n"
            "✍️ حدس خودت رو بفرست:"
        )
    elif num == 28:
        items = get_list("gallery") + get_list("video") + get_list("music") + get_list("book")
        if items:
            it = random.choice(items)
            title = it.get("title", "untitled")
            scrambled = "".join(random.sample(title, len(title)))
            STATE[uid] = {"mode": "guess", "answer": title}
                "🎮 بازی حدس\n"
                f"🔤 عنوان به‌هم‌ریخته: {scrambled}\n"
                "✍️ حدس خودت رو بفرست:"
            )
        else:
            message.answer("🎮 بازی حدس: هنوز محتوایی در آرشیو نیست.")
    else:
        message.answer("[SYSTEM] invalid module id")

def handle_terminal(message, cmd, uid):
    if cmd == "exit":
        STATE[uid] = {}
        message.answer("[SHELL_ACCESS: CLOSED]")
    elif cmd == "whoami":
        message.answer(f"[whoami] uid={uid} role={'admin' if is_admin(message) else 'guest'}")
    elif cmd == "scan":
        message.answer("[scan] 80/tcp open\n443/tcp open\n[scan done]")
    elif cmd == "netstat":
        message.answer("[netstat] ESTABLISHED 443 -> root-site\nLISTEN 0.0.0.0:22")
    elif cmd.startswith("ls"):
        message.answer("/root/secret.txt\n/root/.token\n/etc/shadow")
    elif cmd.startswith("cat"):
        message.answer(base64.b64encode(b"FLAG{root_secret_1337}").decode())
    elif cmd == "sudo su":
        if is_admin(message):
            message.answer("[ROOT ACCESS GRANTED]")
        else:
            message.answer("[ACCESS DENIED]")
    else:
        message.answer("[shell] command not found")

def handle_ctf(message, text, uid):
    if text == "ROOT_FLAG":
        STATE[uid] = {}
        add_score(uid, 10)
        message.answer("[CTF_CHALLENGE: PASSED] +10 score")
    else:
        message.answer("[CTF_CHALLENGE: FAILED]")

def handle_search(message, query):
    results = []
    for t in ["gallery", "video", "music", "book"]:
        for it in get_list(t):
            if query.lower() in (it.get("title", "") or "").lower():
                results.append(f"{it.get('title')} -> {SITE_URL}{it.get('url','')}")
    message.answer("[DEEP_QUERY]\n" + ("\n".join(results[:10]) if results else "no match"))

def parse_duration(s):
    s = s.strip().lower()
    if s.endswith("s"): return int(s[:-1])
    if s.endswith("m"): return int(s[:-1]) * 60
    if s.endswith("h"): return int(s[:-1]) * 3600
    return 0

def handle_remind(message, text, uid):
    parts = text.split(" ", 1)
    if len(parts) != 2:
        return
    dur, msg = parts
    sec = parse_duration(dur)
    if not sec:
        message.answer("[SCHEDULE_ALERT] invalid duration")
        return
    message.answer(f"[SCHEDULE_ALERT: SET] {dur}")
    threading.Timer(sec, lambda: bot.send_message(uid, f"[SCHEDULE_ALERT] {msg}")).start()

def handle_countdown_input(message, text, uid):
    sec = parse_duration(text)
    if not sec:
        message.answer("[COUNTDOWN] invalid duration")
        return
    ACTIVE_TASKS[uid]["COUNTDOWN"] = {"end_ts": time.time() + sec, "event": threading.Event()}
    STATE[uid] = {}
    start_loop_task(uid, "COUNTDOWN", countdown_func, 1, message)

def handle_vault(message, text, uid):
    if text == "ROOT-1337":
        STATE[uid] = {}
        message.answer(f"[ENCRYPTED_VAULT: OPEN] {SITE_URL}/vip")
    else:
        message.answer("[ENCRYPTED_VAULT: DENIED]")

def handle_persona(message, text, uid):
    if text in ["dark", "ghost", "ai"]:
        STATE[uid] = {"persona": text}
        message.answer(f"[PERSONA_OVERRIDE: {text.upper()}]")
    else:
        message.answer("[PERSONA_OVERRIDE] invalid")

def handle_encode(message, text, uid):
    b64 = base64.b64encode(text.encode()).decode()
    hx = binascii.hexlify(text.encode()).decode()
    message.answer(f"[CIPHER_TRANSCODER]\nbase64: {b64}\nhex: {hx}")
    STATE[uid] = {}

def handle_vault_store(message, text, uid):
    if "=" not in text:
        message.answer("[VAULT_STORE] format: key=value")
        return
    k, v = text.split("=", 1)
    db = load_json(VAULT_DB, {})
    db[k.strip()] = xor_encrypt(v.strip())
    save_json(VAULT_DB, db)
    STATE[uid] = {}
    message.answer(f"[VAULT_STORE: SAVED] key={k.strip()}")

def handle_cron(message, text, uid):
    parts = text.split(" ", 1)
    if len(parts) != 2:
        return
    dur, msg = parts
    sec = parse_duration(dur)
    if not sec:
        message.answer("[CRON_SCHEDULE] invalid duration")
        return
    message.answer(f"[CRON_SCHEDULE: SET] {dur}")
    def loop():
        while True:
            time.sleep(sec)
            try:
                bot.send_message(uid, f"[CRON_ALERT] {msg}")
            except Exception:
                pass
    threading.Thread(target=loop, daemon=True).start()
    STATE[uid] = {}

def handle_ai(message, text, uid):
    message.answer(f"[AI_FALLBACK] echo: {text}")
    STATE[uid] = {}

@router.message()
def main_handler(message: Message):
    uid = get_user_id(message)
    _txt = (message.text or "").strip()
    _now = time.time()
    _key = (uid, _txt)
    if _key in LAST_MESSAGE and _now - LAST_MESSAGE[_key] < 1.5:
        return
    LAST_MESSAGE[_key] = _now
    text = (message.text or "").strip()
    low = text.lower()
    USER_ACTIVITY[uid].append(text)


    # یادآوری خودکار هر 10 پیام (یک بار در روز)
    if len(USER_ACTIVITY[uid]) > 1 and len(USER_ACTIVITY[uid]) % 10 == 0 and gp.should_show_promo(uid, 86400):
        _p = gp.promo_message()
        if _p:
            message.answer(_p)

    if len(USER_ACTIVITY[uid]) % 10 == 0 and gp.should_show_promo(uid):
        _p = gp.promo_message()
        if _p: message.answer(_p)
    if is_admin(message) and low.startswith('addgroup '):
        _parts = text.split(' ', 2)
        if len(_parts) >= 2:
            gp.add_group(_parts[1], _parts[2] if len(_parts) > 2 else '')
            message.answer(f'✅ گروه {_parts[1]} اضافه شد.')
        return
    if is_admin(message) and low.startswith('delgroup '):
        try: gp.remove_group(int(text.split(' ', 1)[1])); message.answer('✅ حذف شد.')
        except: message.answer('❌ فرمت: delgroup <id>')
        return
    if is_admin(message) and low.startswith('toggle '):
        try: gp.toggle_group(int(text.split(' ', 1)[1])); message.answer('🔄 تغییر کرد.')
        except: message.answer('❌ فرمت: toggle <id>')
        return

    if text == MASTER_KEY:
        admins = load_admins()
        admins.add(uid)
        save_admins(admins)
        message.answer("[AUTH: ROOT]\nclearance granted. all modules unlocked.")
        return

    if low in ["stop", "off", "exit", "quit", "0"]:
        stop_all_tasks(uid, message)
        STATE[uid] = {}
        return

    if low.startswith("stop "):
        target = low.split(" ", 1)[1].strip()
        name_map = {"16": "EDGE_RECON", "20": "INTRUSION_MONITOR", "21": "LIVE_TELEMETRY", "27": "COUNTDOWN"}
        stop_task(uid, name_map.get(target, target), message)
        return

    if text == "DESTROY-ALL" and is_admin(message):
        stop_all_tasks(uid)
        for f in [ADMINS_FILE, SCORES_FILE, SUBSCRIBERS_FILE, AUDIT_LOG, VAULT_DB, MESSAGES_VAULT, IDS_REPORT_FILE, DAILY_CHALLENGE_FILE]:
            try:
                os.remove(f)
            except Exception:
                pass
        message.answer("[SELF_DESTRUCT: COMPLETE]\nall traces purged.")
        return

    mode = STATE.get(uid, {}).get("mode")

    if mode == "terminal":
        handle_terminal(message, low, uid); return
    if mode == "ctf":
        handle_ctf(message, text, uid); return
    if mode == "search":
        handle_search(message, text); STATE[uid] = {}; return
    if mode == "remind":
        handle_remind(message, text, uid); STATE[uid] = {}; return
    if mode == "vault":
        handle_vault(message, text, uid); return
    if mode == "persona":
        handle_persona(message, low, uid); STATE[uid] = {}; return
    if mode == "encode":
        handle_encode(message, text, uid); return
    if mode == "countdown_input":
        handle_countdown_input(message, text, uid); return
    if mode == "vault_store":
        handle_vault_store(message, text, uid); return
    if mode == "cron":
        handle_cron(message, text, uid); return
    if mode == "ai":
        handle_ai(message, text, uid); return
    if mode == "daily":
        ans = STATE[uid].get("answer", "")
        if text.lower() == ans.lower():
            add_score(uid, 7)
            message.answer("✅ آفرین! درست بود. +7 امتیاز گرفتی.")
        else:
            message.answer("❌ اشتباه بود! دوباره تلاش کن.")
        STATE[uid] = {}
        return
    if mode == "self_destruct":
        if text == "DESTROY-ALL":
            message.answer("[SELF_DESTRUCT: CONFIRMED]")
        else:
            message.answer("[SELF_DESTRUCT: ABORTED]")
        STATE[uid] = {}
        return
    if mode == "guess":
        ans = STATE[uid].get("answer", "")
        if text.lower() == ans.lower():
            add_score(uid, 5)
            message.answer("✅ درست حدس زدی! +5 امتیاز گرفتی.")
        else:
        STATE[uid] = {}
        return
    if mode == "nuke":
        code = STATE[uid].get("code")
        if text == code:
            message.answer("[PURGE_LOGS: COMPLETE]")
        else:
            message.answer("[PURGE_LOGS: DENIED]")
        STATE[uid] = {}
        return

    if low in ["menu", "منو", "help", "راهنما", "/menu", "/help"]:
        message.answer(menu_text()); return

    if low in ["groups", "گروه"]:
        message.answer(gp.render_groups()); return

    if text.isdigit():
        add_score(uid, 1)
        dispatch_number(message, int(text), uid); return

    if is_admin(message) and text in ["root", "sudo", "admin"]:
        message.answer("[ROOT] send module id")
        return

    if any(w in low for w in SUSPICIOUS_WORDS):
        reports = load_json(IDS_REPORT_FILE, [])
        reports.append({"ts": datetime.now().isoformat(), "uid": uid, "word": low})
        save_json(IDS_REPORT_FILE, reports)
        message.answer("[IDS_V2: ALERT] suspicious input logged")
        return

    persona = STATE.get(uid, {}).get("persona", "dark")
    if persona == "dark":
        message.answer("[ACCESS DENIED] send module id or 'menu'")
    elif persona == "ghost":
        message.answer("...")
    else:
        message.answer("[SYSTEM] send module id or 'menu'")

dp.include_router(router)

if __name__ == "__main__":
    print("[BOOT] ROOT-SEC console v5.3.0 starting...")
    dp.start_polling()
