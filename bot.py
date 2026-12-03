import asyncio
import os
from aiohttp import web
from telethon import TelegramClient, events
from telethon.sessions import StringSession

API_ID = int(os.environ["API_ID"])
API_HASH = os.environ["API_HASH"]
SESSION_STRING = os.environ["SESSION_STRING"]
PORT = int(os.environ.get("PORT", 8080))

client = TelegramClient(StringSession(SESSION_STRING), API_ID, API_HASH)


@client.on(events.NewMessage(outgoing=True, pattern=r"^\.click$"))
async def click_handler(event):
    reply = await event.get_reply_message()
    if reply and reply.buttons:
        await reply.click(0, 0)
        await event.edit("✅ Clicked!")
    else:
        await event.edit("⚠️ Reply a message with buttons first.")


async def health_check(request):
    return web.Response(text="OK")


async def start_web_server():
    app = web.Application()
    app.router.add_get("/", health_check)
    app.router.add_get("/health", health_check)
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", PORT)
    await site.start()


async def main():
    await start_web_server()
    await client.start()
    print(f"Userbot + Web server running on port {PORT}...")
    await client.run_until_disconnected()


if __name__ == "__main__":
    asyncio.run(main())
