import asyncio
import os
import re
from telethon import TelegramClient
from telethon.sessions import StringSession
from telethon.tl.types import Channel, Chat

API_ID = 28324761
API_HASH = "9c0162ea1486f6fce31813f51ef9af07"
SESSION_STRING = os.environ.get("SESSION_STRING", "").strip().strip('"').strip("'")

# توقيت الإرسال
HOURS_MESSAGE_1 = 1     # الرسالة الأولى: "كل اشتراكاتك وخدماتك..." كل ساعة
HOURS_MESSAGE_2 = 0.5   # الرسالة الثانية: "خدمات السوشيال ميديا" كل نص ساعة

# أول سطر في كل رسالة (بيدوّر عليها في 'الرسائل المحفوظة')
MARKER_1 = "كل اشتراكاتك وخدماتك في مكان واحد"
MARKER_2 = "خدمات السوشيال ميديا"

# الرسالة التانية تبدأ أول مرة بعد الأولى بـ 10 دقايق عشان ما يحصلش تصادم
START_DELAY_MESSAGE_2_MIN = 10

TARGET_GROUPS = [
    "خدمات سوشيال ميديا",
    "تسويق سوشيال ميديا Vip🐋👑✌",
    "Online-اون لاين",
    "يلا ماركتينج | Yalla Marketing",
    "Easy money 🔝",
    "بيع وشراء بيدحات فيس بوك",
    "أسود المجال Vip",
    "♦️El-Komy♦️ 🔰Cafe Al-Majal🔰 💲🌐💠🔱🔞🔞📛🚷♨️💯٩",
    "✨ELMAMLKA المملكة🏦",
    "الحيتان",
    "(القراصنة)",
    "World Market 🌏",
    "حيتان 🐋المجال 🔥",
    "صناع المال Money makers 💰",
    "سوشيال ميديا",
    "الأرزاق بيد الله ❤️🤝",
    "Social Media Services",
    "☬ عتاوله 💵 المجال",
    "𝑲𝒐𝒓𝒐𝒏𝒂𝒎𝒊 𝑮𝒓𝒐𝒖𝒑 ⚔️",
    "NoOor Elzeny 🌹",
    "ماركت ميديا ..🥇",
    "محترفين المجال",
    "𝕂𝕚ℕgings 𝕄𝕖𝕥𝕙𝕠𝕕𝕤 👑 ملوك التسويق",
    "Social mony💰",
    "(القراصنة)",
    "أسود المجال 🦁💰",
    "💰 Money Makers صناع المال",
    "حيتان الميديا 🔥🐺",
    "𝐒𝐄𝐋𝐋𝐄R𝐒 𝐇𝐔Bs ☠️💸",
    "Social Madia Marketing",
    "صناع المآل // Money Makers 🔥",
    "بيع وشراء انستا يدوي فقط",
    "Mlook Marketing 👑 ملوك", 
    "𝐒𝐄𝐋𝐋𝐄𝐑𝐒 𝐇𝐔𝐁 ☠️💸", 
    "> sonaa el magal | صناع المجال ", 
]

client = TelegramClient(StringSession(SESSION_STRING), API_ID, API_HASH)


def is_target(name):
    if not name:
        return False
    for target in TARGET_GROUPS:
        if target.strip().lower() == name.strip().lower():
            return True
    return False


send_lock = asyncio.Lock()  # يضمن إن رسالتين ما يتبعتوش في نفس الوقت أبداً

_INVISIBLE = re.compile(r"[\u200b-\u200f\u202a-\u202e\u2060\ufeff]")


def first_line(text):
    """أول سطر في الرسالة بعد شيل الرموز المخفية وتوحيد المسافات"""
    text = _INVISIBLE.sub("", text or "")
    text = text.strip().split("\n")[0]
    return re.sub(r"\s+", " ", text)


async def find_saved_message(marker):
    async for msg in client.iter_messages('me', limit=10):
        if msg.message and marker in first_line(msg.message):
            return msg
    return None


async def forward_or_send_custom(msg_obj, msg_name):
    async with send_lock:
        await _send_to_groups(msg_obj, msg_name)


async def _send_to_groups(msg_obj, msg_name):
    """إرسال الرسالة مع الحفاظ الكامل على Custom Emojis والتنسيق"""
    success = 0
    failed = 0
    async for dialog in client.iter_dialogs():
        if not isinstance(dialog.entity, (Channel, Chat)):
            continue
        if not is_target(dialog.name):
            continue
        try:
            await client.send_message(
                dialog.entity,
                msg_obj.message,
                formatting_entities=msg_obj.entities
            )
            print(f"[{msg_name}] تم النشر في: {dialog.name}")
            success += 1
            await asyncio.sleep(3)
        except Exception as e:
            print(f"[{msg_name}] فشل في: {dialog.name} | {e}")
            failed += 1
    print(f"--- [{msg_name}] النتيجة: {success} نجح | {failed} فشل ---")


# مهمة الرسالة الأولى: "كل اشتراكاتك وخدماتك في مكان واحد" (كل ساعة)
async def task_message_1():
    while True:
        print("🔍 جلب الرسالة الأولى (كل اشتراكاتك وخدماتك) من 'الرسائل المحفوظة'...")
        msg = await find_saved_message(MARKER_1)
        if msg:
            await forward_or_send_custom(msg, "الرسالة الأولى (كل اشتراكاتك)")
        else:
            print("❌ لم يتم العثور على رسالة 'كل اشتراكاتك وخدماتك' في الرسائل المحفوظة!")

        print(f"سيتكرر إرسال الرسالة الأولى بعد {HOURS_MESSAGE_1} ساعة.")
        await asyncio.sleep(int(HOURS_MESSAGE_1 * 3600))


# مهمة الرسالة الثانية: "خدمات السوشيال ميديا" (كل نص ساعة)
async def task_message_2():
    # تبدأ بعد الأولى بـ 10 دقايق
    await asyncio.sleep(START_DELAY_MESSAGE_2_MIN * 60)
    while True:
        print("🌐 جلب الرسالة الثانية (خدمات السوشيال ميديا) من 'الرسائل المحفوظة'...")
        msg = await find_saved_message(MARKER_2)
        if msg:
            await forward_or_send_custom(msg, "الرسالة الثانية (السوشيال)")
        else:
            print("❌ لم يتم العثور على رسالة 'خدمات السوشيال ميديا' في الرسائل المحفوظة!")

        print(f"سيتكرر إرسال الرسالة الثانية بعد {HOURS_MESSAGE_2} ساعة.")
        await asyncio.sleep(int(HOURS_MESSAGE_2 * 3600))


async def main():
    await client.connect()
    print("اتصلنا بتلجرام بنجاح!")
    
    # تشغيل المهمتين بالتوازي
    asyncio.create_task(task_message_1())
    asyncio.create_task(task_message_2())
    
    await asyncio.Event().wait()


asyncio.run(main())