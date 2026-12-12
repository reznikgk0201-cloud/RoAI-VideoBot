# RoAI VideoBot

Discord bot for the RoAI video workflow.

## Slash commands

- `/sd2 prompt` — adds a prompt to the queue and privately returns it for manual generation.
- `/cancel` — removes your latest queued request.
- `/status` — shows queue usage.
- `/publish video caption` — publishes an MP4, MOV, or WEBM attachment (maximum 20 MB) to the current channel.

## Important limitations

- Video generation is **not connected**. `/sd2` does not generate a video; it only queues and returns the prompt.
- The queue is stored in memory and resets when the worker restarts.
- The bot needs permission to send messages and attach files in the channel where `/publish` is used.

## Run locally

1. Install Python 3.11 or newer.
2. Install dependencies: `pip install -r requirements.txt`.
3. Set the `DISCORD_TOKEN` environment variable.
4. Start the bot: `python bot.py`.

## Deploy on Render

1. Create a **Background Worker** from this repository. Render can use the included `render.yaml`.
2. Add `DISCORD_TOKEN` as a secret environment variable in the Render dashboard.
3. Deploy the worker and check its logs.

A Background Worker runs continuously and may require a paid Render plan. Never commit your Discord bot token to GitHub.
