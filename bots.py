from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command, CommandStart
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardRemove, LabeledPrice, PreCheckoutQuery, ChatMemberUpdated, FSInputFile
import asyncio
import uuid
import html
import os

TOKEN = "8142806806:AAFl1iE44HlOj3KUJDA4WrvhMnNKYMmc5R8"
PAYMENT_TOKEN = "a780f04dff6f8d179f1b8b8648d7f6ec"

bot = Bot(token=TOKEN)
dp = Dispatcher()

support_groups = []
support_tickets = {}
BOT_ID = None

# Правила сервера
rules = [
    "1. Общие положения",
    " ",
    "1.1. Используя Бот, пользователь подтверждает, что ознакомился и согласен с данными правилами.",
    "1.2. Администрация не несёт ответственности за ошибки при оплате, допущенные пользователем (неверный ник, выбор не той услуги и т.д.).",
    " ",
    "2. Услуги",
    " ",
    "2.1. Бот предоставляет возможность приобрести:",
    "- донат-привилегии;",
    "- внутриигровую валюту;",
    "- иные услуги/товары, указанные в Боте.",
    "2.2. Все услуги являются цифровыми (не материальными) и предоставляются в автомматическом режиме после оплаты.",
    "",
    "3. Оптата",
    " ",
    "3.1. Оплата производится через доступные системы, узаканные в Боте.",
    "3.2. Возврат средств за покупку любогого услугу не предусмотрен.",
    "3.3. Мы не несем отвественности за то, что вы потеряли свои денежные средства а ходе оплаты товара (любой баг, недочет, ошибка в этой сфере нас не касается).",
    " ",
    "4. Запрещено",
    " ",
    "4.1. Пользователю запрещается:",
    "– использовать чужие банковские карты, кошельки или ворованные платежные данные;",
    "– совершать платежи с использованием незаконных методов или поддельных квитанций;",
    "– пытаться изменить или взломать работу Бота;",
    "– выдавать себя за администрацию проекта;",
    "– злоупотреблять функциями возврата платежей (чарджбэк);",
    "– использовать Бот в целях мошенничества или передачи данных третьим лицам.",
    " ",
    "5. Конфиденциальность",
    "",
    "5.1. Бот обрабатывает только те данные, которые необходимы для оказания услуг (никнейм, ID платежа и т.п.).",
    "5.2. Персональные данные пользователей не передаются третьим лицам, за исключением случаев, предусмотренных законом.",
    " ",
    "6. Обратная связь",
    " ",
    "6.1 По вопросам оплаты, работы Бота или получения услуг пользователь может обратиться в поддержку по адресу/ссылке, указанной в разделе «Поддержка» Бота.",
    ""
]

# Данные о донатах
donates = {
    "⚪️ Panda": {"price": 399, "desc": "Это донатный ранг для сервера BekWorld"},
    "🟠 Baron": {"price": 299, "desc": "Это донатный ранг для сервера BekWorld"},
    "🔴 Atom": {"price": 209, "desc": "Это донатный ранг для сервера BekWorld"},
    "🟣 Nuton": {"price": 149, "desc": "Это донатный ранг для сервера BekWorld"},
    "🟡 Titan": {"price": 99, "desc": "Это донатный ранг для сервера BekWorld"},
    "🔵 Trion": {"price": 59, "desc": "Это донатный ранг для сервера BekWorld"},
    "🟢 Ring": {"price": 29, "desc": "Это донатный ранг для сервера BekWorld"},
}

# Данные о кейсах
cases = {
    "Донат": {
        "3": {"price": 49, "desc": "Это кейс с донатами на сервере BekWorld"},
        "10": {"price": 149, "desc": "Это кейс с донатами на сервере BekWorld"},
        "25": {"price": 249, "desc": "Это кейс с донатами на сервере BekWorld"},
    },
    "Валюта": {
        "5": {"price": 29, "desc": "Это кейс с валютой на сервере BekWorld"},
        "10": {"price": 109, "desc": "Это кейс с валютой на сервере BekWorld"},
        "25": {"price": 199, "desc": "Это кейс с валютой на сервере BekWorld"},
    },
    "Ягода": {
        "1": {"price": 79, "desc": "Это кейс с ягодами на сервере BekWorld"},
        "3": {"price": 199, "desc": "Это кейс с ягодами на сервере BekWorld"},
        "5": {"price": 349, "desc": "Это кейс с ягодами на сервере BekWorld"},
    }
}

# Данные об услугах
services = {
    "Разбан": {"price": 149, "desc": "Снятие бана на сервера BekWorld"},
    "Размут": {"price": 79, "desc": "Снятие мута на сервере BekWorld"},
}

# Состояние пользователей
user_states = {}

# Главная клавиатура с кнопкой "Поддержка"
main_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="👑 Привилегии")],
        [KeyboardButton(text="🪙 Покупка игровой валюты")],
        [KeyboardButton(text="📦 Кейсы")],
        [KeyboardButton(text="⚙️ Услуги")],
        [KeyboardButton(text="📞 Поддержка")],
    ],
    resize_keyboard=True
)

# Inline клавиатура для поддержки
def get_support_inline_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="⭐️ Создать", callback_data="support_create"),
            InlineKeyboardButton(text="❌ Закрыть", callback_data="support_close")
        ]
    ])

# Inline клавиатура для отмены заявки в поддержке
def get_support_cancel_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="❌ Отменить заявку", callback_data="support_cancel")]
    ])

# Inline клавиатура с Донатами (вертикально)
def get_donate_inline_keyboard():
    buttons = [
        [InlineKeyboardButton(text=f"{name} - {data['price']}₽", callback_data=f"donate_{name}")]
        for name, data in donates.items()
    ]
    buttons.append([InlineKeyboardButton(text="⬅ Назад", callback_data="back_main")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)

# Inline клавиатура с типами кейсов
def get_case_type_keyboard():
    buttons = [
        [InlineKeyboardButton(text="💎 Кейс с донатами", callback_data="case_type_Донат")],
        [InlineKeyboardButton(text="💰 Кейс с валютой", callback_data="case_type_Валюта")],
        [InlineKeyboardButton(text="🫐 Кейс с ягодами", callback_data="case_type_Ягода")],
        [InlineKeyboardButton(text="⬅ Назад", callback_data="back_main")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)

# Inline клавиатура с количеством кейсов (вертикально)
def get_case_quantity_keyboard(case_type):
    quantities = cases[case_type]
    buttons = [
        [InlineKeyboardButton(text=f"🗝️ {quantity} кейс с {case_type.lower()} - {data['price']}₽",
                             callback_data=f"case_{case_type}_{quantity}")]
        for quantity, data in quantities.items()
    ]
    buttons.append([InlineKeyboardButton(text="⬅ Назад", callback_data="back_to_case_types")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)

# Inline клавиатура с услугами
def get_service_inline_keyboard():
    buttons = [
        [InlineKeyboardButton(text="🔓 Разбан - 149₽", callback_data="service_Разбан")],
        [InlineKeyboardButton(text="🔈 Размут - 79₽", callback_data="service_Размут")],
        [InlineKeyboardButton(text="⬅ Назад", callback_data="back_main")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)

# Inline клавиатура для возврата при вводе количества валюты
def get_back_to_main_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⬅ Назад", callback_data="back_main")]
    ])

# Клавиатура для выбранного Доната, кейса, валюты или услуги
def get_action_keyboard(item_type, item_name, quantity=None):
    prefix = "case" if item_type == "case" else "donate" if item_type == "donate" else "currency" if item_type == "currency" else "service"
    name = f"{item_name}_{quantity}" if quantity else item_name
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Купить", callback_data=f"buy_{prefix}_{name}"),
         InlineKeyboardButton(text="🎟️ Промокод", callback_data=f"promo_{prefix}_{name}")],
        [InlineKeyboardButton(text="✏️ Изменить никнейм", callback_data=f"change_nickname_{prefix}_{name}"),
         InlineKeyboardButton(text="❌ Отмена", callback_data="cancel")],
        [InlineKeyboardButton(text="⬅ Назад", callback_data=f"back_to_list_{prefix}")]
    ])

# Клавиатура для подтверждения покупки
def get_confirmation_keyboard(item_type, item_name, quantity=None):
    prefix = "case" if item_type == "case" else "donate" if item_type == "donate" else "currency" if item_type == "currency" else "service"
    name = f"{item_name}_{quantity}" if quantity else item_name
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="✅ Подтверждаю", callback_data=f"confirm_{prefix}_{name}"),
            InlineKeyboardButton(text="❌ Отказываю", callback_data=f"reject_{prefix}_{name}")
        ],
        [
            InlineKeyboardButton(text="⬅ Назад", callback_data=f"back_to_item_{prefix}_{name}")
        ]
    ])

# Клавиатура для возврата при вводе никнейма
def get_back_to_previous_keyboard(item_type, item_name, quantity=None):
    if item_type == "case" and quantity is None:
        return InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="⬅ Назад", callback_data=f"back_to_quantity_{item_name}")]
        ])
    if item_type == "currency":
        return InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="⬅ Назад", callback_data=f"back_to_item_currency_{item_name}_{quantity}")]
        ])
    prefix = "donate" if item_type == "donate" else "case" if item_type == "case" else "service"
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⬅ Назад", callback_data=f"back_to_list_{prefix}")]
    ])

# Клавиатура для возврата при неверном промокоде или изменении никнейма/промокода
def get_back_to_item_keyboard(item_type, item_name, quantity=None):
    prefix = "case" if item_type == "case" else "donate" if item_type == "donate" else "currency" if item_type == "currency" else "service"
    name = f"{item_name}_{quantity}" if quantity else item_name
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⬅ Назад", callback_data=f"back_to_item_{prefix}_{name}")]
    ])

# Получение цены с учетом скидки
def get_discounted_price(user_id, item_type, item_name, quantity=None):
    try:
        if item_type == "donate":
            if item_name not in donates:
                raise KeyError(f"Invalid donate item: {item_name}")
            price = donates[item_name]["price"]
        elif item_type == "case":
            q_str = str(quantity) if quantity is not None else None
            if item_name not in cases or (q_str is not None and q_str not in cases[item_name]):
                raise KeyError(f"Invalid case item or quantity: {item_name}, {quantity}")
            price = cases[item_name][q_str]["price"]
        elif item_type == "currency":
            if not isinstance(quantity, int) or quantity < 50 or quantity > 10000:
                raise ValueError(f"Invalid currency quantity: {quantity}")
            price = quantity
            if 5000 <= quantity <= 10000:
                price = int(quantity * 0.7)  # 30% discount for 5000-10000
        elif item_type == "service":
            if item_name not in services:
                raise KeyError(f"Invalid service item: {item_name}")
            price = services[item_name]["price"]
        else:
            raise ValueError(f"Invalid item_type: {item_type}")
        if (user_id in user_states and user_states[user_id].get("promo_applied") and
                user_states[user_id]["item_name"] == item_name and
                user_states[user_id]["item_type"] == item_type and
                (quantity is None or user_states[user_id]["quantity"] == quantity)):
            return int(price * 0.7)  # Additional 30% promo discount
        return price
    except (KeyError, ValueError) as e:
        print(f"Error in get_discounted_price: {e}")
        return 0

# Получение текущего промокода
def get_promo_code(user_id, item_type, item_name, quantity=None):
    if (user_id in user_states and user_states[user_id].get("promo_applied") and
            user_states[user_id]["item_name"] == item_name and
            user_states[user_id]["item_type"] == item_type and
            (quantity is None or user_states[user_id]["quantity"] == quantity)):
        return "bw2025"
    return "Нет"

# Получение имени файла фото
def get_photo_filename(item_type, item_name):
    base_path = os.path.join(os.path.dirname(__file__), "img")  # Путь к папке img относительно скрипта
    if item_type == "donate":
        # Убираем эмодзи и приводим к нижнему регистру
        name_without_emoji = item_name.split(" ", 1)[1].lower() if " " in item_name else item_name.lower()
        return os.path.join(base_path, f"{name_without_emoji}.png")
    elif item_type == "case" or item_type == "currency":
        return os.path.join(base_path, "case.png")
    elif item_type == "service":
        if item_name == "Разбан":
            return os.path.join(base_path, "unban.png")
        elif item_name == "Размут":
            return os.path.join(base_path, "unmute.png")
    return None

# /start
@dp.message(CommandStart())
async def start_command(message: types.Message):
    await message.answer("Привет! 👋 Выбери действие:", reply_markup=main_keyboard)

# /rules
@dp.message(Command("rules"))
async def rules_command(message: types.Message):
    rules_text = "<b>📜 Внутренние правила Телеграм-бота BekWorld:</b>\n\n" + "\n".join(rules)
    await message.answer(rules_text, parse_mode="HTML", reply_markup=main_keyboard)

# Обработка неизвестных команд
@dp.message(lambda m: m.text and m.text.startswith('/') and not m.text.startswith(('/start', '/rules')))
async def unknown_command(message: types.Message):
    await message.answer(
        "⚠️ Вы ввели неправильную команду, произошла ошибка, свяжитесь с поддержкой.",
        reply_markup=main_keyboard
    )

# Нажатие "Поддержка"
@dp.message(lambda m: m.text == "📞 Поддержка")
async def support_command(message: types.Message):
    user_id = message.from_user.id
    user_states[user_id] = {
        "state": "support_initial",
        "nickname": user_states.get(user_id, {}).get("nickname", ""),
        "promo_applied": user_states.get(user_id, {}).get("promo_applied", False)
    }
    await message.answer(
        "<b>👨‍💻 Связь с технической поддержкой:</b>\n\n"
        "<i>Нажмите \"Создать\", чтобы отправить вопрос тех поддержке, или \"Закрыть\", чтобы отменить отправку</i>"
        "",
        parse_mode="HTML",
        reply_markup=get_support_inline_keyboard()
    )

# Нажатие "Создать" в поддержке
@dp.callback_query(lambda c: c.data == "support_create")
async def support_create(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    if user_id not in user_states:
        user_states[user_id] = {
            "nickname": "",
            "promo_applied": False
        }
    if user_states.get(user_id, {}).get("state") == "support_submitted":
        try:
            await callback.message.delete()
        except:
            pass
        await callback.message.answer(
            "⚠️ Заявка не найдена, она отменена или удалена пользователем.",
            reply_markup=main_keyboard
        )
        return
    user_states[user_id]["state"] = "support_awaiting_description"
    try:
        await callback.message.delete()
    except:
        pass
    await callback.message.answer(
        "<b>💬 Опишите суть вашей проблемы или предложения.</b>\n\n"
        "Если вам не удобно писать в Telegram, мы можем предложить вам альтернативные варианты:\n"
        "Support: t.me/BekWorldSupport\n"
        "Discord: https://discord.gg/bekworld\n"
        "Gmail: support@bekworld.com",
        parse_mode="HTML",
        reply_markup=get_support_cancel_keyboard(),
        disable_web_page_preview=True
    )

# Нажатие "Закрыть" или "Отменить заявку" в поддержке
@dp.callback_query(lambda c: c.data in ["support_close", "support_cancel"])
async def support_close(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    if user_states.get(user_id, {}).get("state") == "support_submitted":
        try:
            await callback.message.delete()
        except:
            pass
        await callback.message.answer(
            "⚠️ Заявка не найдена, она отменена или удалена пользователем.",
            reply_markup=main_keyboard
        )
        return
    try:
        await callback.message.delete()
    except:
        pass
    await callback.message.answer("❌ Ваша заявка закрыта.", reply_markup=main_keyboard)
    if user_id in user_states:
        del user_states[user_id]

# Обработка ввода описания проблемы в поддержке
@dp.message(lambda m: m.from_user.id in user_states and user_states[m.from_user.id].get("state") == "support_awaiting_description")
async def process_support_description(message: types.Message):
    user_id = message.from_user.id
    description = message.text.strip()
    if not description:
        await message.answer(
            "⚠️ Описание не может быть пустым. Пожалуйста, опишите вашу проблему или предложение:",
            reply_markup=get_support_cancel_keyboard()
        )
        return
    user_states[user_id]["state"] = "support_submitted"
    # Forward to groups
    user_name = message.from_user.full_name or f"User {user_id}"
    username = message.from_user.username
    user_id_str = str(user_id)
    if username:
        user_info = f'<a href="https://t.me/{username}">@{username}</a> (ID: {user_id_str})'
    else:
        user_info = f'<a href="tg://user/?id={user_id}">{user_name} (ID: {user_id_str})</a>'
    text_to_group = f"{user_info}\nТекст:\n\" <i>{html.escape(description)}</i> \""
    for group_id in support_groups:
        try:
            sent_msg = await bot.send_message(group_id, text_to_group, parse_mode="HTML")
            support_tickets[(group_id, sent_msg.message_id)] = user_id
        except Exception as e:
            print(f"Error sending to group {group_id}: {e}")
    await message.answer(
        "✅ Вопрос был отправлен технической поддержке! Ожидайте ответа!\n\n"
        "<i>Если ответ не поступил, просьба воспользоваться альтернативными способами связи с технической поддержкой:</i>\n"
        "Support: t.me/BekWorldSupport\n"
        "Discord: https://discord.gg/bekworld\n"
        "Gmail: support@bekworld.com",
        parse_mode="HTML",
        reply_markup=main_keyboard,
        disable_web_page_preview=True
    )
    if user_id in user_states:
        del user_states[user_id]

# Handler for group replies
@dp.message(lambda m: m.chat.type in ("group", "supergroup"))
async def handle_group_reply(message: types.Message):
    if message.reply_to_message and message.text:
        key = (message.chat.id, message.reply_to_message.message_id)
        if key in support_tickets:
            user_id = support_tickets[key]
            reply_text = f"❤ Ответ от техническому поддержку:\n\" <i>{html.escape(message.text)}</i> \""
            inline_kb = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="Написать", callback_data="support_create")]
            ])
            try:
                await bot.send_message(user_id, reply_text, parse_mode="HTML", reply_markup=inline_kb)
            except Exception as e:
                print(f"Error sending reply to user {user_id}: {e}")

# Handler for bot added to group
@dp.my_chat_member()
async def handle_bot_added(update: ChatMemberUpdated):
    if update.chat.type in ("group", "supergroup") and update.new_chat_member.user.id == BOT_ID and update.new_chat_member.status in ("member", "administrator", "creator"):
        if update.chat.id not in support_groups:
            support_groups.append(update.chat.id)

# Нажатие "Купить донат"
@dp.message(lambda m: m.text == "👑 Привилегии")
async def buy_donate(message: types.Message):
    await message.answer(
        "<b>💎 Выберите донат:</b>",
        parse_mode="HTML",
        reply_markup=get_donate_inline_keyboard()
    )

# Нажатие "Купить кейсы"
@dp.message(lambda m: m.text == "📦 Кейсы")
async def buy_cases(message: types.Message):
    await message.answer(
        "<b>📦 Выберите кейс:</b>",
        parse_mode="HTML",
        reply_markup=get_case_type_keyboard()
    )

# Нажатие "Покупка игровой валюты"
@dp.message(lambda m: m.text == "🪙 Покупка игровой валюты")
async def buy_currency(message: types.Message):
    user_id = message.from_user.id
    user_states[user_id] = {
        "item_type": "currency",
        "item_name": "Ягоды",
        "awaiting_quantity": True,
        "nickname": user_states.get(user_id, {}).get("nickname", ""),
        "promo_applied": user_states.get(user_id, {}).get("promo_applied", False),
        "quantity": user_states.get(user_id, {}).get("quantity", None)
    }
    await message.answer(
        "<b>🔢 Выберите количество:</b>\n"
        "<blockquote>(минимальное кол-во: 50)\n"
        "(максимальное кол-во: 10000)</blockquote>",
        parse_mode="HTML",
        reply_markup=get_back_to_main_keyboard()
    )

# Нажатие "Услуги"
@dp.message(lambda m: m.text == "⚙️ Услуги")
async def buy_services(message: types.Message):
    await message.answer(
        "<b>Выберите услугу:</b>",
        parse_mode="HTML",
        reply_markup=get_service_inline_keyboard()
    )

# Обработка ввода количества валюты
@dp.message(lambda m: m.from_user.id in user_states and user_states[m.from_user.id].get("awaiting_quantity"))
async def process_currency_quantity(message: types.Message):
    user_id = message.from_user.id
    try:
        quantity = int(message.text.strip())
        if quantity < 50 or quantity > 10000:
            await message.answer("⚠️ Ошибка: количество должно быть от 50 до 10000. Попробуйте снова:",
                               reply_markup=get_back_to_main_keyboard())
            return
        user_states[user_id]["quantity"] = quantity
        user_states[user_id]["awaiting_quantity"] = False

        if user_states[user_id]["nickname"]:  # Если никнейм уже есть
            item_type = user_states[user_id]["item_type"]
            item_name = user_states[user_id]["item_name"]
            nickname = user_states[user_id]["nickname"]
            price = get_discounted_price(user_id, item_type, item_name, quantity)
            promo_code = get_promo_code(user_id, item_type, item_name, quantity)
            message_text = (
                f"💸 <b>Валюта:</b> {item_name}\n"
                f"🔢 <b>Количество:</b> {quantity}\n"
                f"💰 <b>Цена:</b> {price}₽\n"
                f"👤 <b>Никнейм:</b> {nickname}\n"
                f"🎟️ <b>Промокод:</b> {promo_code}"
            )
            filename = get_photo_filename(item_type, item_name)
            if filename and os.path.exists(filename):
                await message.answer_photo(
                    photo=FSInputFile(filename),
                    caption=message_text,
                    parse_mode="HTML",
                    reply_markup=get_action_keyboard(item_type, item_name, quantity)
                )
            else:
                await message.answer(
                    message_text,
                    parse_mode="HTML",
                    reply_markup=get_action_keyboard(item_type, item_name, quantity)
                )
        else:  # Запрашиваем никнейм
            user_states[user_id]["awaiting_nickname"] = True
            await message.answer(
                "<b>✏️ Введите никнейм:</b>",
                parse_mode="HTML",
                reply_markup=get_back_to_previous_keyboard("currency", "Ягоды", quantity)
            )
    except ValueError:
        await message.answer("⚠️ Ошибка: введите число от 50 до 10000. Попробуйте снова:",
                           reply_markup=get_back_to_main_keyboard())

# Выбор типа кейса
@dp.callback_query(lambda c: c.data.startswith("case_type_"))
async def select_case_type(callback: types.CallbackQuery):
    case_type = callback.data.split("_")[2]
    user_id = callback.from_user.id
    user_states[user_id] = {
        "item_type": "case",
        "item_name": case_type,
        "nickname": user_states.get(user_id, {}).get("nickname", ""),
        "promo_applied": user_states.get(user_id, {}).get("promo_applied", False)
    }
    await callback.message.edit_text(
        "<b>🔢 Количество кейсов:</b>",
        parse_mode="HTML",
        reply_markup=get_case_quantity_keyboard(case_type)
    )

# Запрос никнейма после выбора Доната, кейса или услуги или показ информации
@dp.callback_query(lambda c: c.data.startswith("donate_") or c.data.startswith("case_") or c.data.startswith("service_"))
async def request_nickname_or_show_item(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    data = callback.data.split("_")
    item_type = "donate" if data[0] == "donate" else "case" if data[0] == "case" else "service"
    item_name = data[1]
    quantity = data[2] if item_type == "case" and len(data) > 2 else None  # str for case

    user_states[user_id] = {
        "item_type": item_type,
        "item_name": item_name,
        "quantity": quantity,
        "promo_applied": user_states.get(user_id, {}).get("promo_applied", False),
        "nickname": user_states.get(user_id, {}).get("nickname", "")
    }

    if not user_states[user_id]["nickname"]:  # Если никнейм не задан
        user_states[user_id]["awaiting_nickname"] = True
        await callback.message.edit_text(
            "<b>✏️ Введите никнейм:</b>",
            parse_mode="HTML",
            reply_markup=get_back_to_previous_keyboard(item_type, item_name, quantity)
        )
    else:  # Если никнейм уже есть, показываем информацию
        price = get_discounted_price(user_id, item_type, item_name, quantity)
        promo_code = get_promo_code(user_id, item_type, item_name, quantity)
        if item_type == "donate":
            item_data = donates.get(item_name, {"desc": "Описание недоступно"})
            message_text = (
                f"⚡️ <b>Донат:</b> {item_name}\n"
                f"💰 <b>Цена:</b> {price}₽\n"
                f"👤 <b>Никнейм:</b> {user_states[user_id]['nickname']}\n"
                f"🎟️ <b>Промокод:</b> {promo_code}\n"
                f"<b>Описание:</b> {item_data['desc']}"
            )
        elif item_type == "case":
            item_data = cases.get(item_name, {}).get(str(quantity), {"desc": "Описание недоступно"})  # str(quantity)
            message_text = (
                f"💠 <b>Кейс:</b> {item_name}\n"
                f"🔢 <b>Количество:</b> {quantity}\n"
                f"💰 <b>Цена:</b> {price}₽\n"
                f"👤 <b>Никнейм:</b> {user_states[user_id]['nickname']}\n"
                f"🎟️ <b>Промокод:</b> {promo_code}\n"
                f"<b>Описание:</b> {item_data['desc']}"
            )
        else:  # service
            item_data = services.get(item_name, {"desc": "Описание недоступно"})
            message_text = (
                f"💣 <b>Услуга:</b> {item_name}\n"
                f"💰 <b>Цена:</b> {price}₽\n"
                f"👤 <b>Никнейм:</b> {user_states[user_id]['nickname']}\n"
                f"🎟️ <b>Промокод:</b> {promo_code}\n"
                f"<b>Описание:</b> {item_data['desc']}"
            )
        filename = get_photo_filename(item_type, item_name)
        await callback.message.delete()
        if filename and os.path.exists(filename):
            await callback.message.answer_photo(
                photo=FSInputFile(filename),
                caption=message_text,
                parse_mode="HTML",
                reply_markup=get_action_keyboard(item_type, item_name, quantity)
            )
        else:
            if filename:
                await callback.message.answer(f"⚠️ Изображение для {item_name} не найдено.", parse_mode="HTML")
            await callback.message.answer(
                message_text,
                parse_mode="HTML",
                reply_markup=get_action_keyboard(item_type, item_name, quantity)
            )

# Обработка ввода никнейма
@dp.message(lambda m: m.from_user.id in user_states and user_states[m.from_user.id].get("awaiting_nickname"))
async def process_nickname(message: types.Message):
    user_id = message.from_user.id
    nickname = message.text.strip()
    item_type = user_states[user_id]["item_type"]
    item_name = user_states[user_id]["item_name"]
    quantity = user_states[user_id].get("quantity")

    user_states[user_id]["nickname"] = nickname
    user_states[user_id]["awaiting_nickname"] = False

    price = get_discounted_price(user_id, item_type, item_name, quantity)
    promo_code = get_promo_code(user_id, item_type, item_name, quantity)
    if item_type == "donate":
        item_data = donates.get(item_name, {"desc": "Описание недоступно"})
        message_text = (
            f"⚡️ <b>Донат:</b> {item_name}\n"
            f"💰 <b>Цена:</b> {price}₽\n"
            f"👤 <b>Никнейм:</b> {nickname}\n"
            f"🎟️ <b>Промокод:</b> {promo_code}\n"
            f"<b>Описание:</b> {item_data['desc']}"
        )
    elif item_type == "case":
        item_data = cases.get(item_name, {}).get(str(quantity), {"desc": "Описание недоступно"})
        message_text = (
            f"💠 <b>Кейс:</b> {item_name}\n"
            f"🔢 <b>Количество:</b> {quantity}\n"
            f"💰 <b>Цена:</b> {price}₽\n"
            f"👤 <b>Никнейм:</b> {nickname}\n"
            f"🎟️ <b>Промокод:</b> {promo_code}\n"
            f"<b>Описание:</b> {item_data['desc']}"
        )
    elif item_type == "service":
        item_data = services.get(item_name, {"desc": "Описание недоступно"})
        message_text = (
            f"💣 <b>Услуга:</b> {item_name}\n"
            f"💰 <b>Цена:</b> {price}₽\n"
            f"👤 <b>Никнейм:</b> {nickname}\n"
            f"🎟️ <b>Промокод:</b> {promo_code}\n"
            f"<b>Описание:</b> {item_data['desc']}"
        )
    else:  # currency
        message_text = (
            f"💸 <b>Валюта:</b> {item_name}\n"
            f"🔢 <b>Количество:</b> {quantity}\n"
            f"💰 <b>Цена:</b> {price}₽\n"
            f"👤 <b>Никнейм:</b> {nickname}\n"
            f"🎟️ <b>Промокод:</b> {promo_code}"
        )
    filename = get_photo_filename(item_type, item_name)
    if filename and os.path.exists(filename):
        await message.answer_photo(
            photo=FSInputFile(filename),
            caption=message_text,
            parse_mode="HTML",
            reply_markup=get_action_keyboard(item_type, item_name, quantity)
        )
    else:
        if filename:
            await message.answer(f"⚠️ Изображение для {item_name} не найдено.", parse_mode="HTML")
        await message.answer(
            message_text,
            parse_mode="HTML",
            reply_markup=get_action_keyboard(item_type, item_name, quantity)
        )

# Нажатие "Изменить никнейм"
@dp.callback_query(lambda c: c.data.startswith("change_nickname_"))
async def change_nickname(callback: types.CallbackQuery):
    data = callback.data.split("_")
    item_type = data[2]
    item_name = data[3]
    quantity = data[4] if len(data) > 4 else None  # str initially
    if item_type == "currency" and quantity is not None:
        quantity = int(quantity)
    user_id = callback.from_user.id
    user_states[user_id] = {
        "item_type": item_type,
        "item_name": item_name,
        "quantity": quantity,
        "nickname": user_states.get(user_id, {}).get("nickname", ""),
        "promo_applied": user_states.get(user_id, {}).get("promo_applied", False),
        "awaiting_nickname": True
    }
    try:
        await callback.message.delete()  # Удаляем старое сообщение
    except:
        pass  # Игнорируем ошибку, если сообщение уже удалено
    await callback.message.answer(
        "<b>✏️ Введите никнейм:</b>",
        parse_mode="HTML",
        reply_markup=get_back_to_item_keyboard(item_type, item_name, quantity)
    )

# Нажатие "Изменить промокод"
@dp.callback_query(lambda c: c.data.startswith("promo_"))
async def promo_action(callback: types.CallbackQuery):
    data = callback.data.split("_")
    item_type = data[1]
    item_name = data[2]
    quantity = data[3] if len(data) > 3 else None  # str initially
    if item_type == "currency" and quantity is not None:
        quantity = int(quantity)
    user_id = callback.from_user.id
    user_states[user_id] = {
        "item_type": item_type,
        "item_name": item_name,
        "quantity": quantity,
        "nickname": user_states.get(user_id, {}).get("nickname", ""),
        "promo_applied": user_states.get(user_id, {}).get("promo_applied", False),
        "awaiting_promo": True
    }
    try:
        await callback.message.delete()  # Удаляем старое сообщение
    except:
        pass  # Игнорируем ошибку, если сообщение уже удалено
    await callback.message.answer(
        "<b>🎟️ Введите промокод:</b>",
        parse_mode="HTML",
        reply_markup=get_back_to_item_keyboard(item_type, item_name, quantity)
    )

# Обработка ввода промокода
@dp.message(lambda m: m.from_user.id in user_states and user_states[m.from_user.id].get("awaiting_promo"))
async def process_promo_code(message: types.Message):
    user_id = message.from_user.id
    promo_code = message.text.strip()
    item_type = user_states[user_id]["item_type"]
    item_name = user_states[user_id]["item_name"]
    quantity = user_states[user_id].get("quantity")
    nickname = user_states[user_id].get("nickname", "")

    if promo_code.lower() == "bw2025":
        user_states[user_id]["promo_applied"] = True
        price = get_discounted_price(user_id, item_type, item_name, quantity)
        await message.answer("✅ Вы успешно активировали промокод! Скидка 30% применена.")
        if item_type == "donate":
            item_data = donates.get(item_name, {"desc": "Описание недоступно"})
            message_text = (
                f"⚡️ <b>Донат:</b> {item_name}\n"
                f"💰 <b>Цена:</b> {price}₽\n"
                f"👤 <b>Никнейм:</b> {nickname}\n"
                f"🎟️ <b>Промокод:</b> bw2025\n"
                f"<b>Описание:</b> {item_data['desc']}"
            )
        elif item_type == "case":
            item_data = cases.get(item_name, {}).get(str(quantity), {"desc": "Описание недоступно"})  # str(quantity)
            message_text = (
                f"💠 <b>Кейс:</b> {item_name}\n"
                f"🔢 <b>Количество:</b> {quantity}\n"
                f"💰 <b>Цена:</b> {price}₽\n"
                f"👤 <b>Никнейм:</b> {nickname}\n"
                f"🎟️ <b>Промокод:</b> bw2025\n"
                f"<b>Описание:</b> {item_data['desc']}"
            )
        elif item_type == "service":
            item_data = services.get(item_name, {"desc": "Описание недоступно"})
            message_text = (
                f"💣 <b>Услуга:</b> {item_name}\n"
                f"💰 <b>Цена:</b> {price}₽\n"
                f"👤 <b>Никнейм:</b> {nickname}\n"
                f"🎟️ <b>Промокод:</b> bw2025\n"
                f"<b>Описание:</b> {item_data['desc']}"
            )
        else:  # currency
            message_text = (
                f"💸 <b>Валюта:</b> {item_name}\n"
                f"🔢 <b>Количество:</b> {quantity}\n"
                f"💰 <b>Цена:</b> {price}₽\n"
                f"👤 <b>Никнейм:</b> {nickname}\n"
                f"🎟️ <b>Промокод:</b> bw2025"
            )
        filename = get_photo_filename(item_type, item_name)
        if filename and os.path.exists(filename):
            await message.answer_photo(
                photo=FSInputFile(filename),
                caption=message_text,
                parse_mode="HTML",
                reply_markup=get_action_keyboard(item_type, item_name, quantity)
            )
        else:
            await message.answer(
                message_text,
                parse_mode="HTML",
                reply_markup=get_action_keyboard(item_type, item_name, quantity)
            )
        user_states[user_id]["awaiting_promo"] = False
    else:
        await message.answer(
            "⚠️ Неверный промокод. Попробуйте снова:",
            reply_markup=get_back_to_item_keyboard(item_type, item_name, quantity)
        )

# Нажатие "Назад" при неверном промокоде или изменении никнейма/промокода
@dp.callback_query(lambda c: c.data.startswith("back_to_item_"))
async def back_to_item(callback: types.CallbackQuery):
    data = callback.data.split("_")
    user_id = callback.from_user.id
    prefix = data[3]
    item_name = data[4]
    quantity = data[5] if len(data) > 5 else None  # str initially

    item_type = "donate" if prefix == "donate" else "case" if prefix == "case" else "currency" if prefix == "currency" else "service"

    if item_type == "case" and quantity is not None:
        quantity = str(quantity)
    elif item_type == "currency" and quantity is not None:
        quantity = int(quantity)

    if user_id not in user_states:
        user_states[user_id] = {
            "item_type": item_type,
            "item_name": item_name,
            "quantity": quantity,
            "nickname": "",
            "promo_applied": False
        }
    else:
        existing_quantity = user_states[user_id].get("quantity")
        if existing_quantity is not None:
            if item_type == "case" and not isinstance(existing_quantity, str):
                existing_quantity = str(existing_quantity)
            elif item_type == "currency" and not isinstance(existing_quantity, int):
                try:
                    existing_quantity = int(existing_quantity)
                except:
                    existing_quantity = None
        quantity = existing_quantity if quantity is None else quantity

        user_states[user_id].update({
            "item_type": item_type,
            "item_name": item_name,
            "quantity": quantity,
            "nickname": user_states.get(user_id, {}).get("nickname", ""),
            "promo_applied": user_states.get(user_id, {}).get("promo_applied", False)
        })

    if item_type == "donate" and item_name not in donates:
        await callback.message.edit_text("⚠️ Ошибка: неверный донат.", reply_markup=main_keyboard)
        if user_id in user_states:
            del user_states[user_id]
        return
    if item_type == "case" and (item_name not in cases or (quantity is not None and str(quantity) not in cases[item_name])):
        await callback.message.edit_text("⚠️ Ошибка: неверный кейс или количество.", reply_markup=main_keyboard)
        if user_id in user_states:
            del user_states[user_id]
        return
    if item_type == "currency" and (
            quantity is None or not isinstance(quantity, int) or quantity < 50 or quantity > 10000):
        await callback.message.edit_text("⚠️ Ошибка: неверное количество валюты.", reply_markup=main_keyboard)
        if user_id in user_states:
            del user_states[user_id]
        return
    if item_type == "service" and item_name not in services:
        await callback.message.edit_text("⚠️ Ошибка: неверная услуга.", reply_markup=main_keyboard)
        if user_id in user_states:
            del user_states[user_id]
        return

    price = get_discounted_price(user_id, item_type, item_name, quantity)
    nickname = user_states[user_id].get("nickname", "")
    promo_code = get_promo_code(user_id, item_type, item_name, quantity)

    if item_type == "donate":
        item_data = donates.get(item_name, {"desc": "Описание недоступно"})
        message_text = (
            f"⚡️ <b>Донат:</b> {item_name}\n"
            f"💰 <b>Цена:</b> {price}₽\n"
            f"👤 <b>Никнейм:</b> {nickname}\n"
            f"🎟️ <b>Промокод:</b> {promo_code}\n"
            f"<b>Описание:</b> {item_data['desc']}"
        )
    elif item_type == "case":
        item_data = cases.get(item_name, {}).get(str(quantity), {"desc": "Описание недоступно"})
        message_text = (
            f"💠 <b>Кейс:</b> {item_name}\n"
            f"🔢 <b>Количество:</b> {quantity}\n"
            f"💰 <b>Цена:</b> {price}₽\n"
            f"👤 <b>Никнейм:</b> {nickname}\n"
            f"🎟️ <b>Промокод:</b> {promo_code}\n"
            f"<b>Описание:</b> {item_data['desc']}"
        )
    elif item_type == "service":
        item_data = services.get(item_name, {"desc": "Описание недоступно"})
        message_text = (
            f"💣 <b>Услуга:</b> {item_name}\n"
            f"💰 <b>Цена:</b> {price}₽\n"
            f"👤 <b>Никнейм:</b> {nickname}\n"
            f"🎟️ <b>Промокод:</b> {promo_code}\n"
            f"<b>Описание:</b> {item_data['desc']}"
        )
    else:  # currency
        message_text = (
            f"💸 <b>Валюта:</b> {item_name}\n"
            f"🔢 <b>Количество:</b> {quantity}\n"
            f"💰 <b>Цена:</b> {price}₽\n"
            f"👤 <b>Никнейм:</b> {nickname}\n"
            f"🎟️ <b>Промокод:</b> {promo_code}"
        )
    filename = get_photo_filename(item_type, item_name)
    await callback.message.delete()
    if filename and os.path.exists(filename):
        await callback.message.answer_photo(
            photo=FSInputFile(filename),
            caption=message_text,
            parse_mode="HTML",
            reply_markup=get_action_keyboard(item_type, item_name, quantity)
        )
    else:
        if filename:
            await callback.message.answer(f"⚠️ Изображение для {item_name} не найдено.", parse_mode="HTML")
        await callback.message.answer(
            message_text,
            parse_mode="HTML",
            reply_markup=get_action_keyboard(item_type, item_name, quantity)
        )
    user_states[user_id]["awaiting_promo"] = False
    user_states[user_id]["awaiting_nickname"] = False

# Нажатие "Назад" к списку донатов, кейсов, валюты или услуг
@dp.callback_query(lambda c: c.data.startswith("back_to_list_"))
async def back_to_list(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    item_type = callback.data.split("_")[3]
    try:
        await callback.message.delete()  # Удаляем старое сообщение
    except:
        pass  # Игнорируем ошибку, если сообщение уже удалено или недоступно

    if item_type == "donate":
        await callback.message.answer(
            "<b>💎 Выберите донат:</b>",
            parse_mode="HTML",
            reply_markup=get_donate_inline_keyboard()
        )
    elif item_type == "case":
        await callback.message.answer(
            "<b>📦 Выберите кейс:</b>",
            parse_mode="HTML",
            reply_markup=get_case_type_keyboard()
        )
    elif item_type == "service":
        await callback.message.answer(
            "<b>Выберите услугу:</b>",
            parse_mode="HTML",
            reply_markup=get_service_inline_keyboard()
        )
    else:  # currency
        user_states[user_id] = {
            "item_type": "currency",
            "item_name": "Ягоды",
            "awaiting_quantity": True,
            "nickname": user_states.get(user_id, {}).get("nickname", ""),
            "promo_applied": user_states.get(user_id, {}).get("promo_applied", False),
            "quantity": user_states.get(user_id, {}).get("quantity", None)
        }
        await callback.message.answer(
            "<b>🔢 Выберите количество:</b>\n"
            "<blockquote>(минимальное кол-во: 50)\n"
            "(максимальное кол-во: 10000)</blockquote>",
            parse_mode="HTML",
            reply_markup=get_back_to_main_keyboard()
        )
    if user_id in user_states:
        user_states[user_id]["awaiting_nickname"] = False
        user_states[user_id]["awaiting_promo"] = False

# Нажатие "Назад" к списку типов кейсов
@dp.callback_query(lambda c: c.data == "back_to_case_types")
async def back_to_case_types(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    await callback.message.edit_text(
        "<b>📦 Выберите кейс:</b>",
        parse_mode="HTML",
        reply_markup=get_case_type_keyboard()
    )
    if user_id in user_states:
        user_states[user_id]["awaiting_nickname"] = False
        user_states[user_id]["awaiting_promo"] = False

# Нажатие "Назад" к списку количеств кейсов
@dp.callback_query(lambda c: c.data.startswith("back_to_quantity_"))
async def back_to_quantity(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    case_type = callback.data.split("_")[3]
    user_states[user_id]["awaiting_nickname"] = False
    user_states[user_id]["awaiting_promo"] = False
    await callback.message.edit_text(
        "<b>🔢 Количество кейсов:</b>",
        parse_mode="HTML",
        reply_markup=get_case_quantity_keyboard(case_type)
    )

# Нажатие "Назад" к вводу количества валюты
@dp.callback_query(lambda c: c.data.startswith("back_to_item_currency_"))
async def back_to_currency_item(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    data = callback.data.split("_")
    item_name = data[4]
    quantity = int(data[5]) if len(data) > 5 else None

    item_type = "currency"
    if user_id not in user_states:
        user_states[user_id] = {
            "item_type": item_type,
            "item_name": item_name,
            "quantity": quantity,
            "nickname": "",
            "promo_applied": False
        }

    quantity = user_states[user_id].get("quantity", quantity)
    item_name = user_states[user_id].get("item_name", item_name)

    if quantity is None or not isinstance(quantity, int) or quantity < 50 or quantity > 10000:
        await callback.message.edit_text("⚠️ Ошибка: неверное количество валюты.", reply_markup=main_keyboard)
        return

    user_states[user_id].update({
        "item_type": item_type,
        "item_name": item_name,
        "quantity": quantity,
        "nickname": user_states.get(user_id, {}).get("nickname", ""),
        "promo_applied": user_states.get(user_id, {}).get("promo_applied", False)
    })

    price = get_discounted_price(user_id, item_type, item_name, quantity)
    nickname = user_states[user_id].get("nickname", "")
    promo_code = get_promo_code(user_id, item_type, item_name, quantity)

    message_text = (
        f"💸 <b>Валюта:</b> {item_name}\n"
        f"🔢 <b>Количество:</b> {quantity}\n"
        f"💰 <b>Цена:</b> {price}₽\n"
        f"👤 <b>Никнейм:</b> {nickname}\n"
        f"🎟️ <b>Промокод:</b> {promo_code}"
    )
    filename = get_photo_filename(item_type, item_name)
    await callback.message.delete()
    if filename and os.path.exists(filename):
        await callback.message.answer_photo(
            photo=FSInputFile(filename),
            caption=message_text,
            parse_mode="HTML",
            reply_markup=get_action_keyboard(item_type, item_name, quantity)
        )
    else:
        await callback.message.answer(
            message_text,
            parse_mode="HTML",
            reply_markup=get_action_keyboard(item_type, item_name, quantity)
        )
    user_states[user_id]["awaiting_nickname"] = False
    user_states[user_id]["awaiting_promo"] = False

# Нажатие "КУПИТЬ✅"
@dp.callback_query(lambda c: c.data.startswith("buy_"))
async def buy_action(callback: types.CallbackQuery):
    data = callback.data.split("_")
    item_type = data[1]
    item_name = data[2]
    quantity = data[3] if len(data) > 3 else None  # str initially
    if item_type == "currency" and quantity is not None:
        quantity = int(quantity)
    user_id = callback.from_user.id

    user_states[user_id].update({
        "item_type": item_type,
        "item_name": item_name,
        "quantity": quantity,
        "nickname": user_states.get(user_id, {}).get("nickname", ""),
        "promo_applied": user_states.get(user_id, {}).get("promo_applied", False)
    })

    message_text = (
        'Я соглашаюсь со всеми условиями '
        '<a href="https://docs.google.com/document/d/1uzQyaiVkXW5iWjxOEeyQnn4bR2AhXkayyyaMx-J7sQM/edit?usp=sharing">пользовательского соглашения</a> ' 'и '
        '<a href="https://docs.google.com/document/d/1EQ5L_MYo9nSv4mc8G4mucZtg3Y1Cuj-35ruNJ96mZb4/edit?usp=sharing">политикой обработки персональных данных</a> '
    )

    try:
        await callback.message.delete()  # Удаляем старое сообщение
    except:
        pass  # Игнорируем ошибку, если сообщение уже удалено
    await callback.message.answer(
        message_text,
        parse_mode="HTML",
        disable_web_page_preview=True,
        reply_markup=get_confirmation_keyboard(item_type, item_name, quantity)
    )

# Нажатие "Подтверждаю" или "Отказываю"
@dp.callback_query(lambda c: c.data.startswith("confirm_") or c.data.startswith("reject_"))
async def handle_confirmation(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    data = callback.data.split("_")
    action = data[0]  # confirm or reject
    item_type = data[1]
    item_name = data[2]
    quantity = data[3] if len(data) > 3 else None  # str initially
    if item_type == "currency" and quantity is not None:
        quantity = int(quantity)

    if action == "confirm":
        price = get_discounted_price(user_id, item_type, item_name, quantity)
        nickname = user_states[user_id].get("nickname", "")
        promo_code = get_promo_code(user_id, item_type, item_name, quantity)

        # Prepare invoice details
        title = item_name
        description = ""
        payload = f"{item_type}_{item_name}_{quantity or ''}_{nickname}_{promo_code}"
        prices = [LabeledPrice(label=item_name, amount=price * 100)]  # Convert to kopecks/cents

        if item_type == "donate":
            item_data = donates.get(item_name, {"desc": "Описание недоступно"})
            description = item_data["desc"]
        elif item_type == "case":
            item_data = cases.get(item_name, {}).get(str(quantity), {"desc": "Описание недоступно"})
            description = f"{item_data['desc']} (Количество: {quantity})"
        elif item_type == "service":
            item_data = services.get(item_name, {"desc": "Описание недоступно"})
            description = item_data["desc"]
        else:  # currency
            description = f"Покупка валюты: {item_name} (Количество: {quantity})"

        # Send invoice
        await bot.send_invoice(
            chat_id=callback.message.chat.id,
            title=title,
            description=description,
            payload=payload,
            provider_token=PAYMENT_TOKEN,
            currency="RUB",
            prices=prices,
            need_name=True,
            need_email=True,
            is_flexible=False
        )
    else:  # reject
        try:
            await callback.message.delete()
        except:
            pass
        await callback.message.answer("❌ Покупка отменена", reply_markup=main_keyboard)
        if user_id in user_states:
            del user_states[user_id]

# Handle pre-checkout query
@dp.pre_checkout_query()
async def process_pre_checkout_query(pre_checkout_query: PreCheckoutQuery):
    await bot.answer_pre_checkout_query(pre_checkout_query.id, ok=True)

# Handle successful payment
@dp.message(lambda message: message.successful_payment is not None)
async def process_successful_payment(message: types.Message):
    user_id = message.from_user.id
    payment = message.successful_payment
    payload = payment.provider_payment_charge_id  # You can parse payload if needed

    # Retrieve item details from user_states
    if user_id not in user_states:
        await message.answer("⚠️ Ошибка: информация о покупке не найдена.", reply_markup=main_keyboard)
        return

    item_type = user_states[user_id]["item_type"]
    item_name = user_states[user_id]["item_name"]
    quantity = user_states[user_id].get("quantity")
    nickname = user_states[user_id].get("nickname", "")
    promo_code = get_promo_code(user_id, item_type, item_name, quantity)
    price = get_discounted_price(user_id, item_type, item_name, quantity)

    # Construct success message
    if item_type == "donate":
        item_data = donates.get(item_name, {"desc": "Описание недоступно"})
        message_text = (
            f"☑️ <b>Вы выбрали донат:</b> {item_name}\n"
            f"💰 <b>Цена:</b> {price}₽\n"
            f"👤 <b>Никнейм:</b> {nickname}\n"
            f"🎟️ <b>Промокод:</b> {promo_code}\n"
            f"✅ Спасибо за покупку!"
        )
    elif item_type == "case":
        item_data = cases.get(item_name, {}).get(str(quantity), {"desc": "Описание недоступно"})
        message_text = (
            f"☑️ <b>Вы выбрали кейс:</b> {item_name}\n"
            f"🔢 <b>Количество:</b> {quantity}\n"
            f"💰 <b>Цена:</b> {price}₽\n"
            f"👤 <b>Никнейм:</b> {nickname}\n"
            f"🎟️ <b>Промокод:</b> {promo_code}\n"
            f"✅ Спасибо за покупку!"
        )
    elif item_type == "service":
        item_data = services.get(item_name, {"desc": "Описание недоступно"})
        message_text = (
            f"☑️ <b>Вы выбрали услугу:</b> {item_name}\n"
            f"💰 <b>Цена:</b> {price}₽\n"
            f"👤 <b>Никнейм:</b> {nickname}\n"
            f"🎟️ <b>Промокод:</b> {promo_code}\n"
            f"✅ Спасибо за покупку!"
        )
    else:  # currency
        message_text = (
            f"☑️ <b>Вы выбрали валюту:</b> {item_name}\n"
            f"🔢 <b>Количество:</b> {quantity}\n"
            f"💰 <b>Цена:</b> {price}₽\n"
            f"👤 <b>Никнейм:</b> {nickname}\n"
            f"🎟️ <b>Промокод:</b> {promo_code}\n"
            f"✅ Спасибо за покупку!"
        )

    await message.answer(message_text, parse_mode="HTML", reply_markup=main_keyboard)
    if user_id in user_states:
        del user_states[user_id]

# Кнопка "Отмена"
@dp.callback_query(lambda c: c.data == "cancel")
async def cancel_action(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    try:
        await callback.message.delete()
    except:
        pass
    await callback.message.answer("❌ Отменено", reply_markup=main_keyboard)
    if user_id in user_states:
        del user_states[user_id]

# Кнопка "Назад" в главное меню
@dp.callback_query(lambda c: c.data == "back_main")
async def back_main(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    try:
        await callback.message.delete()
    except:
        pass
    await callback.message.answer(
        "<b>🏠 Возврат в главное меню:</b>",
        parse_mode="HTML",
        reply_markup=main_keyboard
    )
    if user_id in user_states:
        del user_states[user_id]

async def main():
    global BOT_ID
    me = await bot.get_me()
    BOT_ID = me.id
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())