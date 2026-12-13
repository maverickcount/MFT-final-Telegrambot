import os
import random
import string
import datetime
import telebot
from telebot import types
from dotenv import load_dotenv

import ddl
import dml
import dql
import texts

load_dotenv()

bot = telebot.TeleBot(os.getenv("BOT_TOKEN"))

choices = {}


def main_menu():
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)

    kb.row(texts.BTN_BUY)
    kb.row(texts.BTN_ORDERS, texts.BTN_ACCOUNT)
    kb.row(texts.BTN_SUPPORT)

    return kb


def fix_digits(text):
    fa = "۰۱۲۳۴۵۶۷۸۹"
    ar = "٠١٢٣٤٥٦٧٨٩"

    for i in range(10):
        text = text.replace(fa[i], str(i))
        text = text.replace(ar[i], str(i))

    return text


def make_activation_code():
    chars = string.ascii_uppercase + string.digits

    while True:
        code = ""

        for i in range(9):
            code = code + random.choice(chars)

        if dql.activation_exists(code) == False:
            return code

        ddl.log("Generated code was a duplicate, making a new one: " + code)


@bot.message_handler(commands=["start"])
def start(message):
    tid = message.from_user.id
    name = message.from_user.first_name

    ddl.log("Start from user " + str(tid))

    customer = dql.get_customer(tid)

    if customer is None:
        dml.add_customer(tid, name, message.from_user.username)

        customer = dql.get_customer(tid)

        if customer is None:
            bot.send_message(message.chat.id, texts.DB_ERROR)
            return

        bot.send_message(message.chat.id, texts.WELCOME.format(name=name, cn=customer[0]), reply_markup=main_menu())

    else:
        bot.send_message(message.chat.id, texts.WELCOME_BACK.format(name=name), reply_markup=main_menu())


def buy(message):
    ddl.log("User " + str(message.from_user.id) + " opened the buy menu")

    kb = types.InlineKeyboardMarkup()

    for key in texts.PRODUCTS:
        kb.add(types.InlineKeyboardButton(texts.PRODUCTS[key], callback_data="p_" + key))

    bot.send_message(message.chat.id, texts.CHOOSE_PRODUCT, reply_markup=kb)


def my_orders(message):
    customer = dql.get_customer(message.from_user.id)

    if customer is None:
        bot.send_message(message.chat.id, texts.DB_ERROR)
        return

    rows = dql.get_orders(customer[0])

    ddl.log("User " + str(message.from_user.id) + " viewed their orders")

    if len(rows) == 0:
        bot.send_message(message.chat.id, texts.NO_ORDERS)
        return

    out = ""

    for r in rows:
        out = out + texts.ORDER_LINE.format(product=r[0], plan=r[1], code=r[2], start=str(r[3]), end=str(r[4])) + "\n"

    bot.send_message(message.chat.id, out)


def account(message):
    customer = dql.get_customer(message.from_user.id)

    if customer is None:
        bot.send_message(message.chat.id, texts.DB_ERROR)
        return

    rows = dql.get_orders(customer[0])

    bot.send_message(message.chat.id, texts.ACCOUNT.format(name=customer[1], cn=customer[0], count=len(rows)))


def support(message):
    bot.send_message(message.chat.id, texts.SUPPORT.format(support=texts.SUPPORT_ID))


@bot.message_handler(content_types=["text"])
def all_texts(message):
    text = message.text

    if text == texts.BTN_BUY:
        buy(message)

    elif text == texts.BTN_ORDERS:
        my_orders(message)

    elif text == texts.BTN_ACCOUNT:
        account(message)

    elif text == texts.BTN_SUPPORT:
        support(message)

    else:
        bot.send_message(message.chat.id, texts.UNKNOWN, reply_markup=main_menu())


def choose_plan(call):
    product = call.data[2:]

    kb = types.InlineKeyboardMarkup()

    for key in texts.PLANS:
        plan = texts.PLANS[key]
        label = plan["name"] + " - " + format(plan["price"], ",") + " تومن"

        kb.add(types.InlineKeyboardButton(label, callback_data="m_" + product + "_" + key))

    bot.edit_message_text(texts.CHOOSE_PLAN.format(product=texts.PRODUCTS[product]), call.message.chat.id, call.message.message_id, reply_markup=kb)


def show_payment(call):
    parts = call.data.split("_")

    product = parts[1]
    plan_key = parts[2]
    plan = texts.PLANS[plan_key]

    choices[call.from_user.id] = {"product": product, "plan": plan_key}

    ddl.log("User " + str(call.from_user.id) + " chose: " + product + " / " + plan_key + " month(s)")

    text = texts.PAY_TEXT.format(product=texts.PRODUCTS[product], plan=plan["name"], price=format(plan["price"], ","), card=texts.CARD_NUMBER, owner=texts.CARD_OWNER)

    msg = bot.send_message(call.message.chat.id, text)

    bot.register_next_step_handler(msg, get_transaction)


@bot.callback_query_handler(func=lambda call: True)
def all_buttons(call):
    bot.answer_callback_query(call.id)

    if call.data.startswith("p_"):
        choose_plan(call)

    elif call.data.startswith("m_"):
        show_payment(call)


def get_transaction(message):
    tid = message.from_user.id
    text = message.text

    if text is None:
        text = ""

    text = fix_digits(text.strip())

    if text == texts.CANCEL_WORD:
        if tid in choices:
            del choices[tid]

        ddl.log("User " + str(tid) + " canceled the purchase")

        bot.send_message(message.chat.id, texts.CANCELED, reply_markup=main_menu())
        return

    if tid not in choices:
        bot.send_message(message.chat.id, texts.NO_PRODUCT_CHOSEN, reply_markup=main_menu())
        return

    if len(text) != 9 or text.isdigit() == False:
        ddl.log("Wrong transaction code format from user " + str(tid) + ": " + text)

        msg = bot.send_message(message.chat.id, texts.BAD_FORMAT)
        bot.register_next_step_handler(msg, get_transaction)
        return

    if dql.transaction_exists(text) == True:
        ddl.log("Duplicate transaction code from user " + str(tid) + ": " + text)

        msg = bot.send_message(message.chat.id, texts.DUPLICATE)
        bot.register_next_step_handler(msg, get_transaction)
        return

    customer = dql.get_customer(tid)

    if customer is None:
        bot.send_message(message.chat.id, texts.DB_ERROR)
        return

    product = choices[tid]["product"]
    plan = texts.PLANS[choices[tid]["plan"]]

    start_date = datetime.date.today()
    end_date = start_date + datetime.timedelta(days=plan["days"])

    code = make_activation_code()

    ok = dml.add_order(customer[0], texts.PRODUCTS[product], plan["name"], plan["price"], text, code, start_date, end_date)

    if ok == False:
        if dql.transaction_exists(text) == True:
            msg = bot.send_message(message.chat.id, texts.DUPLICATE)
            bot.register_next_step_handler(msg, get_transaction)
        else:
            bot.send_message(message.chat.id, texts.DB_ERROR, reply_markup=main_menu())

        return

    del choices[tid]

    answer = texts.SUCCESS.format(product=texts.PRODUCTS[product], plan=plan["name"], start=str(start_date), end=str(end_date), code=code, support=texts.SUPPORT_ID)

    bot.send_message(message.chat.id, answer, reply_markup=main_menu())


ddl.create_tables()

ddl.log("Bot started")
print("Bot is running...")

bot.infinity_polling()
