# ============================================================
# 🤖 ربات روبیکا - متصل به سایت ROOT
# ============================================================
# این ربات محتوای سایت ROOT رو از API می‌خونه و به کاربر
# نمایش می‌ده. کتابخانه: pyrubikabot (ایمپورت: rubikabot)
# ============================================================

import os
import requests
from datetime import datetime
from rubikabot import Bot, Dispatcher, Router
from rubikabot.types import Message
from rubikabot.filters import Command

# ============================================================
# ۱. تنظیمات
# ============================================================
SITE_URL = "https://root-site.evil5262.workers.dev"

token = os.environ.get("RUBIKA_TOKEN", "").strip()
if not token:
    token = input("🔑 توکن ربات روبیکا را وارد کنید: ").strip()
print("✅ توکن آماده است.")

bot = Bot(token=token)
dp = Dispatcher(bot)
router = Router()

# ============================================================
# ۲. توابع کمکی برای ارتباط با سایت
# ============================================================
def get_list(content_type):
    """دریافت لیست محتوا از سایت"""
    try:
        r = requests.get(f"{SITE_URL}/api/list?type={content_type}", timeout=10)
        return r.json()
    except Exception as e:
        print(f"❌ خطا در دریافت {content_type}: {e}")
        return []

def get_content_count():
    """دریافت آمار کلی سایت"""
    types = ["gallery", "video", "music", "book"]
    counts = {}
    for t in types:
        items = get_list(t)
        counts[t] = len(items)
    return counts

# ============================================================
# ۳. هندلرها
# ============================================================
@router.message(Command("start"))
def start_handler(message: Message):
    message.answer(
        "🎉 سلام! به ربات ROOT خوش آمدی!\n\n"
        "این ربات به سایت ROOT متصل است و می‌تونی از اینجا محتواهای سایت رو ببینی.\n\n"
        "دستورات:\n"
        "/gallery - گالری عکس\n"
        "/video - ویدیوها\n"
        "/music - موسیقی‌ها\n"
        "/book - کتاب‌ها\n"
        "/stats - آمار سایت\n"
        "/site - لینک سایت\n"
        "/help - راهنما"
    )

@router.message(Command("help"))
def help_handler(message: Message):
    message.answer(
        "📖 راهنمای ربات:\n\n"
        "/gallery - نمایش عکس‌ها\n"
        "/video - نمایش ویدیوها\n"
        "/music - نمایش موسیقی‌ها\n"
        "/book - نمایش کتاب‌ها\n"
        "/stats - آمار کلی سایت\n"
        "/site - دریافت لینک سایت\n"
        "/ping - تست اتصال\n"
        "/time - ساعت فعلی"
    )

@router.message(Command("site"))
def site_handler(message: Message):
    message.answer(f"🌐 آدرس سایت ROOT:\n{SITE_URL}")

@router.message(Command("stats"))
def stats_handler(message: Message):
    counts = get_content_count()
    message.answer(
        "📊 آمار سایت ROOT:\n\n"
        f"📷 عکس: {counts.get('gallery', 0)}\n"
        f"🎬 ویدیو: {counts.get('video', 0)}\n"
        f"🎵 موسیقی: {counts.get('music', 0)}\n"
        f"📚 کتاب: {counts.get('book', 0)}"
    )

@router.message(Command("gallery"))
def gallery_handler(message: Message):
    items = get_list("gallery")
    if not items:
        message.answer("📷 هیچ عکسی توی گالری نیست.")
        return
    text = "📷 گالری عکس:\n\n"
    for i, it in enumerate(items[:10], 1):
        title = it.get("title") or "بدون عنوان"
        text += f"{i}. {title}\n{SITE_URL}{it.get('url', '')}\n\n"
    message.answer(text)

@router.message(Command("video"))
def video_handler(message: Message):
    items = get_list("video")
    if not items:
        message.answer("🎬 هیچ ویدیویی وجود نداره.")
        return
    text = "🎬 ویدیوها:\n\n"
    for i, it in enumerate(items[:10], 1):
        title = it.get("title") or "بدون عنوان"
        text += f"{i}. {title}\n{SITE_URL}{it.get('url', '')}\n\n"
    message.answer(text)

@router.message(Command("music"))
def music_handler(message: Message):
    items = get_list("music")
    if not items:
        message.answer("🎵 هیچ موسیقی‌ای وجود نداره.")
        return
    text = "🎵 موسیقی‌ها:\n\n"
    for i, it in enumerate(items[:10], 1):
        title = it.get("title") or "بدون عنوان"
        text += f"{i}. {title}\n{SITE_URL}{it.get('url', '')}\n\n"
    message.answer(text)

@router.message(Command("book"))
def book_handler(message: Message):
    items = get_list("book")
    if not items:
        message.answer("📚 هیچ کتابی وجود نداره.")
        return
    text = "📚 کتاب‌ها:\n\n"
    for i, it in enumerate(items[:10], 1):
        title = it.get("title") or "بدون عنوان"
        text += f"{i}. {title}\n{SITE_URL}{it.get('url', '')}\n\n"
    message.answer(text)

@router.message(Command("ping"))
def ping_handler(message: Message):
    message.answer("🏓 پونگ! ربات آنلاینه.")

@router.message(Command("time"))
def time_handler(message: Message):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    message.answer(f"🕐 ساعت: {now}")

@router.message()
def echo_handler(message: Message):
    message.answer(
        "پیام شما دریافت شد ✅\n"
        "برای دیدن دستورات /help بزن."
    )

# ============================================================
# ۴. اجرا
# ============================================================
dp.include_router(router)

if __name__ == "__main__":
    print("🤖 ربات متصل به ROOT در حال اجراست...")
    dp.start_polling()
