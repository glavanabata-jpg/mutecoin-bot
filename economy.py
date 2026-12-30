from datetime import datetime, timezone
import discord
from discord import app_commands
from db import get_balance, add_balance, get_last_daily, set_last_daily, get_inventory
from shop import SHOP_ITEMS, CURRENCY, CURRENCY_ICON
from channel_guard import is_commands_channel

DAILY_REWARD = 100

def register_economy(tree: app_commands.CommandTree):
    @tree.command(name="balance", description="Показать свой баланс Mutecoin")
    async def balance(interaction: discord.Interaction):
        if not is_commands_channel(interaction):
            await interaction.response.send_message(
                "❌ Команда доступна только в специальном канале для команд.", ephemeral=True
            )
            return
        bal = await get_balance(interaction.user.id)
        await interaction.response.send_message(
            f"💰 Твой баланс: **{bal} {CURRENCY_ICON} {CURRENCY}**", ephemeral=True
        )

    @tree.command(name="daily", description="Получить ежедневную награду Mutecoin")
    async def daily(interaction: discord.Interaction):
        if not is_commands_channel(interaction):
            await interaction.response.send_message(
                "❌ Команда доступна только в специальном канале для команд.", ephemeral=True
            )
            return
        today = datetime.now(timezone.utc).date().isoformat()
        last = await get_last_daily(interaction.user.id)
        if last == today:
            await interaction.response.send_message(
                "⏳ Ты уже получал награду сегодня. Возвращайся завтра!", ephemeral=True
            )
            return
        await add_balance(interaction.user.id, DAILY_REWARD)
        await set_last_daily(interaction.user.id, today)
        await interaction.response.send_message(
            f"🎉 Ты получил ежедневную награду: **+{DAILY_REWARD} {CURRENCY_ICON} {CURRENCY}**", ephemeral=True
        )

    @tree.command(name="inventory", description="Показать инвентарь")
    async def inventory(interaction: discord.Interaction):
        if not is_commands_channel(interaction):
            await interaction.response.send_message(
                "❌ Команда доступна только в специальном канале для команд.", ephemeral=True
            )
            return
        items = await get_inventory(interaction.user.id)
        if not items:
            await interaction.response.send_message("🎒 Инвентарь пуст.", ephemeral=True)
            return
        lines = []
        for item_id, qty in items:
            name = SHOP_ITEMS.get(item_id, {}).get("name", item_id)
            lines.append(f"• {name} × {qty}")
        await interaction.response.send_message("🎒 Инвентарь:\n" + "\n".join(lines), ephemeral=True)