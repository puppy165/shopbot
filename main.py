# -*- coding: utf-8 -*-
"""
Telegram-бот магазина: каталог по городам/районам, оплата переводом на карту.
Python 3.10+, aiogram 3.x.
Чтобы поменять товары — редактируйте только блок PRODUCTS (name и price).
"""

import asyncio
import logging
import os

from aiogram import Bot, Dispatcher, F, Router
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import CallbackQuery, Message
from aiogram.utils.keyboard import InlineKeyboardBuilder
from dotenv import load_dotenv

load_dotenv()

# ====================== КОНФИГ ======================
BOT_TOKEN = os.getenv("BOT_TOKEN", "")

CARD_NUMBER = "2200 1545 5220 0205"
MANAGER_USERNAME = "operonnn"
REVIEWS_URL = "https://t.me/operonnnotz"
SUPPORT_USERNAME = "@operonnn"
ADMIN_ID = 9032644601

SHOW_REVIEWS = True
SHOW_MANAGER = True
SHOW_CARD = True
SHOW_CATALOG = True

# ====================== ТОВАРЫ ======================
PRODUCTS: dict[str, dict] = {
    "tovar_01": {"name": "Кокаин 0.25г",  "price": 4530,  "description": ""},
    "tovar_02": {"name": "Кокаин 0.50г",  "price": 7112,  "description": ""},
    "tovar_03": {"name": "Амфетамин 0.50г",  "price": 2330,  "description": ""},
    "tovar_04": {"name": "Амфетамин 1.00г",  "price": 4770,  "description": ""},
    "tovar_05": {"name": "A-PVP Кристалл 0.25г",  "price": 1895,  "description": ""},
    "tovar_06": {"name": "A-PVP Кристалл 0.50г",  "price": 3690,  "description": ""},
    "tovar_07": {"name": "A-PVP Кристалл 1.00г",  "price": 5258,  "description": ""},
    "tovar_08": {"name": "A-PVP Мука 0.70г",  "price": 3050,  "description": ""},
    "tovar_09": {"name": "Мефедрон Кристалл 0.50г",  "price": 2483,  "description": ""},
    "tovar_10": {"name": "Мефедрон Кристалл 1.00г", "price": 4217, "description": ""},
    "tovar_11": {"name": "Мефедрон Кристалл 2.00г", "price": 6985, "description": ""},
    "tovar_12": {"name": "Мефедрон Мука 0.50г", "price": 2350, "description": ""},
    "tovar_13": {"name": "Мефедрон Мука 1.00г", "price": 3980, "description": ""},
    "tovar_14": {"name": "Мефедрон Мука 2.00г", "price": 6717, "description": ""},
    "tovar_15": {"name": "Экстази 2.00шт", "price": 4480, "description": ""},
    "tovar_16": {"name": "Экстази 5.00шт", "price": 9820, "description": ""},
    "tovar_17": {"name": "Бошки 1.00г", "price": 2780, "description": ""},
    "tovar_18": {"name": "Бошки 3.00г", "price": 6339, "description": ""},
    "tovar_19": {"name": "Бошки 5.00г", "price": 9640, "description": ""},
    "tovar_20": {"name": "Гашиш Ice-o-lator 0.50г", "price": 2499, "description": ""},
    "tovar_21": {"name": "Гашиш Ice-o-lator 1.00г", "price": 3430, "description": ""},
    "tovar_22": {"name": "Гашиш Ice-o-lator 3.00г", "price": 5609, "description": ""},
    "tovar_23": {"name": "Гашиш Ice-o-lator 7.00г", "price": 10355, "description": ""},
    "tovar_24": {"name": "LSD-25 [220мкг] 2.00шт", "price": 2770, "description": ""},
}

# ====================== ГОРОДА И РАЙОНЫ ======================
CITIES: dict[str, list[str]] = {
    "Москва": ["Центральный", "Северный", "Северо-Восточный", "Восточный",
               "Юго-Восточный", "Южный", "Юго-Западный", "Западный", "Северо-Западный",
               "Зеленоградский", "Новомосковский", "Троицкий"],
    "Санкт-Петербург": ["Адмиралтейский", "Василеостровский", "Выборгский",
                        "Калининский", "Кировский", "Колпинский", "Красногвардейский",
                        "Красносельский", "Кронштадтский", "Курортный", "Московский",
                        "Невский", "Петроградский", "Петродворцовый", "Приморский",
                        "Пушкинский", "Фрунзенский", "Центральный"],
    "Новосибирск": ["Дзержинский", "Железнодорожный", "Заельцовский", "Калининский",
                    "Кировский", "Ленинский", "Октябрьский", "Первомайский",
                    "Советский", "Центральный"],
    "Екатеринбург": ["Верх-Исетский", "Железнодорожный", "Кировский", "Ленинский",
                     "Октябрьский", "Орджоникидзевский", "Чкаловский", "Академический"],
    "Казань": ["Авиастроительный", "Вахитовский", "Кировский", "Московский",
               "Ново-Савиновский", "Приволжский", "Советский"],
    "Красноярск": ["Железнодорожный", "Кировский", "Ленинский", "Октябрьский",
                   "Свердловский", "Советский", "Центральный"],
    "Нижний Новгород": ["Автозаводский", "Канавинский", "Ленинский", "Московский",
                        "Нижегородский", "Приокский", "Советский", "Сормовский"],
    "Челябинск": ["Калининский", "Курчатовский", "Ленинский", "Металлургический",
                  "Советский", "Тракторозаводский", "Центральный"],
    "Уфа": ["Дёмский", "Калининский", "Кировский", "Ленинский", "Октябрьский",
            "Орджоникидзевский", "Советский"],
    "Краснодар": ["Центральный", "Западный", "Прикубанский", "Карасунский"],
    "Самара": ["Железнодорожный", "Кировский", "Красноглинский", "Куйбышевский",
               "Ленинский", "Октябрьский", "Промышленный", "Самарский", "Советский"],
    "Ростов-на-Дону": ["Ворошиловский", "Железнодорожный", "Кировский", "Ленинский",
                       "Октябрьский", "Первомайский", "Пролетарский", "Советский"],
    "Омск": ["Советский", "Кировский", "Центральный", "Октябрьский", "Ленинский"],
    "Воронеж": ["Железнодорожный", "Коминтерновский", "Левобережный", "Ленинский",
                "Советский", "Центральный"],
    "Пермь": ["Дзержинский", "Индустриальный", "Кировский", "Ленинский",
              "Мотовилихинский", "Орджоникидзевский", "Свердловский"],
    "Волгоград": ["Тракторозаводский", "Краснооктябрьский", "Центральный",
                  "Дзержинский", "Ворошиловский", "Советский", "Кировский",
                  "Красноармейский"],
    "Саратов": ["Волжский", "Заводской", "Кировский", "Ленинский", "Октябрьский",
                "Фрунзенский"],
    "Тюмень": ["Восточный", "Калининский", "Ленинский", "Центральный"],
    "Тольятти": ["Автозаводский", "Комсомольский", "Центральный"],
    "Махачкала": ["Кировский", "Ленинский", "Советский"],
    "Барнаул": ["Железнодорожный", "Индустриальный", "Ленинский", "Октябрьский",
                "Центральный"],
    "Ижевск": ["Индустриальный", "Ленинский", "Октябрьский", "Первомайский",
               "Устиновский"],
    "Хабаровск": ["Железнодорожный", "Индустриальный", "Кировский", "Краснофлотский",
                  "Центральный"],
    "Ульяновск": ["Железнодорожный", "Заволжский", "Засвияжский", "Ленинский"],
    "Иркутск": ["Правобережный", "Октябрьский", "Свердловский", "Ленинский"],
    "Владивосток": ["Ленинский", "Первомайский", "Первореченский", "Советский",
                    "Фрунзенский"],
    "Ставрополь": ["Ленинский", "Октябрьский", "Промышленный"],
    "Ярославль": ["Дзержинский", "Заволжский", "Кировский", "Красноперекопский",
                  "Ленинский", "Фрунзенский"],
    "Томск": ["Кировский", "Ленинский", "Октябрьский", "Советский"],
    "Кемерово": ["Центральный", "Ленинский", "Заводский", "Рудничный", "Кировский"],
    "Оренбург": ["Дзержинский", "Ленинский", "Промышленный", "Центральный"],
    "Новокузнецк": ["Центральный", "Заводской", "Кузнецкий", "Новоильинский",
                    "Куйбышевский", "Орджоникидзевский"],
    "Рязань": ["Железнодорожный", "Московский", "Октябрьский", "Советский"],
    "Чебоксары": ["Калининский", "Ленинский", "Московский"],
    "Калининград": ["Ленинградский", "Московский", "Центральный"],
    "Пенза": ["Железнодорожный", "Ленинский", "Октябрьский", "Первомайский"],
    "Киров": ["Ленинский", "Нововятский", "Октябрьский", "Первомайский"],
    "Тула": ["Центральный", "Пролетарский", "Зареченский", "Привокзальный",
             "Советский"],
    "Астрахань": ["Кировский", "Ленинский", "Советский", "Трусовский"],
    "Сочи": ["Адлерский", "Лазаревский", "Хостинский", "Центральный"],
    "Улан-Удэ": ["Железнодорожный", "Октябрьский", "Советский"],
    "Курск": ["Железнодорожный", "Сеймский", "Центральный"],
    "Тверь": ["Заволжский", "Московский", "Пролетарский", "Центральный"],
    "Брянск": ["Бежицкий", "Володарский", "Советский", "Фокинский"],
    "Владимир": ["Ленинский", "Октябрьский", "Фрунзенский"],
    "Чита": ["Железнодорожный", "Ингодинский", "Центральный", "Черновский"],
    "Калуга": ["Ленинский", "Московский", "Октябрьский"],
    "Нижний Тагил": ["Дзержинский", "Ленинский", "Тагилстроевский"],
    "Белгород": ["Западный", "Восточный"],
    "Орёл": ["Железнодорожный", "Заводской", "Северный", "Советский"],
    "Владикавказ": ["Промышленный", "Северо-Западный", "Иристонский", "Затеречный"],
    "Смоленск": ["Заднепровский", "Ленинский", "Промышленный"],
}

# ====================== ЛОГИРОВАНИЕ ======================
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
log = logging.getLogger("shop-bot")

# ====================== БОТ / ДИСПЕТЧЕР ======================
bot = Bot(
    token=BOT_TOKEN,
    default=DefaultBotProperties(parse_mode=ParseMode.HTML),
)
dp = Dispatcher(storage=MemoryStorage())
router = Router()
dp.include_router(router)


# ====================== FSM ======================
class CatalogFSM(StatesGroup):
    choosing_city = State()
    choosing_district = State()
    choosing_product = State()
    confirming = State()


# ====================== КЛАВИАТУРЫ ======================
def kb_main_menu():
    b = InlineKeyboardBuilder()
    if SHOW_CATALOG:
        b.button(text="🛍 Каталог", callback_data="menu:catalog")
    if SHOW_REVIEWS:
        b.button(text="⭐ Отзывы", url=REVIEWS_URL)
    if SHOW_MANAGER:
        b.button(text="👤 Менеджер", url=f"https://t.me/{MANAGER_USERNAME}")
    b.adjust(1)
    return b.as_markup()


def kb_cities():
    b = InlineKeyboardBuilder()
    for idx, city in enumerate(CITIES.keys()):
        b.button(text=city, callback_data=f"city:{idx}")
    b.button(text="⬅️ Назад", callback_data="menu:back")
    b.adjust(2)
    return b.as_markup()


def kb_districts(city: str):
    b = InlineKeyboardBuilder()
    city_idx = list(CITIES.keys()).index(city)
    for d_idx, d in enumerate(CITIES.get(city, [])):
        b.button(text=d, callback_data=f"district:{city_idx}:{d_idx}")
    b.button(text="⬅️ Назад", callback_data="menu:catalog")
    b.adjust(2)
    return b.as_markup()

def kb_products(city: str):
    b = InlineKeyboardBuilder()
    for pid, p in PRODUCTS.items():
        b.button(text=f"{p['name']} — {p['price']} ₽", callback_data=f"product:{pid}")
    b.button(text="⬅️ Назад", callback_data=f"city:{list(CITIES.keys()).index(city)}")
    b.adjust(1)
    return b.as_markup()


def kb_confirm(product_id: str):
    b = InlineKeyboardBuilder()
    b.button(text="✅ Оформить заказ", callback_data=f"confirm:{product_id}")
    b.button(text="❌ Отмена", callback_data="menu:back")
    b.adjust(1)
    return b.as_markup()


# ====================== ХЕНДЛЕРЫ ======================
@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer(
        "👋 <b>Добро пожаловать в магазин!</b>\n\nВыберите действие:",
        reply_markup=kb_main_menu(),
    )


@router.message(Command("cancel"))
async def cmd_cancel(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer("Сценарий отменён.", reply_markup=kb_main_menu())


@router.callback_query(F.data == "menu:back")
async def cb_back(cq: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await cq.message.edit_text(
        "🏠 <b>Главное меню</b>\n\nВыберите действие:",
        reply_markup=kb_main_menu(),
    )
    await cq.answer()


@router.callback_query(F.data == "menu:catalog")
async def cb_catalog(cq: CallbackQuery, state: FSMContext) -> None:
    if not SHOW_CATALOG:
        await cq.answer("Каталог отключён.", show_alert=True)
        return
    await state.set_state(CatalogFSM.choosing_city)
    await cq.message.edit_text(
        "🏙 <b>Выберите город:</b>",
        reply_markup=kb_cities(),
    )
    await cq.answer()


@router.callback_query(F.data.startswith("city:"), CatalogFSM.choosing_city)
async def cb_city(cq: CallbackQuery, state: FSMContext) -> None:
    idx = int(cq.data.split(":")[1])
    city = list(CITIES.keys())[idx]
    await state.update_data(city=city)
    await state.set_state(CatalogFSM.choosing_district)
    await cq.message.edit_text(
        f"🏙 Город: <b>{city}</b>\n\n📍 Выберите район:",
        reply_markup=kb_districts(city),
    )
    await cq.answer()


@router.callback_query(F.data.startswith("district:"), CatalogFSM.choosing_district)
async def cb_district(cq: CallbackQuery, state: FSMContext) -> None:
    _, city_idx, d_idx = cq.data.split(":")
    city = list(CITIES.keys())[int(city_idx)]
    district = CITIES[city][int(d_idx)]
    await state.update_data(city=city, district=district)
    await state.set_state(CatalogFSM.choosing_product)
    await cq.message.edit_text(
        f"🏙 {city}\n📍 {district}\n\n🛍 Выберите товар:",
        reply_markup=kb_products(city),
    )
    await cq.answer()


@router.callback_query(F.data.startswith("product:"), CatalogFSM.choosing_product)
async def cb_product(cq: CallbackQuery, state: FSMContext) -> None:
    pid = cq.data.split(":", 1)[1]
    product = PRODUCTS.get(pid)
    if not product:
        await cq.answer("Товар не найден.", show_alert=True)
        return
    await state.update_data(product_id=pid)
    await state.set_state(CatalogFSM.confirming)

    data = await state.get_data()
    text = (
        "📋 <b>Ваш заказ:</b>\n\n"
        f"🏙 Город: {data.get('city', '—')}\n"
        f"📍 Район: {data.get('district', '—')}\n"
        f"🛍 Товар: <b>{product['name']}</b>\n"
        f"💰 Цена: <b>{product['price']} ₽</b>\n\n"
        "Нажмите «Оформить заказ» для получения реквизитов."
    )
    await cq.message.edit_text(text, reply_markup=kb_confirm(pid))
    await cq.answer()


@router.callback_query(F.data.startswith("confirm:"), CatalogFSM.confirming)
async def cb_confirm(cq: CallbackQuery, state: FSMContext) -> None:
    pid = cq.data.split(":", 1)[1]
    product = PRODUCTS.get(pid)
    if not product:
        await cq.answer("Товар не найден.", show_alert=True)
        return

    data = await state.get_data()
    city = data.get("city", "—")
    district = data.get("district", "—")
    user = cq.from_user

    admin_text = (
        "🆕 <b>Новый заказ</b>\n\n"
        f"👤 {user.full_name} (@{user.username or 'нет'})\n"
        f"🆔 <code>{user.id}</code>\n"
        f"🏙 {city}\n"
        f"📍 {district}\n"
        f"🛍 {product['name']} — {product['price']} ₽"
    )
    try:
        await bot.send_message(ADMIN_ID, admin_text)
    except Exception as e:
        log.error("Не удалось уведомить админа: %s", e)

    text = (
        "✅ <b>Заказ оформлен!</b>\n\n"
        f"🛍 {product['name']} — <b>{product['price']} ₽</b>\n\n"
    )
    if SHOW_CARD:
        text += f"💳 Переведите сумму на карту:\n<code>{CARD_NUMBER}</code>\n\n"
    text += (
        f"👤 Менеджер: @{MANAGER_USERNAME}\n"
        f"🆘 Поддержка: {SUPPORT_USERNAME}\n\n"
        "После оплаты напишите менеджеру и отправьте чек."
    )
    await cq.message.edit_text(text)
    await state.clear()
    await cq.answer("Заказ оформлен.")


@router.callback_query()
async def cb_unknown(cq: CallbackQuery, state: FSMContext) -> None:
    log.warning("Неизвестный callback: %s", cq.data)
    await cq.answer("Кнопка устарела или недоступна.", show_alert=True)
    await state.clear()
    try:
        await cq.message.edit_text(
            "🏠 <b>Главное меню</b>\n\nВыберите действие:",
            reply_markup=kb_main_menu(),
        )
    except Exception:
        pass


@router.message()
async def msg_unknown(message: Message, state: FSMContext) -> None:
    await message.answer(
        "Я понимаю только кнопки меню. Используйте /start или /cancel.",
        reply_markup=kb_main_menu(),
    )


async def main() -> None:
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN не задан в .env")
    log.info("Бот запущен")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())