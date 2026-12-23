# YouTube Channel Finder

A Python script that searches YouTube for a keyword or hashtag and saves the matching channels to a CSV file. It keeps only channels in a set subscriber range (2,000 to 50,000 by default), which is useful for building a list of mid-sized creators without checking channels one by one.

![Terminal run and CSV output on sample data](docs/screenshot.png)

*Sample data: the real script run against fake API responses, not live YouTube results.*

## What it does

1. Signs you in to Google in your browser
2. Searches the YouTube Data API v3 and pages through the results
3. Looks up each channel once
4. Skips channels that hide their subscriber count or fall outside the range
5. Writes the rest to `data.csv` with the columns `Title`, `Url`, `Viewers` (total channel views) and `Subscribers`

## Setup

You need Python 3.10 or newer.

```bash
git clone https://github.com/miahela/youtube-channel-finder.git
cd youtube-channel-finder
pip install -r requirements.txt
```

### Google API credentials

1. Open the [Google Cloud Console](https://console.cloud.google.com/) and create or pick a project.
2. Enable **YouTube Data API v3**.
3. Under **APIs & Services > Credentials**, create an **OAuth client ID** of type **Desktop app**. If the app is in testing mode, add your Google account as a test user.
4. Download the JSON file and save it as `client_secret.json` in the project folder. `client_secret.example.json` shows the expected shape.

## Run

```bash
python youtube-channel-finder.py
```

Type a search term, then approve access in the browser window that opens. The script asks for read-only access (`youtube.readonly`). Sign-in is asked for on every run, since no token is saved.

## Configuration

All settings are optional. Copy `.env.example` to `.env` and edit, or set them as environment variables.

| Variable | Default |
| --- | --- |
| `YT_CLIENT_SECRET_FILE` | `client_secret.json` |
| `YT_OUTPUT_FILE` | `data.csv` |
| `YT_MIN_SUBSCRIBERS` | `2000` |
| `YT_MAX_SUBSCRIBERS` | `50000` |

Relative paths are resolved from the folder you run the script in.

## Tests

```bash
python -m unittest discover -s tests
```

The tests fake the Google client, so they need no credentials or network.

## Stack

Python, google-api-python-client, google-auth-oauthlib, python-dotenv.

## Known limits

- API quota: by default Google allows 100 search calls a day, and each page of up to 50 results is one call. Channel lookups use 1 unit each from the separate 10,000 unit daily quota. See [quota costs](https://developers.google.com/youtube/v3/determine_quota_cost).
- When the quota runs out the script stops with an error. Rows already written stay in the file.
- The output file is overwritten on each run.
- Channel titles are written to the CSV as they are. Be careful opening results in a spreadsheet, since a title starting with `=` can be read as a formula.
- `client_secret.json` and CSV files are gitignored. Never commit credentials.
