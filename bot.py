import json
import os
import random
import threading
import time
from flask import Flask
import telebot

BOT_TOKEN = os.environ.get("BOT_TOKEN")
bot = telebot.TeleBot(BOT_TOKEN)
app = Flask(__name__)

# ကိုယ့် Telegram User ID
OWNER_IDS = [7739378364, 7381085230]

GROUPS_FILE = "groups.json"
BROADCAST_DELAY = 1.5
groups_lock = threading.Lock()


def load_groups():
  if not os.path.exists(GROUPS_FILE):
    return set()
  try:
    with open(GROUPS_FILE, "r", encoding="utf-8") as f:
      data = json.load(f)
      return set(int(x) for x in data)
  except Exception:
    return set()


def save_groups(groups_set):
  try:
    with open(GROUPS_FILE, "w", encoding="utf-8") as f:
      json.dump(sorted(list(groups_set)), f, indent=2)
  except Exception:
    pass


known_groups = load_groups()


def track_group(chat_id, remove=False):
  if chat_id is None:
    return
  with groups_lock:
    if remove:
      if chat_id in known_groups:
        known_groups.discard(chat_id)
        save_groups(known_groups)
    else:
      if chat_id not in known_groups:
        known_groups.add(chat_id)
        save_groups(known_groups)


def get_tracked_groups():
  with groups_lock:
    return list(known_groups)


active_status = {}
target_users = {}

CUSTOM_LINES = [
    "ကျက်ထားတာတွေအကုန်ချရေးပြစ်",
    "သွေးရူးသွေးတမ်းနဲ့ဘာတွေ ပွတ်ချိတ် ကိုက်နေတာလဲ",
    "အရမ်းနှေးနေတယ်မင်းလက်",
    "ဂုတ်ချိုးလိုးပစ်မယ်",
    "အောက်ဆွဲခွေးသာသာကောင်က",
    "ဖာသယ်မသား",
    "ရည်ရွယ်ချက်ရှိရှိမင်းအမေကိုချစ်တယ်",
    "မလိမ်ဘူး မင်းတကယ်ရုပ်ဆိုးတယ်",
    "အသုံးမကျတဲ့ကောင်",
    "ပါရမီပါမလာဘူးလား မြန်မြန်ရေးစမ်း",
    "မသနားဘူးအဲ့တိုင်းရုန်းနေ",
    "ရိုက်ဖားရေ ဘယ်လိုရုန်းမလဲကြည့်နေတယ်",
    "ငါ့ကိုဖားလိုက်ရင် အလျော့ပေးမယ်",
    "မင်းအမေငါလိုး",
    "ဂမိုင်းဂဒိုက်နဲ့ မှိုင်းမိသွားပီလား ဒါကြောင့်မင်းအမေကိုငါလိုးတယ်",
    "ဖာသယ်မသားလို့ခေါ်ရင်ထူးပစ်",
    "မအေလိုးတပည့်သေပြီလား",
    "ချဉ်ဖက်ရေ ဒီထက်စောက်သုံးကျအောင်ရေးပါဟ",
    "အလင်းထက်မြန်တဲ့လက်ဆိုတာ ဒါကွ ဒါ",
    "ငါလိုးမရိုက်ဖားအမြဲတမ်းခံဘက်ကြီးဘဲမင်းက",
    "မင်းအမေငါလိုး၅၀၀ဖိုး",
    "ငါတို့လို ဖြစ်ချင် မိုးခြိမ်းပြရုံနဲ့မရဘူး မိုးကြိုးပါပစ်ချနိုင်မှရမယ်",
    "မလိမ့်တပတ်မလုပ်နဲ့မင်းကငါငေါက်လဲခံရမှာ",
    "ခြေကလိန်မ မင်းခြေထောက်တွေရိုက်ချိုးပေးရမလား",
    "မင်းငါ့လောက်မမြန်လို့စိတ်ညစ်နေတာလား",
    "မင်းအမေကိုဘယ်လိပ်မျိုးနဲ့စေ့လိုးသွားတာလည်း",
    "ငါအသိအမှတ်ပြုတာခံရဖို့မင်းစာအဲ့လောက်ကုန်းရေးပြနေတာလား",
    "ငါ everything လိုးမသားလေး forever လိုးပဲမင်းကို",
    "လက်မြောက်ပြီလားငါလိုးမသား",
    "မင်းတန်ဖိုးထားသမျှ အရာရာတိုင်းကငါ့အတွက်အမှိုက်တောင်မဖြစ်တ",
    "မင်းတစ်သက်လုံး ရုန်းကန်သမျှက ငါ့ရဲ့one-second ပျင်းရိမှုစာစ",
    "အခုမှဘာလို့စောက်အပိုးကျိုးပြနေတာလဲ",
    "ရာဇဝင်ထဲကဘောမကတော့ကွာ",
    "မင်းအမေစောက်ချိုးမျိုးမချိုးနိုင်လိုးမသား",
    "မပင်ပန်းဘူးလား ငါဆဲတာပဲခံနေ",
    "ငါအသိအမှတ်ပြုတာခံရဖို့မင်းစာအဲ့လောက်ကုန်းရေးပြနေတာလား",
]


def is_owner(message):
  return message.from_user is not None and message.from_user.id in OWNER_IDS


def format_target(target_user, target_name):
  if not target_user:
    return ""
  if target_user.username:
    return f"@{target_user.username}"
  safe_name = (target_name or "User").replace("[", "").replace("]", "")
  return f"[{safe_name}](tg://user?id={target_user.id})"


@app.route("/")
def home():
  return "Bot is alive!"


def run_web():
  port = int(os.environ.get("PORT", 10000))
  app.run(host="0.0.0.0", port=port)


def _send_bc_message(gid, text):
  while True:
    try:
      bot.send_message(gid, text)
      return True
    except telebot.apihelper.ApiTelegramException as e:
      err_code = getattr(e, "error_code", None)
      if err_code == 429:
        wait_sec = (
            getattr(e, "result_json", {})
            .get("parameters", {})
            .get("retry_after", 5)
        )
        time.sleep(wait_sec + 0.2)
        continue
      return False
    except Exception:
      return False


def _broadcast_worker(chat_id, announcement):
  targets = get_tracked_groups()
  if not targets:
    try:
      bot.send_message(
          chat_id,
          "မှတ်ထားတဲ့ Group မရှိသေးပါ။ Bot ရှိနေတဲ့ Group ထဲမှာ message တစ်ခုခု ပို့ပေးပါ။",
      )
    except Exception:
      pass
    return

  try:
    bot.send_message(chat_id, f"Group {len(targets)} ခုဆီ ပို့နေပါတယ်...")
  except Exception:
    pass

  sent = 0
  failed = 0

  for gid in targets:
    if _send_bc_message(gid, announcement):
      sent += 1
    else:
      failed += 1
    time.sleep(BROADCAST_DELAY)

  try:
    bot.send_message(
        chat_id,
        f"ကြေငြာပို့ပြီးပါပြီ — ရောက်သွားတာ {sent} ခု၊ မရောက်တာ {failed} ခု။",
    )
  except Exception:
    pass


def spam_worker(chat_id, target_msg, target_user, target_name):
  max_count = 75
  count = 0
  mention = format_target(target_user, target_name)

  while active_status.get(chat_id, False) and count < max_count:
    count += 1
    line = random.choice(CUSTOM_LINES)
    text = f"{mention} {line}".strip() if mention else line
    parse_mode = (
        "Markdown" if (mention and not mention.startswith("@")) else None
    )

    try:
      if target_msg:
        bot.reply_to(target_msg, text, parse_mode=parse_mode)
      else:
        bot.send_message(chat_id, text, parse_mode=parse_mode)
    except telebot.apihelper.ApiTelegramException as e:
      wait_sec = (
          getattr(e, "result_json", {})
          .get("parameters", {})
          .get("retry_after", 5)
      )
      time.sleep(wait_sec + 0.1)
      continue
    except Exception:
      time.sleep(1.0)
      continue

    time.sleep(1.0)

  active_status[chat_id] = False


@bot.my_chat_member_handler()
def handle_my_chat_member(update):
  chat = update.chat
  if chat and chat.type in ("group", "supergroup"):
    new_status = update.new_chat_member.status if update.new_chat_member else ""
    if new_status in ("member", "administrator"):
      track_group(chat.id, remove=False)
    elif new_status in ("left", "kicked"):
      track_group(chat.id, remove=True)


@bot.message_handler(commands=["start"])
def send_welcome(message):
  if message.chat and message.chat.type in ("group", "supergroup"):
    track_group(message.chat.id, remove=False)
  if not is_owner(message):
    bot.reply_to(
        message,
        "Bot Owner ခွင့်ပြုမှသာ Bot ကို သုံးလို့ရနိုင်မှာပါ။",
    )
    return
  bot.reply_to(
      message,
      "Eliyan Bot အလုပ်လုပ်နေပါပြီ! /id , /နင်းလိုက်စမ်း , /တော်ပြီ , /bc , /ban , /mute တို့ စမ်းသုံးနိုင်ပါတယ်။",
  )


@bot.message_handler(commands=["id"])
def get_id(message):
  if message.chat and message.chat.type in ("group", "supergroup"):
    track_group(message.chat.id, remove=False)
  if not is_owner(message):
    return
  if message.reply_to_message:
    u = message.reply_to_message.from_user
    bot.reply_to(
        message,
        f"Name: {u.first_name}\nUser ID: `{u.id}`",
        parse_mode="Markdown",
    )
  else:
    bot.reply_to(
        message,
        f"Your ID: `{message.from_user.id}`\nChat ID: `{message.chat.id}`",
        parse_mode="Markdown",
    )


@bot.message_handler(
    func=lambda m: (
        m.text is not None
        and m.text.strip().split()[0].split("@")[0] == "/bc"
    )
)
def cmd_bc(message):
  if message.chat and message.chat.type in ("group", "supergroup"):
    track_group(message.chat.id, remove=False)
  if not is_owner(message):
    return

  parts = message.text.strip().split(maxsplit=1)
  announcement = parts[1].strip() if len(parts) > 1 else ""
  if (
      not announcement
      and message.reply_to_message
      and message.reply_to_message.text
  ):
    announcement = message.reply_to_message.text.strip()

  if not announcement:
    bot.reply_to(
        message, "ကြေငြာစာ ထည့်ပို့ပါ — ဥပမာ `/bc ကိုကို`", parse_mode="Markdown"
    )
    return

  threading.Thread(
      target=_broadcast_worker,
      args=(message.chat.id, announcement),
      daemon=True,
  ).start()


@bot.message_handler(
    func=lambda m: (
        m.text is not None
        and m.text.strip().split()[0].split("@")[0] == "/နင်းလိုက်စမ်း"
    )
)
def cmd_go(message):
  if message.chat and message.chat.type in ("group", "supergroup"):
    track_group(message.chat.id, remove=False)
  if not is_owner(message):
    bot.reply_to(
        message,
        "သခင် Eliyan ဆီက ခွင့်ပြုချက်မရှိရင် ယင်ကောင်တောင်ပေးမနားဘူး ဖယ်စမ်း ဝေးဝေးသွား ရှုးရှုး မထိနဲ့",
    )
    return
  chat_id = message.chat.id
  active_status[chat_id] = True

  target_msg = message.reply_to_message
  target_user = target_msg.from_user if target_msg else None
  target_name = target_user.first_name if target_user else ""
  if target_user:
    target_users[chat_id] = target_user.id

  threading.Thread(
      target=spam_worker,
      args=(chat_id, target_msg, target_user, target_name),
      daemon=True,
  ).start()


@bot.message_handler(
    func=lambda m: (
        m.text is not None
        and m.text.strip().split()[0].split("@")[0] == "/တော်ပြီ"
    )
)
def cmd_stop(message):
  if message.chat and message.chat.type in ("group", "supergroup"):
    track_group(message.chat.id, remove=False)
  if not is_owner(message):
    return
  active_status[message.chat.id] = False
  bot.send_message(message.chat.id, "ရပ်လိုက်ပြီ။")


@bot.message_handler(commands=["ban"])
def cmd_ban(message):
  if not is_owner(message):
    return
  if not message.reply_to_message:
    return bot.reply_to(message, "Ban မယ့်သူရဲ့ စာကို reply ထောက်ပါ။")
  try:
    bot.ban_chat_member(
        message.chat.id, message.reply_to_message.from_user.id
    )
    bot.reply_to(message, "Ban လိုက်ပြီ။")
  except Exception as e:
    bot.reply_to(message, f"မရပါ: {e}")


@bot.message_handler(commands=["unban"])
def cmd_unban(message):
  if not is_owner(message):
    return
  if not message.reply_to_message:
    return bot.reply_to(message, "Unban မယ့်သူရဲ့ စာကို reply ထောက်ပါ။")
  try:
    bot.unban_chat_member(
        message.chat.id, message.reply_to_message.from_user.id
    )
    bot.reply_to(message, "Ban ဖြည်လိုက်ပြီ။")
  except Exception as e:
    bot.reply_to(message, f"မရပါ: {e}")


@bot.message_handler(commands=["mute"])
def cmd_mute(message):
  if not is_owner(message):
    return
  if not message.reply_to_message:
    return bot.reply_to(message, "Mute မယ့်သူရဲ့ စာကို reply ထောက်ပါ။")
  try:
    bot.restrict_chat_member(
        message.chat.id,
        message.reply_to_message.from_user.id,
        can_send_messages=False,
    )
    bot.reply_to(message, "Mute လိုက်ပြီ။")
  except Exception as e:
    bot.reply_to(message, f"မရပါ: {e}")


@bot.message_handler(commands=["unmute"])
def cmd_unmute(message):
  if not is_owner(message):
    return
  if not message.reply_to_message:
    return bot.reply_to(message, "Unmute မယ့်သူရဲ့ စာကို reply ထောက်ပါ။")
  try:
    bot.restrict_chat_member(
        message.chat.id,
        message.reply_to_message.from_user.id,
        can_send_messages=True,
    )
    bot.reply_to(message, "Mute ဖြည်လိုက်ပြီ။")
  except Exception as e:
    bot.reply_to(message, f"မရပါ: {e}")


@bot.message_handler(
    func=lambda m: m.chat is not None and m.chat.type in ("group", "supergroup"),
    content_types=[
        "text",
        "photo",
        "video",
        "sticker",
        "document",
        "voice",
        "audio",
        "animation",
    ],
)
def _silent_group_tracker(message):
  track_group(message.chat.id, remove=False)


def run_polling():
  while True:
    try:
      bot.infinity_polling(
          skip_pending=True, timeout=25, long_polling_timeout=20
      )
    except Exception as e:
      print(f"Polling error: {e}")
      time.sleep(3)


if __name__ == "__main__":
  threading.Thread(target=run_web, daemon=True).start()
  run_polling()
