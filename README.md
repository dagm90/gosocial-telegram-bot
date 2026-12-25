# GoSocial Telegram Client-Support Bot

A Telegram bot that answers your clients' common questions automatically —
services, pricing approach, track record, contact info, working hours — and
forwards anything it can't answer straight to you so no message gets missed.

## 1. Create your bot (2 minutes)

1. Open Telegram and message **@BotFather**.
2. Send `/newbot`, give it a name (e.g. "GoSocial Support") and a username
   ending in `bot` (e.g. `GoSocialSupportBot`).
3. BotFather replies with a token like `123456789:AAExampleToken...` — copy it.

## 2. Find your Admin Chat ID (so the bot can message you)

1. Message **@userinfobot** on Telegram (or just message your new bot once).
2. It/your bot will show your numeric chat ID (e.g. `987654321`).
3. You'll paste this into `.env` as `ADMIN_CHAT_ID`.

## 3. Configure

```bash
cp .env.example .env
```

Open `.env` and fill in:
```
TELEGRAM_BOT_TOKEN=123456789:AAExampleToken...
ADMIN_CHAT_ID=987654321
```

## 4. Install and run (only needed if testing on your own computer first)

```bash
pip install -r requirements.txt
python bot.py
```

Leave this running — the bot works while this process is alive. Message
your bot on Telegram and send `/start` to try it.

If you want 24/7 hosting without running anything on your own computer,
skip straight to Step 6 (Render) below.

## 5. Customize the answers

All the content clients see lives in **faq_data.py** — edit the `ANSWERS`,
`MENU` and `KEYWORD_MAP` dictionaries to:
- Add real prices once you decide what to show publicly
- Add more FAQ topics (just add a key to all three dictionaries)
- Add more keyword synonyms so free-typed questions match correctly

You don't need to touch `bot.py` for content changes.

## 6. Keep it running 24/7 (deployment options)

Running `python bot.py` on your laptop only works while your laptop is on.
For 24/7 uptime, pick one:

**Option A — Render.com (free tier, easiest, no computer needed afterward)**

This repo already includes `render.yaml`, which tells Render exactly how to
run the bot — you just need to get the code onto GitHub and click "Apply".

1. **Put the code on GitHub** (no command line needed):
   - Go to github.com, sign in or create a free account, click the **+** →
     **New repository**. Name it e.g. `gosocial-telegram-bot`, keep it
     **Private**, click **Create repository**.
   - On the new repo's page, click **"uploading an existing file"**, then
     drag in all the files from this folder (`bot.py`, `faq_data.py`,
     `requirements.txt`, `render.yaml`, `Procfile`, `.env.example`,
     `README.md`). Do **not** upload a `.env` file with your real token in
     it — only `.env.example`. Click **Commit changes**.

2. **Deploy on Render**:
   - Go to render.com, sign up free (you can use "Sign up with GitHub" to
     connect the two in one step).
   - Click **New +** → **Blueprint**, select the `gosocial-telegram-bot`
     repo you just created. Render reads `render.yaml` and sets everything
     up automatically as a free Background Worker.
   - When asked for environment variables, paste in:
     - `TELEGRAM_BOT_TOKEN` → the token from BotFather
     - `ADMIN_CHAT_ID` → your numeric chat ID
   - Click **Apply** / **Deploy**. Render installs the dependencies and
     starts `python bot.py` for you — it now runs 24/7, restarting itself
     automatically if it ever crashes, at no cost on the free tier.

3. Message your bot on Telegram and send `/start` to confirm it's live.

That's the only part that has to happen on your side — creating the GitHub
and Render accounts and clicking the buttons above — since account creation
and password entry aren't things I can do on your behalf. I'm happy to sit
with you step-by-step in a browser and point to exactly what to click if
that's easier.

**Option B — Railway.app** — same idea as Render, also has a free/low-cost tier.

**Option C — Your own VPS (e.g. DigitalOcean, a cheap Ethio-hosted VPS)**
```bash
# on the server, inside this folder
pip install -r requirements.txt
nohup python bot.py > bot.out 2>&1 &
```
Or better, run it as a systemd service so it restarts automatically:
```ini
# /etc/systemd/system/gosocial-bot.service
[Unit]
Description=GoSocial Telegram Bot
After=network.target

[Service]
WorkingDirectory=/path/to/gosocial-telegram-bot
ExecStart=/usr/bin/python3 bot.py
Restart=always
EnvironmentFile=/path/to/gosocial-telegram-bot/.env

[Install]
WantedBy=multi-user.target
```
Then: `sudo systemctl enable --now gosocial-bot`

## How it handles a question it doesn't know

1. It tries to match keywords from the client's message (services, prices,
   portfolio, contact, hours, or "talk to a human").
2. If it matches, it replies instantly.
3. If it doesn't match, it tells the client their message was passed to the
   team, AND sends you a Telegram message with the client's exact question
   and their chat ID, so you can reply to them personally.
4. Every question is also logged to `bot.log` in this folder, so you have a
   running record of what clients are asking — useful for spotting which
   FAQ answers to add next.

## Notes

- This bot does not place ads, send marketing blasts, or touch your Meta Ads
  account — it only answers inbound questions from clients who message it.
- No prices are hard-coded by default (I didn't have your confirmed price
  list), so the bot currently invites the client to request a quote. Add a
  real price list to `faq_data.py` any time you're ready to publish one.
