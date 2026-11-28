# Rain Alert Telegram Bot

A small Python bot that checks the weather forecast for one fixed location and sends rain alerts to one Telegram chat through GitHub Actions.

## Location

- Place: Lassi Hut, Electronic City Phase 1, Bengaluru
- Latitude: `12.8535452`
- Longitude: `77.6641856`
- Time zone: `Asia/Kolkata`

> These coordinates are based on the map pin supplied for Lassi Hut.

## Features

- Forecast rain-start alert when rain is expected within approximately 45 minutes.
- Heavy-rain warning when the forecast indicates at least 2.5 mm in a 15-minute interval.
- Rain-stopped message after rain was detected and two consecutive checks indicate dry conditions.
- Duplicate alert prevention using `state.json`.
- Weather data from the free Open-Meteo forecast API.
- Scheduled execution using GitHub Actions.

## Project structure

```text
rain-alert-bot/
├── main.py
├── rain_detector.py
├── telegram_bot.py
├── requirements.txt
├── state.json                 # Created automatically and committed by Actions
└── .github/
    └── workflows/
        └── rain-alert.yml
```

## 1. Create a Telegram bot

1. Open Telegram and search for **@BotFather**.
2. Send `/newbot`.
3. Follow the prompts and copy the bot token.
4. Open your new bot and press **Start** or send `/start`.

## 2. Find your Telegram chat ID

1. Send a message to your new bot.
2. In a browser, open the following address, replacing `YOUR_TOKEN` with your bot token:

   `https://api.telegram.org/botYOUR_TOKEN/getUpdates`

3. Find the value of `message.chat.id` in the response. That is your chat ID.

Keep your bot token private. Do not paste it into source code, README files, or public issues.

## 3. Upload the project to GitHub

1. Create a GitHub repository, for example `rain-alert-bot`.
2. Upload the project files and folders, including `.github/workflows/rain-alert.yml`.
3. Make sure the workflow file is in exactly that `.github/workflows/` path.

## 4. Add GitHub Secrets

In your repository, open:

**Settings → Secrets and variables → Actions → New repository secret**

Create these two repository secrets:

| Name | Value |
|---|---|
| `TELEGRAM_BOT_TOKEN` | Token received from @BotFather |
| `TELEGRAM_CHAT_ID` | Your Telegram chat ID |

Never commit the token or chat ID to the repository.

## 5. Allow Actions to save state

The workflow needs permission to commit `state.json` so that it can remember which alerts it has already sent.

1. Open **Settings → Actions → General**.
2. Find **Workflow permissions**.
3. Select **Read and write permissions**.
4. Save the setting.

The workflow also declares `contents: write` permission. Repository-level settings must allow it.

## 6. Run it

1. Open the repository's **Actions** tab.
2. Select **Rain Alert Bot**.
3. Click **Run workflow** to test it immediately.
4. Check the workflow log and your Telegram chat.

After that, GitHub Actions attempts to run the check on the five-minute cron schedule.

## Important GitHub Actions scheduling limitation

The workflow uses `*/5 * * * *`, but GitHub scheduled workflows are best-effort. They can be delayed, and GitHub does not guarantee execution at exact five-minute intervals. Scheduled workflows may also be disabled in an inactive public repository. This is not a real-time monitoring service.

If reliable, near-exact five-minute checks are essential, use an always-on VM or another continuously running host instead.

## How alerts work

- **Upcoming rain:** the first forecast wet interval within the next 45 minutes triggers an alert.
- **Heavy rain:** 2.5 mm or more in a 15-minute forecast interval triggers a warning, if that interval is within the next two hours.
- **Rain stopped:** the bot first needs to observe rain, then see two consecutive dry checks before sending the stopped message.

Forecasts are estimates, not guarantees. Open-Meteo forecast updates and local weather conditions may differ from what happens at the exact map pin.

## Change the location

Edit `LATITUDE`, `LONGITUDE`, and `TIMEZONE` near the top of `main.py`. Update the place name in `rain_detector.py` and this README if you change the location.

## Dependencies

Only one third-party Python package is needed:

```bash
pip install -r requirements.txt
```

## Run locally

1. Install dependencies:

```bash
pip install -r requirements.txt
```

2. Replace the temporary values in `.env` with your actual Telegram credentials:

```text
TELEGRAM_BOT_TOKEN=your_real_bot_token
TELEGRAM_CHAT_ID=your_real_chat_id
```

3. Run the application:

```bash
python main.py
```

The `.env` file is ignored by Git and should never be committed.
