import telebot
import random
import time
import os
from faker import Faker

# Railway-তে আপনি BOT_TOKEN অথবা TELEGRAM_BOT_TOKEN যেকোনো একটি নাম ব্যবহার করতে পারেন
TOKEN = os.getenv("BOT_TOKEN") or os.getenv("TELEGRAM_BOT_TOKEN")

if not TOKEN:
    print("Error: BOT_TOKEN or TELEGRAM_BOT_TOKEN environment variable is not set!")
    print("Please go to Railway -> Variables and add a variable named 'BOT_TOKEN'.")
    exit(1)

bot = telebot.TeleBot(TOKEN, parse_mode="Markdown")

# Dictionary for different locales
locales = {
    "usa": "en_US",
    "uk": "en_GB",
    "india": "en_IN",
    "canada": "en_CA",
    "australia": "en_AU",
    "germany": "de_DE",
    "france": "fr_FR"
}

def get_faker(country_code):
    locale = locales.get(country_code.lower(), "en_US")
    return Faker(locale)

def luhn_checksum(card_number):
    digits = [int(x) for x in card_number]
    odd_digits = digits[-1::-2]
    even_digits = digits[-2::-2]
    checksum = sum(odd_digits)
    for d in even_digits:
        checksum += sum(divmod(2 * d, 10))
    return checksum % 10 == 0

def generate_cc(bin_prefix, count=10):
    cards = []
    bin_prefix = ''.join(filter(str.isdigit, bin_prefix))
    if len(bin_prefix) < 6:
        bin_prefix = bin_prefix.ljust(6, '4')
    
    for _ in range(count):
        remaining_length = 15 - len(bin_prefix)
        partial = bin_prefix + ''.join([str(random.randint(0, 9)) for _ in range(max(0, remaining_length))])
        for d in range(10):
            candidate = partial + str(d)
            if luhn_checksum(candidate):
                cards.append(candidate)
                break
        else:
            cards.append(partial + '0')
    return cards

def get_bin_info(bin_num):
    common_bins = {
        "461046": {"vendor": "VISA", "type": "DEBIT", "bank": "JPMORGAN CHASE BANK N.A.", "country": "United States 🇺🇸"},
        "510510": {"vendor": "MASTERCARD", "type": "CREDIT", "bank": "CITIBANK N.A.", "country": "United States 🇺🇸"},
        "411111": {"vendor": "VISA", "type": "CREDIT", "bank": "WELLS FARGO BANK", "country": "United States 🇺🇸"}
    }
    return common_bins.get(bin_num[:6], {"vendor": "VISA", "type": "CREDIT", "bank": "UNKNOWN BANK", "country": "Unknown 🌐"})

@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    help_text = (
        "*🤖 Bot Commands Menu*\n\n"
        "💳 */gen <bin>* - Generate CC numbers (e.g., `/gen 4610461230`)\n"
        "📍 */fake <country>* - Generate fake address info (e.g., `/fake usa`)\n"
    )
    bot.reply_to(message, help_text)

@bot.message_handler(commands=['gen'])
def handle_gen(message):
    start_time = time.time()
    args = message.text.split()
    if len(args) < 2:
        bot.reply_to(message, "❌ *Usage:* `/gen <bin>`\n*Example:* `/gen 461046`")
        return
    
    bin_input = args[1]
    amount = 10
    cards = generate_cc(bin_input, amount)
    elapsed = round(time.time() - start_time, 3)
    user_name = message.from_user.first_name or "User"
    bin_info = get_bin_info(bin_input)
    
    card_lines = []
    for card in cards:
        month = f"{random.randint(1, 12):02d}"
        year = str(random.randint(2027, 2035))
        cvv = f"{random.randint(100, 999):03d}"
        card_lines.append(f"`{card}|{month}|{year}|{cvv}`")
        
    response = (
        f"— `[ {user_name} ]` —\n"
        f"`{message.text}`\n\n"
        f"| *Amount* - ⚡ `{amount}` |\n"
        f"| *BIN* - ⚡ `{bin_input[:6]}` | *Time* - ⚡ `{elapsed}s` ⏱️ |\n"
        f"|—-----------------------------------—|\n"
        f"| *Input* - ⚡ `{bin_input}` |\n\n"
        + "\n".join(card_lines) + "\n\n"
        f"| *Info:* {bin_info['vendor']} - {bin_info['type']} |\n"
        f"| *Bank:* {bin_info['bank']} - {bin_info['type']} |\n"
        f"| *Country:* {bin_info['country']} |"
    )
    
    markup = telebot.types.InlineKeyboardMarkup()
    markup.add(telebot.types.InlineKeyboardButton("Regenerate", callback_data=f"gen_{bin_input}"))
    
    bot.reply_to(message, response, reply_markup=markup)

@bot.message_handler(commands=['fake'])
def handle_fake(message):
    args = message.text.split()
    country_input = "usa"
    if len(args) > 1:
        country_input = args[1].lower()
    
    try:
        f = get_faker(country_input)
        name = f.name()
        gender = random.choice(["Male", "Female"])
        street = f.street_address()
        city = f.city()
        state = f.state()
        postcode = f.postcode()
        country_name = country_input.upper() if country_input != "usa" else "United States"
        phone = f.phone_number()
    except Exception:
        f = get_faker("usa")
        name = f.name()
        gender = random.choice(["Male", "Female"])
        street = f.street_address()
        city = f.city()
        state = f.state()
        postcode = f.postcode()
        country_name = "United States"
        phone = f.phone_number()
    
    user_name = message.from_user.first_name or "User"
    
    response = (
        f"— `[ {user_name} ]` —\n"
        f"`{message.text}`\n\n"
        f"📍 *Address For 🇺🇸 {country_name}*\n"
        f"|—-----------------------------------—|\n"
        f"• *Name* : `{name}`\n"
        f"• *Gender* : `{gender}`\n"
        f"• *Street Address* : `{street}`\n"
        f"• *City/Town/Village* : `{city}`\n"
        f"• *State* : `{state}`\n"
        f"• *Postal Code* : `{postcode}`\n"
        f"• *Country* : `{country_name}`\n"
        f"• *Phone* : `{phone}`\n"
        f"|—-----------------------------------—|"
    )
    
    bot.reply_to(message, response)

@bot.callback_query_handler(func=lambda call: call.data.startswith('gen_'))
def callback_gen(call):
    bin_input = call.data.split('_')[1]
    start_time = time.time()
    cards = generate_cc(bin_input, 10)
    elapsed = round(time.time() - start_time, 3)
    user_name = call.from_user.first_name or "User"
    bin_info = get_bin_info(bin_input)
    
    card_lines = []
    for card in cards:
        month = f"{random.randint(1, 12):02d}"
        year = str(random.randint(2027, 2035))
        cvv = f"{random.randint(100, 999):03d}"
        card_lines.append(f"`{card}|{month}|{year}|{cvv}`")
        
    response = (
        f"— `[ {user_name} ]` —\n"
        f"`/gen {bin_input}` (Regenerated)\n\n"
        f"| *Amount* - ⚡ `10` |\n"
        f"| *BIN* - ⚡ `{bin_input[:6]}` | *Time* - ⚡ `{elapsed}s` ⏱️ |\n"
        f"|—-----------------------------------—|\n"
        f"| *Input* - ⚡ `{bin_input}` |\n\n"
        + "\n".join(card_lines) + "\n\n"
        f"| *Info:* {bin_info['vendor']} - {bin_info['type']} |\n"
        f"| *Bank:* {bin_info['bank']} - {bin_info['type']} |\n"
        f"| *Country:* {bin_info['country']} |"
    )
    
    markup = telebot.types.InlineKeyboardMarkup()
    markup.add(telebot.types.InlineKeyboardButton("Regenerate", callback_data=f"gen_{bin_input}"))
    
    try:
        bot.edit_message_text(response, chat_id=call.message.chat.id, message_id=call.message.message_id, parse_mode="Markdown", reply_markup=markup)
    except Exception as e:
        bot.answer_callback_query(call.id, "Refreshed!")

if __name__ == "__main__":
    print("Bot is starting...")
    bot.infinity_polling()
