import os
import csv
from pathlib import Path

import google_auth_oauthlib.flow
import googleapiclient.discovery
from dotenv import load_dotenv

SCOPES = ["https://www.googleapis.com/auth/youtube.force-ssl"]
MIN_SUBSCRIBERS = 2000
MAX_SUBSCRIBERS = 50000


def main(query):
    client_secret_file = os.getenv("YT_CLIENT_SECRET_FILE", "client_secret.json")
    output_file = os.getenv("YT_OUTPUT_FILE", "data.csv")
    min_subscribers = int(os.getenv("YT_MIN_SUBSCRIBERS", MIN_SUBSCRIBERS))
    max_subscribers = int(os.getenv("YT_MAX_SUBSCRIBERS", MAX_SUBSCRIBERS))

    flow = google_auth_oauthlib.flow.InstalledAppFlow.from_client_secrets_file(
        client_secret_file, SCOPES
    )
    credentials = flow.run_local_server(port=0)
    youtube = googleapiclient.discovery.build("youtube", "v3", credentials=credentials)

    seen_channel_ids = set()
    next_page_token = None

    with open(output_file, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Title", "Url", "Viewers", "Subscribers"])

        while True:
            response = youtube.search().list(
                part="snippet",
                maxResults=50,
                q=query,
                pageToken=next_page_token
            ).execute()

            for item in response["items"]:
                channel_id = item["snippet"]["channelId"]
                if channel_id in seen_channel_ids:
                    continue
                seen_channel_ids.add(channel_id)

                response_channel = youtube.channels().list(
                    part="snippet,statistics",
                    id=channel_id
                ).execute()

                if not response_channel.get("items"):
                    continue

                channel = response_channel["items"][0]
                stats = channel["statistics"]

                if stats["hiddenSubscriberCount"]:
                    continue

                subscribers = int(stats["subscriberCount"])
                if not (min_subscribers <= subscribers <= max_subscribers):
                    continue

                writer.writerow([
                    channel["snippet"]["title"],
                    f"https://www.youtube.com/channel/{channel_id}",
                    stats["viewCount"],
                    subscribers,
                ])
                print(f"Found: {channel['snippet']['title']} ({subscribers:,} subscribers)")

            next_page_token = response.get("nextPageToken")
            if not next_page_token:
                break


if __name__ == "__main__":
    load_dotenv(Path(__file__).with_name(".env"))
    search_query = input("Enter the hashtags that you want to search by: ")
    main(search_query)
