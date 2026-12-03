import asyncio
import os
from telethon import TelegramClient, events
from telethon.sessions import StringSession

API_ID = int(os.environ["API_ID"])
API_HASH = os.environ["API_HASH"]
SESSION_STRING = os.environ["SESSION_STRING"]

client = TelegramClient(StringSession(SESSION_STRING), API_ID, API_HASH)


# ဥပမာ — ကိုယ်ပို့လိုက်တဲ့ `.click` message အောက်က bot message ရဲ့ ပထမ button ကို နှိပ်မယ်
@client.on(events.NewMessage(outgoing=True, pattern=r"^\.click$"))
async def click_handler(event):
    reply = await event.get_reply_message()
    if reply and reply.buttons:
        await reply.click(0, 0)
        await event.edit("✅ Clicked!")
    else:
        await event.edit("⚠️ Reply a message with buttons first.")


async def main():
    await client.start()
    print("Userbot is running 24/7...")
    await client.run_until_disconnected()


if __name__ == "__main__":
    asyncio.run(main())
