import os
import csv

import google_auth_oauthlib.flow
import googleapiclient.discovery

SCOPES = ["https://www.googleapis.com/auth/youtube.force-ssl"]
MIN_SUBSCRIBERS = 2000
MAX_SUBSCRIBERS = 50000


def main(query):
    # Disable OAuthlib's HTTPS verification when running locally.
    # *DO NOT* leave this option enabled in production.
    os.environ["OAUTHLIB_INSECURE_TRANSPORT"] = "1"

    flow = google_auth_oauthlib.flow.InstalledAppFlow.from_client_secrets_file(
        "client_secret.json", SCOPES
    )
    credentials = flow.run_local_server(port=0)
    youtube = googleapiclient.discovery.build("youtube", "v3", credentials=credentials)

    seen_channel_ids = set()
    next_page_token = None

    with open("data.csv", "w", encoding="utf-8", newline="") as f:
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

                if not response_channel["items"]:
                    continue

                channel = response_channel["items"][0]
                stats = channel["statistics"]

                if stats["hiddenSubscriberCount"]:
                    continue

                subscribers = int(stats["subscriberCount"])
                if not (MIN_SUBSCRIBERS <= subscribers <= MAX_SUBSCRIBERS):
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
    search_query = input("Enter the hashtags that you want to search by: ")
    main(search_query)
