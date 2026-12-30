import random
import discord
from db import add_item, remove_balance, get_balance, has_item, add_balance

CURRENCY = "Mutecoin"
CURRENCY_ICON = "🪙"

SHOP_ITEMS = {
    "vip":       {"name": "VIP-статус",             "price": 1000, "desc": "Особый цвет ника и роль (выдаётся вручную/по логике).", "one_time": True},
    "badge":     {"name": "Значок \"Богач\"",        "price": 250,  "desc": "Косметический значок в профиле.",                        "one_time": True},
    "lucky_box": {"name": "Счастливая коробка",     "price": 500,  "desc": "Случайный приз: 0–1500 Mutecoin.",                       "one_time": False},
    "ticket":    {"name": "Билет на розыгрыш",      "price": 300,  "desc": "Участие в серверном розыгрыше.",                          "one_time": False},
}

class ShopView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.select(
        placeholder="Выбери товар для покупки…",
        options=[
            discord.SelectOption(
                label=f"{v['name']} — {v['price']} {CURRENCY_ICON}",
                value=k,
                description=v["desc"][:100],
            )
            for k, v in SHOP_ITEMS.items()
        ],
    )
    async def buy_select(self, interaction: discord.Interaction, select: discord.ui.Select):
        item_id = select.values[0]
        item = SHOP_ITEMS[item_id]
        user_id = interaction.user.id

        if item["one_time"] and await has_item(user_id, item_id):
            await interaction.response.send_message(
                f"⚠️ Ты уже владеешь товаром **{item['name']}**.", ephemeral=True
            )
            return

        ok = await remove_balance(user_id, item["price"])
        if not ok:
            bal = await get_balance(user_id)
            await interaction.response.send_message(
                f"❌ Недостаточно средств. У тебя **{bal} {CURRENCY_ICON} {CURRENCY}**, нужно **{item['price']} {CURRENCY_ICON}**.",
                ephemeral=True,
            )
            return

        if item_id == "lucky_box":
            prize = random.randint(0, 1500)
            await add_item(user_id, "lucky_box")
            await add_balance(user_id, prize)
            msg = f"🎁 Ты купил «Счастливую коробку» и получил **{prize} {CURRENCY_ICON} {CURRENCY}**!"
        else:
            await add_item(user_id, item_id)
            msg = f"✅ Куплено: **{item['name']}** за **{item['price']} {CURRENCY_ICON}**."

        new_balance = await get_balance(user_id)
        await interaction.response.send_message(msg, ephemeral=True)
        try:
            await interaction.message.edit(embed=build_shop_embed(new_balance))
        except Exception:
            pass

def build_shop_embed(balance: int, is_new: bool = False) -> discord.Embed:
    embed = discord.Embed(title="🛒 Магазин Mutecoin", color=discord.Color.gold())
    desc = f"Твой баланс: **{balance} {CURRENCY_ICON} {CURRENCY}**\nВыбери товар в меню ниже."
    if is_new:
        desc += f"\n\n👋 Добро пожаловать! Начислен стартовый бонус. Забери `/daily` → **+100 {CURRENCY_ICON}**."
    embed.description = desc
    for item in SHOP_ITEMS.values():
        embed.add_field(
            name=f"{item['name']} — {item['price']} {CURRENCY_ICON}",
            value=item["desc"],
            inline=False,
        )
    return embed