import os
import asyncio
import discord
from discord import app_commands

from db import init_db, get_balance, ensure_user, START_BALANCE
from economy import register_economy
from shop import build_shop_embed, ShopView
from rewards import voice_reward_loop, handle_text_message
from channel_guard import is_commands_channel

TOKEN = os.getenv("DISCORD_TOKEN")


class Bot(discord.Client):
    def __init__(self):
        intents = discord.Intents.default()
        intents.message_content = True
        intents.voice_states = True
        intents.guilds = True
        super().__init__(intents=intents)
        self.tree = app_commands.CommandTree(self)

    async def setup_hook(self):
        await init_db()
        register_economy(self.tree)

                @self.tree.command(name="shop", description="Открыть магазин Mutecoin")
        async def shop(interaction: discord.Interaction):
            if not is_commands_channel(interaction):
                await interaction.response.send_message(
                    "❌ Магазин доступен только в специальном канале для команд.", ephemeral=True
                )
                return
            bal = await ensure_user(interaction.user.id)
            await interaction.response.send_message(
                embed=build_shop_embed(bal, is_new=False),
                view=ShopView(),
                ephemeral=True,
            )

        await self.tree.sync()
        print("Slash-команды синхронизированы.")
        self.loop.create_task(voice_reward_loop(self))

    async def on_ready(self):
        print(f"Бот запущен как {self.user}")

    async def on_message(self, message: discord.Message):
        if message.content.startswith("/"):
            return
        await handle_text_message(message)


async def main():
    bot = Bot()
    async with bot:
        await bot.start(TOKEN)

if __name__ == "__main__":
    asyncio.run(main())