# YouTube Channel Scraper

A Python script that searches YouTube for channels matching a given hashtag or keyword and exports results to a CSV file. Filters channels by subscriber count to focus on mid-sized creators (2k–50k subscribers by default).

## What it does

1. Prompts for a search query / hashtag
2. Queries the YouTube Data API v3 for matching videos
3. Deduplicates results by channel
4. Filters out channels with hidden subscriber counts or outside the configured subscriber range
5. Writes matching channels to `data.csv` with: **Title**, **URL**, **Total Views**, **Subscribers**

## Setup

### 1. Clone the repo

```bash
git clone https://github.com/your-username/yt-scraper.git
cd yt-scraper
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Get Google API credentials

1. Go to the [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project (or use an existing one)
3. Enable the **YouTube Data API v3**
4. Go to **APIs & Services > Credentials** and create an **OAuth 2.0 Client ID** (Desktop app)
5. Download the credentials JSON file and rename it to `client_secret.json` in the project root

> See `client_secret.example.json` for the expected file format.

### 4. Run

```bash
python yt_scraper.py
```

You'll be prompted to authenticate via Google and then enter a search term. Results are saved to `data.csv`.

## Configuration

The subscriber filter is set in `yt_scraper.py`:

```python
if int(channel_subscribers) < 2000 or int(channel_subscribers) > 50000:
    continue
```

Adjust these values to target a different audience size.

## Notes

- `client_secret.json` and `data.csv` are gitignored — never commit credentials
- The script uses OAuth 2.0 console flow, so you'll need to paste an authorization code on first run
- YouTube Data API v3 has a daily quota limit (10,000 units by default); each search page costs 100 units
