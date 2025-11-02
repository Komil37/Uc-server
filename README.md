US_SERVESBOT - Deployment package
--------------------------------

IMPORTANT SECURITY NOTE:
- This package does NOT include any bot token.
- NEVER hard-code your BOT_TOKEN into files that others can access.
- If your token was exposed, revoke it via @BotFather -> /revoke and use a new token.

Files included:
- pubg_donat_bot.py       -- main bot script (reads BOT_TOKEN & ADMIN_IDS from environment)
- requirements.txt        -- Python dependencies
- Dockerfile              -- for containerized deployment
- us_servesbot.service    -- example systemd unit for VPS
- README.md               -- this file

Quick start (VPS - Ubuntu):
1) Upload the package to your VPS and extract to /opt/us_servesbot
2) Install Python 3.10+ and pip
   sudo apt update
   sudo apt install -y python3 python3-venv python3-pip
3) Create virtualenv and install deps
   cd /opt/us_servesbot
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
4) Export environment variables (use your real token; do NOT paste token publicly)
   export BOT_TOKEN="YOUR_TELEGRAM_BOT_TOKEN"
   export ADMIN_IDS="123456789"
5) Run bot
   python pubg_donat_bot.py
6) To run as a service:
   - copy the provided us_servesbot.service to /etc/systemd/system/us_servesbot.service
   - edit Environment lines to include your BOT_TOKEN and ADMIN_IDS (or use a .env loader)
   - sudo systemctl daemon-reload
   - sudo systemctl enable --now us_servesbot

Quick start (Render.com - Background Worker using Docker):
1) Create a new "Worker" service on Render (not a Web Service). Choose Docker as the environment.
2) Push this repo to a GitHub repo and connect it to Render.
3) In Render dashboard, set the environment variables:
   BOT_TOKEN -> your token
   ADMIN_IDS -> comma-separated admin ids
4) Deploy. Render will build the Dockerfile and run the bot.

How to set ADMIN_IDS:
- ADMIN_IDS should be a comma-separated list, e.g. "123456789,987654321"
- If you are the only admin, put your Telegram numeric id only.

Adding a provider token (Telegram Payments):
- If you plan to use Telegram Payments, set PROVIDER_TOKEN in environment variables.
- Make sure the provider token matches the currency and requirements for your region.

If you want, I can:
- Generate a ready-to-download zip with these files.
- Provide a step-by-step Render UI walkthrough (screenshots & exact options).
- Provide a systemd + nginx reverse-proxy example if you want a webhook (not needed for long-polling).

