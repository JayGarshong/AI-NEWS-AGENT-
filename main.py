import sys
sys.stdout.reconfigure(encoding='utf-8')

from dotenv import load_dotenv
load_dotenv()

import os
import json
import time
import smtplib
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from google import genai

# =====================================================================
# USER CONFIGURATION PANEL
# =====================================================================

SENDER_EMAIL = os.getenv("SENDER_EMAIL")
RECEIVER_EMAIL = os.getenv("RECEIVER_EMAIL")
GMAIL_APP_PASSWORD = os.getenv("GMAIL_APP_PASSWORD")

SOURCES_CONFIG = {
    "TechCrunch": True,
    "The_Verge": True,
    "WIRED": True,
    "Ars_Technica": True,
    "Engadget": False,
    "MIT_Tech_Review": True,
    "IEEE_Spectrum": True,
    "VentureBeat_AI": True,
    "Hacker_News_Trends": True
}

TOPIC_KEYWORDS = [
    'ai', 'llm', 'gpt', 'model', 'openai', 'anthropic', 'gemini', 'llama',
    'gpu', 'nvidia', 'robotics', 'cybersecurity', 'open-source', 'quantum',
    'startup', 'venture capital', 'funding', 'semiconductor', 'infrastructure'
]

MAX_ARTICLES_PER_SOURCE = 5

# =====================================================================
# SYSTEM ENGINE BACKEND
# =====================================================================

def passes_topic_filter(text):
    if not TOPIC_KEYWORDS:
        return True
    return any(keyword.lower() in text.lower() for keyword in TOPIC_KEYWORDS)

def fetch_rss_headlines(feed_url, source_name):
    if not SOURCES_CONFIG.get(source_name, False):
        print(f"Skipping source: {source_name} (Disabled)")
        return ""

    print(f"Reading {source_name} feed...")
    try:
        clean_url = feed_url.replace("[", "").replace("]", "").strip("'\" ")
        req = urllib.request.Request(clean_url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=15) as response:
            root = ET.fromstring(response.read())

        articles = []
        count = 0
        for item in root.findall('.//item'):
            if count >= MAX_ARTICLES_PER_SOURCE:
                break
            title = item.find('title').text if item.find('title') is not None else 'No Title'
            desc = item.find('description').text if item.find('description') is not None else ''
            link = item.find('link').text if item.find('link') is not None else '#'

            if passes_topic_filter(f"{title} {desc}"):
                articles.append(f"Title: {title}\nURL: {link}\nSummary snippet: {desc}\n")
                count += 1

        return f"\n--- {source_name} READINGS ---\n" + "\n".join(articles) if articles else ""
    except Exception as e:
        print(f"Error accessing {source_name}: {e}")
        return ""

def fetch_hacker_news_trends():
    if not SOURCES_CONFIG.get("Hacker_News_Trends", False):
        print("Skipping source: Hacker News")
        return ""

    print("Scanning Hacker News for configured trends...")
    try:
        with urllib.request.urlopen("https://hacker-news.firebaseio.com/v0/topstories.json", timeout=12) as resp:
            story_ids = json.loads(resp.read().decode())

        hn_stories = []
        for story_id in story_ids[:40]:
            if len(hn_stories) >= MAX_ARTICLES_PER_SOURCE:
                break
            try:
                with urllib.request.urlopen(f"https://hacker-news.firebaseio.com/v0/item/{story_id}.json", timeout=4) as s_resp:
                    story = json.loads(s_resp.read().decode())
                    if story and 'title' in story:
                        title = story['title']
                        link = story.get('url', f"https://news.ycombinator.com/item?id={story_id}")
                        if passes_topic_filter(title):
                            hn_stories.append(f"Headline: {title}\nURL: {link}\n")
            except:
                continue
        return "\n--- HACKER NEWS ---\n" + "\n".join(hn_stories) if hn_stories else ""
    except Exception as e:
        print(f"Error reading Hacker News: {e}")
        return ""

def summarize_with_gemini(raw_data):
    print("Connecting to Gemini API to synthesize premium intelligence pipeline...")
    client = genai.Client()

    topics_string = ", ".join(TOPIC_KEYWORDS)
    system_prompt = (
        f"You are an expert technology research lead. Your client is an engineer interested in: {topics_string}.\n\n"
        "Transform the provided raw tech inputs into a premium, ultra-modern executive morning digest formatted in clean, inline-styled HTML.\n\n"
        "DESIGN SYSTEM SPECIFICATIONS:\n"
        "- Background: Dark-mode canvas. Deep slate/navy (#0d1117) wrapper table with an interior card container (#161b22) centered at 600px max-width.\n"
        "- Typography: Sans-serif: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif.\n"
        "- Headers: Sleek title bar with deep orange-red left border accent (#ff4500). Main header text (#f0f6fc), subtext (#8b949e).\n"
        "- Sections: Organize using distinct styled padding blocks with horizontal divider rules (#30363d).\n"
        "- Cards & Spacing: Individual stories should be clean blocks with generous margins.\n"
        "- Hyperlinks: Wrap the article titles cleanly in HTML anchor links (<a href='URL' style='color: #58a6ff; text-decoration: none; font-weight: 600;'>Title Text</a>).\n\n"
        "STRUCTURAL SECTIONS:\n"
        "1. STRATEGIC SHIFTS (Enterprise infrastructure, major corporate shifts, large venture rounds)\n"
        "2. ENGINEERING & DEEP TECH (AI architectures, hard-engineering milestones, software core updates)\n"
        "3. CONTEXT & MARKET ECOSYSTEM (General technology reports, startup ecosystem trends)\n\n"
        "Do not wrap output in ```html code blocks. Return pure HTML text."
    )

    max_retries = 4
    delay = 5

    for attempt in range(1, max_retries + 1):
        try:
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=f"Raw Compiled Content Stream with URLs:\n\n{raw_data}",
                config={"system_instruction": system_prompt}
            )
            return response.text
        except Exception as e:
            if "503" in str(e) or "UNAVAILABLE" in str(e).upper():
                print(f"Gemini API is busy (Attempt {attempt}/{max_retries}). Retrying in {delay} seconds...")
                if attempt < max_retries:
                    time.sleep(delay)
                    delay *= 2
                    continue
            print(f"Gemini processing failure: {e}")
            raise e

    raise Exception("Gemini API failed after all retries.")

def send_email_digest(html_content):
    print("Preparing to transmit intelligence report...")
    today_str = datetime.now().strftime("%B %d, %Y")
    msg = MIMEMultipart('alternative')
    msg['Subject'] = f"Enterprise Tech Intel Briefing - {today_str}"
    msg['From'] = SENDER_EMAIL
    msg['To'] = RECEIVER_EMAIL

    msg.attach(MIMEText(html_content, 'html'))
    try:
        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.starttls()
            server.login(SENDER_EMAIL, GMAIL_APP_PASSWORD)
            server.sendmail(SENDER_EMAIL, RECEIVER_EMAIL, msg.as_string())
        print("Success! Your briefing has been successfully transmitted.")
    except Exception as e:
        print(f"Transmission failure: {e}")

if __name__ == "__main__":
    print("--- LAUNCHING EXPANDED TECHNOLOGY INTELLIGENCE AGENT ---")

    payload = ""
    payload += fetch_rss_headlines("https://techcrunch.com/feed/", "TechCrunch")
    payload += fetch_rss_headlines("https://www.theverge.com/rss/index.xml", "The_Verge")
    payload += fetch_rss_headlines("https://www.wired.com/feed/rss", "WIRED")
    payload += fetch_rss_headlines("https://feeds.arstechnica.com/arstechnica/index", "Ars_Technica")
    payload += fetch_rss_headlines("https://www.technologyreview.com/feed/", "MIT_Tech_Review")
    payload += fetch_rss_headlines("https://spectrum.ieee.org/feeds/feed.rss", "IEEE_Spectrum")
    payload += fetch_rss_headlines("https://venturebeat.com/category/ai/feed/", "VentureBeat_AI")
    payload += fetch_hacker_news_trends()

    check_string = payload.replace("=", "").replace("-", "").replace("\n", "").strip()

    if not check_string:
        print("Notice: No articles matched your filtering parameters during this cycle.")
    else:
        try:
            compiled_briefing = summarize_with_gemini(payload)
            send_email_digest(compiled_briefing)
        except Exception as e:
            print(f"Pipeline halted: {e}")

    print("--- INTELLIGENCE AGENT OPERATION TERMINATED ---")
