import asyncio
import random
from datetime import datetime, timezone

import discord

from db import add_balance

# ================== НАСТРОЙКИ ==================

# --- Голос ---
VOICE_TICK_SECONDS = 60
VOICE_REWARD_PER_TICK = 5
VOICE_BONUS_IF_GROUP = 2
VOICE_MIN_MEMBERS = 1

# ID голосовых каналов, где начисляется активность (три «Основной»)
VOICE_ALLOWED_CHANNEL_IDS = {
    1537848039471841400,
    1537848051975061594,
    1537848065090654339,
}

# --- Текст ---
TEXT_REWARD_MIN = 3
TEXT_REWARD_MAX = 8
TEXT_COOLDOWN_SECONDS = 60
TEXT_MIN_LENGTH = 5

# ID текстовых каналов, где засчитывается активность
TEXT_ALLOWED_CHANNEL_IDS = {
    1537847707975286898,  # Основной
    1579915642084266158,  # Мемы
    1537847350633046026,  # Творчества
    1537847309818142720,  # Селфи
    1576540397138739311,  # Zenitka
}

# ID категории «Жалобы и Тикеты» — всё внутри игнорируется
TEXT_DENY_CATEGORY_IDS = {
    1571959440289308742,
}

# Внутреннее состояние
_last_text_reward = {}
_voice_tick_running = False


def _now() -> datetime:
    return datetime.now(timezone.utc)


# ================== ГОЛОС ==================

async def voice_reward_loop(bot: discord.Client):
    await bot.wait_until_ready()
    global _voice_tick_running
    if _voice_tick_running:
        return
    _voice_tick_running = True

    while not bot.is_closed():
        try:
            for guild in bot.guilds:
                afk_id = guild.afk_channel.id if guild.afk_channel else None

                for vc in guild.voice_channels:
                    if afk_id and vc.id == afk_id:
                        continue
                    if vc.id not in VOICE_ALLOWED_CHANNEL_IDS:
                        continue

                    members = [m for m in vc.members if not m.bot]
                    if len(members) < VOICE_MIN_MEMBERS:
                        continue

                    reward = VOICE_REWARD_PER_TICK
                    if len(members) >= 2:
                        reward *= VOICE_BONUS_IF_GROUP

                    for member in members:
                        if member.voice and member.voice.self_deaf:
                            continue
                        await add_balance(member.id, reward)
        except Exception as e:
            print(f"[voice_reward_loop] Ошибка: {e}")

        await asyncio.sleep(VOICE_TICK_SECONDS)


# ================== ТЕКСТ ==================

async def handle_text_message(message: discord.Message):
    if message.author.bot:
        return
    if message.guild is None:
        return
    if message.is_system():
        return
    if len(message.content.strip()) < TEXT_MIN_LENGTH:
        return

    ch = message.channel

    # игнорируем категорию «Жалобы и Тикеты»
    cat = getattr(ch, "category", None)
    if cat and cat.id in TEXT_DENY_CATEGORY_IDS:
        return

    # платим только в разрешённых каналах
    if ch.id not in TEXT_ALLOWED_CHANNEL_IDS:
        return

    # кулдаун
    uid = message.author.id
    now = _now()
    last = _last_text_reward.get(uid)
    if last and (now - last).total_seconds() < TEXT_COOLDOWN_SECONDS:
        return
    _last_text_reward[uid] = now

    reward = random.randint(TEXT_REWARD_MIN, TEXT_REWARD_MAX)
    await add_balance(uid, reward)