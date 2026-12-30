# ID канала, где разрешены команды бота (сейчас «тест»)
COMMANDS_CHANNEL_ID = 1587689579865964595


def is_commands_channel(interaction) -> bool:
    return interaction.channel_id == COMMANDS_CHANNEL_ID