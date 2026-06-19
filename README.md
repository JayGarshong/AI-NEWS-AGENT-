# AI News Agent

A Python-based AI news agent that fetches daily tech headlines from multiple RSS feeds, synthesizes them using Google Gemini, and delivers a dark-mode HTML briefing to your inbox every morning.

---

## How It Works

1. Fetches articles from 7 technology RSS feeds and Hacker News
2. Filters articles by a configurable list of topic keywords
3. Passes the raw content to Google Gemini for AI synthesis
4. Delivers a structured, dark-mode HTML email digest to your inbox

---

## Sources Monitored

- TechCrunch
- The Verge
- WIRED
- Ars Technica
- MIT Technology Review
- IEEE Spectrum
- VentureBeat (AI section)
- Hacker News (top stories, filtered by keyword)

---

## Technologies Used

- Python 3
- Google Gemini API (`gemini-2.5-flash`)
- Gmail SMTP
- Hacker News Firebase API
- `python-dotenv` for environment variable management
- Standard library: `urllib`, `xml.etree.ElementTree`, `smtplib`, `email.mime`

---

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/your-username/AI-News-Agent.git
cd AI-News-Agent
```

### 2. Install dependencies

```bash
pip install google-genai python-dotenv
```

### 3. Configure your environment variables

Copy the example file and fill in your real credentials:

```bash
cp .env.example .env
```

Open `.env` and add your values:

```
SENDER_EMAIL=your_email@gmail.com
RECEIVER_EMAIL=your_email@gmail.com
GMAIL_APP_PASSWORD=your_16_character_app_password
```

> **Gmail App Password:** Go to myaccount.google.com → Security → 2-Step Verification → App Passwords to generate one.

### 4. Configure your Gemini API key

The `google-genai` client reads your API key from the environment. Add it to your `.env` file:

```
GEMINI_API_KEY=your_gemini_api_key_here
```

### 5. Schedule the agent to run automatically

The agent is designed to run automatically every morning using Windows Task Scheduler.

1. Open **Task Scheduler** from the Start menu
2. Click **Create Basic Task**
3. Give it a name like `AI News Agent`
4. Set the trigger to **Daily** at your preferred time
5. Set the action to **Start a Program**
6. In the Program field, enter the full path to your Python executable (e.g. `C:\Users\PC\AppData\Local\Programs\Python\Python311\python.exe`)
7. In the **Add arguments** field, enter: `main.py`
8. In the **Start in** field, enter the full path to your project folder (e.g. `C:\Users\PC\Desktop\My_Coding\AI_News_Agent`)
9. Click **Finish**

The agent will now run automatically every morning and deliver your briefing without any manual intervention.

---

## Configuration

At the top of `main.py` you can customize:

| Setting | Description |
|---|---|
| `SOURCES_CONFIG` | Toggle individual news sources on or off |
| `TOPIC_KEYWORDS` | Keywords used to filter relevant articles |
| `MAX_ARTICLES_PER_SOURCE` | Maximum articles fetched per source |

---

## Project Structure

```
AI-News-Agent/
├── main.py           # Main agent script
├── .env              # Your credentials (never committed)
├── .env.example      # Credentials template for other users
├── .gitignore        # Excludes .env from version control
└── README.md         # This file
```

---

## License

MIT License — see [LICENSE](LICENSE) for details.
