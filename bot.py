import asyncio
from telethon import events

TROLL_DELAY = 0.5
TROLL_TASK = None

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


async def _troll_loop(chat_id):
    idx = 0
    total = len(TROLL_MESSAGES)
    while True:
        text = TROLL_MESSAGES[idx % total]
        idx += 1
        try:
            await client.send_message(chat_id, text)
        except Exception as e:
            print(f"Troll send error: {e}")
        await asyncio.sleep(TROLL_DELAY)


@client.on(events.NewMessage(outgoing=True, pattern=r"^\.troll\s+start$"))
async def start_troll(event):
    global TROLL_TASK
    if TROLL_TASK and not TROLL_TASK.done():
        await event.edit("⚠️ Already running! Use `.troll stop` to stop.")
        return
    TROLL_TASK = asyncio.create_task(_troll_loop(event.chat_id))
    await event.edit("▶️ Troll started (`0.5s`).")


@client.on(events.NewMessage(outgoing=True, pattern=r"^\.troll\s+stop$"))
async def stop_troll(event):
    global TROLL_TASK
    if TROLL_TASK and not TROLL_TASK.done():
        TROLL_TASK.cancel()
        TROLL_TASK = None
        await event.edit("⏹️ Troll stopped.")
    else:
        await event.edit("ℹ️ Troll is not running.")
