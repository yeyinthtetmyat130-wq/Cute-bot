import os
import asyncio
from aiohttp import web
from telethon import TelegramClient, events
from telethon.sessions import StringSession
from telethon.errors import FloodWaitError

API_ID = int(os.environ.get("API_ID", "0"))
API_HASH = os.environ.get("API_HASH", "")
SESSION_STRING = os.environ.get("SESSION_STRING", "")
PORT = int(os.environ.get("PORT", "10000"))

TROLL_DELAY = 0.6
TROLL_TASK = None
MT_TASK = None

# Reply auto-reply settings (True = active when someone replies to your message)
RP_REPLY_ENABLED = True
RP_REPLY_TASKS = {}  # chat_id -> asyncio.Task
_rp_idx = 0

TROLL_MESSAGES = [
    "အခုမှဘာကိုကြောက်ပါပြီလဲ",
    "ဖာသည်မသား ဇီဝင်ချွေပလိုက်မယ်",
    "အဲ့တော့မင်းအမေပြန်လိုးပြတော့မလို့လား",
    "အခုကတည်းက ငါ့ကိုဖားရင် အနေစားချောင်မယ်",
    "ဝက်စလိုး ရုပ်ဆိုး",
    "ဖျောင့်ပိုလီယိုဆို ဗျာဗျာလိုထူး",
    "တောဝက်မီးဖုတ် မင်းအမေစောက်ဖုတ်",
    "လိပ်ကြီး ဟေ့ ဟေ့",
    "မအေလိုးလား",
    "1 2 3 ဆိုတာနဲ့ ကိုမေကိုဂျွန်းထိုးလိုးပြစ်",
    "ကျက်ထားတာတွေအကုန်ချရေးပြစ်",
    "သွေးရူးသွေးတမ်းနဲ့ဘာတွေ ပွတ်ချိတ် ကိုက်နေတာလဲ",
    "ရှူပါလန်းလို့ ဆရာEliyanBotကို အတုခိုးချင်စိတ်ဖြ",
    "အရမ်းနှေးနေတယ် လက်ကို speed ထပ်တိုးပီးရေး",
    "ဂုတ်ချိုးလိုးပစ်မယ်",
    "အောက်ဆွဲခွေးသာသာကောင်တွေက",
    "ဖာသည်မသား",
    "မင်းအမေဖာသည်မကိုများစားမိရင်တောင်လက်ညှိုးထိုး",
    "ရည်ရွယ်ချက်ရှိရှိမင်းအမေကိုချစ်တယ်",
    "မလိမ်ဘူး မင်းတကယ်ရုပ်ဆိုးတယ်",
    "အသုံးမကျတဲ့ကောင်",
    "ပါရမီပါမလာဘူးလား မြန်မြန်ရေးစမ်း",
    "လိပ်လိုးခံရသလို အီစီအီစီလာရေးမနေနဲ့ မြန်မြန်ရေး",
    "မအေလိုးဆရာEliyanကို ကိုးကွယ်ချင်စိတ်တွေရင်",
    "မသနားဘူးအဲ့တိုင်းရုန်းနေ",
    "ရိုက်ဖားရေ ဘယ်လိုရုန်းမလဲကြည့်နေတယ်",
    "ငါ့ကိုဖားလိုက်ရင် အလျှော့ပေးမယ်",
    "ဒူဝံကြွယ်တွေလှုတယ် မင်းအမေငါလိုး",
    "ဂမိုင်းဂဒိုက်နဲ့ မှိုင်းမိသွားပီ ဒါကြောင့်မင်းအမေကိုငါ",
    "ဖာသည်မသားလို့ခေါ်ရင်ထူးပစ်",
    "ဖျောင့်ဖာပိန်းမသား",
    "မအေလိုးတပည့်သေပြီလား",
    "ချဉ်ဖက်ရေ ဒီထက်စောက်သုံးကျအောင်ရေးပါဟ",
    "ခွေးခွေးခွေး မင်းဟာခွေး ငါလိုးမခွေး စောက်ခွေး",
]

client = TelegramClient(StringSession(SESSION_STRING), API_ID, API_HASH)


def _format_mention(user):
    if not user:
        return ""
    name = (getattr(user, "first_name", None) or getattr(user, "username", None) or "user")
    name = str(name).replace("[", "").replace("]", "").strip() or "user"
    return f"[{name}](tg://user?id={user.id})"


async def _safe_send(chat_id, text, reply_to=None):
    while True:
        try:
            async with client.action(chat_id, "typing"):
                await asyncio.sleep(0.15)
                if reply_to is not None:
                    await client.send_message(chat_id, text, reply_to=reply_to)
                else:
                    await client.send_message(chat_id, text)
            return True
        except FloodWaitError as e:
            wait_sec = int(getattr(e, "seconds", 5)) + 1
            print(f"FloodWait: sleeping {wait_sec}s")
            await asyncio.sleep(wait_sec)
        except asyncio.CancelledError:
            raise
        except Exception as e:
            print(f"Send error: {e}")
            return False


async def _troll_loop(chat_id):
    idx = 0
    total = len(TROLL_MESSAGES)
    while total > 0:
        text = TROLL_MESSAGES[idx % total]
        idx += 1
        await _safe_send(chat_id, text)
        await asyncio.sleep(TROLL_DELAY)


async def _mt_loop(chat_id, mention_str):
    idx = 0
    total = len(TROLL_MESSAGES)
    while total > 0:
        msg = TROLL_MESSAGES[idx % total]
        idx += 1
        text = f"{mention_str} {msg}".strip()
        await _safe_send(chat_id, text)
        await asyncio.sleep(TROLL_DELAY)


async def _continuous_rp_reply_loop(chat_id, target_msg_id):
    global _rp_idx
    total = len(TROLL_MESSAGES)
    while RP_REPLY_ENABLED and total > 0:
        text = TROLL_MESSAGES[_rp_idx % total]
        _rp_idx += 1
        ok = await _safe_send(chat_id, text, reply_to=target_msg_id)
        if not ok:
            break
        await asyncio.sleep(TROLL_DELAY)


@client.on(events.NewMessage(outgoing=True, pattern=r"^\.click(?:\s+(.+))?$"))
async def click_button(event):
    if not event.is_reply:
        await event.edit("Reply to a message with buttons first.")
        return
    reply = await event.get_reply_message()
    if not reply or not reply.buttons:
        await event.edit("No button found on replied message.")
        return
    query = (event.pattern_match.group(1) or "").strip().lower()
    for row in reply.buttons:
        for btn in row:
            if not query or (btn.text and query in btn.text.lower()):
                await btn.click()
                await event.edit("Clicked!")
                return
    await event.edit("Matching button not found.")


@client.on(events.NewMessage(outgoing=True, pattern=r"^\.mt(?:\s+(.+))?$"))
async def start_mt(event):
    global MT_TASK
    target_arg = (event.pattern_match.group(1) or "").strip()
    mention_str = ""

    if target_arg:
        try:
            lookup = int(target_arg) if target_arg.lstrip("-").isdigit() else target_arg.lstrip("@")
            entity = await client.get_entity(lookup)
            mention_str = _format_mention(entity)
        except Exception:
            mention_str = target_arg if target_arg.startswith("@") else f"@{target_arg}"
    elif event.is_reply:
        try:
            reply = await event.get_reply_message()
            if reply:
                sender = await reply.get_sender()
                if sender:
                    mention_str = _format_mention(sender)
                elif reply.sender_id:
                    mention_str = f"[user](tg://user?id={reply.sender_id})"
        except Exception:
            mention_str = ""

    try:
        await event.delete()
    except Exception:
        pass

    if not mention_str:
        return

    if MT_TASK and not MT_TASK.done():
        MT_TASK.cancel()

    MT_TASK = asyncio.create_task(_mt_loop(event.chat_id, mention_str))


@client.on(events.NewMessage(outgoing=True, pattern=r"^လိုးပြီ$"))
async def start_troll(event):
    global TROLL_TASK
    try:
        await event.delete()
    except Exception:
        pass
    if TROLL_TASK and not TROLL_TASK.done():
        return
    TROLL_TASK = asyncio.create_task(_troll_loop(event.chat_id))


@client.on(events.NewMessage(outgoing=True, pattern=r"^တော်လောက်ပြီ$"))
async def stop_troll(event):
    global TROLL_TASK, MT_TASK, RP_REPLY_TASKS
    try:
        await event.delete()
    except Exception:
        pass
    if TROLL_TASK and not TROLL_TASK.done():
        TROLL_TASK.cancel()
        TROLL_TASK = None
    if MT_TASK and not MT_TASK.done():
        MT_TASK.cancel()
        MT_TASK = None
    for chat_id, task in list(RP_REPLY_TASKS.items()):
        if task and not task.done():
            task.cancel()
    RP_REPLY_TASKS.clear()


@client.on(events.NewMessage(outgoing=True, pattern=r"^\.rpreply\s+(on|off)$"))
async def toggle_rpreply(event):
    global RP_REPLY_ENABLED, RP_REPLY_TASKS
    mode = event.pattern_match.group(1).lower()
    RP_REPLY_ENABLED = (mode == "on")
    if not RP_REPLY_ENABLED:
        for chat_id, task in list(RP_REPLY_TASKS.items()):
            if task and not task.done():
                task.cancel()
        RP_REPLY_TASKS.clear()
    status = "ON" if RP_REPLY_ENABLED else "OFF"
    await event.edit(f"RP auto-reply: {status}")


@client.on(events.NewMessage(incoming=True))
async def auto_reply_to_replies(event):
    if not RP_REPLY_ENABLED:
        return
    if not event.is_reply:
        return
    if not TROLL_MESSAGES:
        return

    try:
        replied_msg = await event.get_reply_message()
        if not replied_msg or not replied_msg.out:
            return
    except Exception:
        return

    chat_id = event.chat_id
    existing = RP_REPLY_TASKS.get(chat_id)
    if existing and not existing.done():
        existing.cancel()

    RP_REPLY_TASKS[chat_id] = asyncio.create_task(
        _continuous_rp_reply_loop(chat_id, event.id)
    )


async def health_handler(request):
    return web.Response(text="OK", status=200)


async def start_web_server():
    app = web.Application()
    app.router.add_get("/", health_handler)
    app.router.add_get("/health", health_handler)
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", PORT)
    await site.start()


async def main():
    await start_web_server()
    await client.start()
    print("Userbot started!")
    await client.run_until_disconnected()


if __name__ == "__main__":
    asyncio.run(main())
