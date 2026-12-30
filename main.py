import os
import asyncio
import discord
from discord import app_commands

from db import init_db, get_balance, ensure_user, START_BALANCE
from economy import register_economy
from shop import build_shop_embed, ShopView

TOKEN = os.getenv("DISCORD_TOKEN")

class Bot(discord.Client):
    def __init__(self):
        intents = discord.Intents.default()
        intents.message_content = True
        super().__init__(intents=intents)
        self.tree = app_commands.CommandTree(self)

    async def setup_hook(self):
        await init_db()
        register_economy(self.tree)

        @self.tree.command(name="shop", description="Открыть магазин Mutecoin")
        async def shop(interaction: discord.Interaction):
            before = await get_balance(interaction.user.id)
            bal = await ensure_user(interaction.user.id)
            is_new = (bal == START_BALANCE and before == 0)
            await interaction.response.send_message(
                embed=build_shop_embed(bal, is_new=is_new),
                view=ShopView(),
                ephemeral=True,
            )

        await self.tree.sync()
        print("Slash-команды синхронизированы.")

    async def on_ready(self):
        print(f"Бот запущен как {self.user}")

async def main():
    bot = Bot()
    async with bot:
        await bot.start(TOKEN)

if __name__ == "__main__":
    asyncio.run(main())