import os
import logging
from collections import deque

import discord
from discord import app_commands
from discord.ext import commands

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
log = logging.getLogger("roai")

TOKEN = os.getenv("DISCORD_TOKEN")
MAX_QUEUE = 5
MAX_VIDEO_BYTES = 20 * 1024 * 1024

intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)

# Temporary in-memory queue. It resets when the worker restarts.
requests_queue = deque()
request_counter = 0


@bot.event
async def on_ready():
    try:
        synced = await bot.tree.sync()
        log.info("Synced %s slash commands", len(synced))
    except Exception:
        log.exception("Could not sync slash commands")
    log.info("Logged in as %s", bot.user)


@bot.tree.command(name="sd2", description="Add a Seedance video prompt to the RoAI queue")
@app_commands.describe(prompt="Describe the video you want to generate")
async def sd2(interaction: discord.Interaction, prompt: str):
    global request_counter

    if len(requests_queue) >= MAX_QUEUE:
        await interaction.response.send_message(
            f"Очередь RoAI заполнена: максимум {MAX_QUEUE} запросов. Попробуй позже.",
            ephemeral=True,
        )
        return

    request_counter += 1
    item = {
        "id": request_counter,
        "user_id": interaction.user.id,
        "user_name": str(interaction.user),
        "prompt": prompt[:1800],
    }
    requests_queue.append(item)

    await interaction.response.send_message(
        f"**Запрос #{item['id']} добавлен в очередь RoAI.**\n"
        "Генерация пока не подключена: скопируй промпт и создай видео в Seedance вручную.\n\n"
        f"> {item['prompt']}",
        ephemeral=True,
    )


@bot.tree.command(name="cancel", description="Cancel your latest RoAI request")
async def cancel(interaction: discord.Interaction):
    for item in reversed(requests_queue):
        if item["user_id"] == interaction.user.id:
            requests_queue.remove(item)
            await interaction.response.send_message(
                f"Запрос #{item['id']} отменён.", ephemeral=True
            )
            return

    await interaction.response.send_message(
        "У тебя нет активных запросов в очереди.", ephemeral=True
    )


@bot.tree.command(name="status", description="Show the RoAI queue status")
async def status(interaction: discord.Interaction):
    await interaction.response.send_message(
        f"**RoAI VideoBot**\nВ очереди: {len(requests_queue)}/{MAX_QUEUE}\n"
        "Генерация через API: пока не подключена.",
        ephemeral=True,
    )


@bot.tree.command(name="publish", description="Publish a generated video to this channel")
@app_commands.describe(video="MP4 video file (maximum 20 MB)", caption="Optional message")
async def publish(
    interaction: discord.Interaction,
    video: discord.Attachment,
    caption: str = "Новое видео от RoAI",
):
    filename = video.filename.lower()
    if not filename.endswith((".mp4", ".mov", ".webm")):
        await interaction.response.send_message(
            "Поддерживаются видео MP4, MOV и WEBM.", ephemeral=True
        )
        return

    if video.size > MAX_VIDEO_BYTES:
        await interaction.response.send_message(
            "Файл больше 20 МБ. Уменьши его размер и попробуй снова.",
            ephemeral=True,
        )
        return

    await interaction.response.defer(ephemeral=True, thinking=True)
    try:
        file = await video.to_file()
        await interaction.channel.send(content=caption[:1800], file=file)
        await interaction.followup.send("Видео опубликовано!", ephemeral=True)
    except discord.Forbidden:
        await interaction.followup.send(
            "У бота нет прав отправлять сообщения или файлы в этом канале.",
            ephemeral=True,
        )
    except Exception:
        log.exception("Video publish failed")
        await interaction.followup.send(
            "Не удалось опубликовать видео. Проверь права бота и повтори попытку.",
            ephemeral=True,
        )


if __name__ == "__main__":
    if not TOKEN:
        raise RuntimeError("Set DISCORD_TOKEN in the Render environment variables.")
    bot.run(TOKEN)
