from bs4 import BeautifulSoup
import requests
from datetime import datetime,timedelta
from ytmusicapi import YTMusic


def get_billboard_chart():
    print("getting billboard chart")
    travel_dest = input("What year would you like to travel to (yyyy-mm-dd)?")

    # Need to modify travel_dest to next Saturday
    dt_obj = datetime.strptime(travel_dest, "%Y-%m-%d")
    days_until_saturday = (5 - dt_obj.weekday()) % 7
    next_saturday = dt_obj + timedelta(days=days_until_saturday)
    travel_dest = next_saturday.strftime("%Y-%m-%d")

    try:
        response = requests.get(url = f"https://appbrewery.github.io/bakeboard-hot-100/{travel_dest}")
        response.raise_for_status()
    except requests.exceptions.HTTPError as err:
        print(f"Could not find billboard chart for {travel_dest}. Please try another date.")
        return get_billboard_chart()
    else:
        print("Found billboard chart.")
        return travel_dest, response

def make_list(html_content):
    print("Making list of songs...")
    songs = []

    for entry in html_content.select(selector=".chart-entry__info"):
        songs.append(f"{entry.select_one("h3").text} {entry.select_one("span").text}")

    print("Finished making list of songs.")
    return songs


def make_playlist(timestamp, songs):
    print("Making playlist...")
    yt = YTMusic("browser.json")

    # # Verify dupes
    # for playlist in yt.get_playlist():
    #     if timestamp in playlist["title"]:
    #         print(f"Already have a playlist for {timestamp}.")
    #         return

    # Create a playlist
    pl = yt.create_playlist(title=f"{timestamp} Billboard Top 100", description = f"Scrapping top 100 songs from {timestamp} using billboard.com charts")

    for song in songs:
        # Get first result (almost guaranteed to be song to add to playlist)
        search = yt.search(query=song, filter="songs")[0]
        song_id = search["videoId"]
        # Add song to playlist
        yt.add_playlist_items(playlistId = pl, videoIds = [song_id], duplicates = True)
    print("Playlist creation complete.")

timestamp, chart = get_billboard_chart()
songs = make_list(BeautifulSoup(chart.content, "html.parser"))
make_playlist(timestamp, songs)




