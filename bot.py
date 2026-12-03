import asyncio
import os
from aiohttp import web
from telethon import TelegramClient, events
from telethon.sessions import StringSession

API_ID = int(os.environ["API_ID"])
API_HASH = os.environ["API_HASH"]
SESSION_STRING = os.environ["SESSION_STRING"]
PORT = int(os.environ.get("PORT", 10000))

client = TelegramClient(StringSession(SESSION_STRING), API_ID, API_HASH)


@client.on(events.NewMessage(pattern=r"^\.click$", outgoing=True))
async def click_handler(event):
    if not event.is_reply:
        await event.edit("Reply button message first.")
        return

    reply_msg = await event.get_reply_message()
    if not reply_msg or not reply_msg.buttons:
        await event.edit("No button found on replied message.")
        return

    for row in reply_msg.buttons:
        for btn in row:
            try:
                await btn.click()
                await event.edit("✅ Clicked!")
                return
            except Exception as e:
                await event.edit(f"❌ Error: {e}")
                return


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
    try:
        await client.start()
        print("✅ Userbot started!", flush=True)
    except Exception as e:
        print(f"❌ TELETHON START ERROR: {type(e).__name__}: {e}", flush=True)
        await asyncio.Event().wait()
        return

    await client.run_until_disconnected()


if __name__ == "__main__":
    asyncio.run(main())
