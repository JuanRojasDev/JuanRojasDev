"""Renders a random song from songs.json as a Spotify card.

Usage: python render.py OUTPUT.svg [song number]
The design (card.svg.j2) is the "spotify-embed" theme of
https://github.com/kittinan/spotify-github-profile (MIT, see LICENSE).
"""
import base64
import json
import random
import sys
import urllib.parse
import urllib.request
from html import escape
from pathlib import Path

from jinja2 import Template

HERE = Path(__file__).parent


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=20) as response:
        return response.read()


def load_cover(song_id):
    track_url = urllib.parse.quote(f"https://open.spotify.com/track/{song_id}", safe="")
    cover_url = json.loads(fetch(f"https://open.spotify.com/oembed?url={track_url}"))["thumbnail_url"]
    cover = urllib.parse.urlparse(cover_url)
    if cover.scheme != "https" or not (cover.hostname or "").endswith((".spotifycdn.com", ".scdn.co")):
        raise RuntimeError(f"Unexpected cover address: {cover_url}")
    return base64.b64encode(fetch(cover_url)).decode("ascii")


def render(song):
    seconds = song["ms"] // 1000
    template = Template((HERE / "card.svg.j2").read_text(encoding="utf-8"))
    return template.render(
        song_name=escape(song["title"]),
        artist_name=escape(song["artist"]),
        img=load_cover(song["id"]),
        cover_image=True,
        is_now_playing=False,
        title_text="Coding soundtrack",
        mode="dark",
        border_radius=12,
        progress_data={
            "progress_percentage": 0,
            "current_time": "0:00",
            "remaining_time": f"{seconds // 60}:{seconds % 60:02d}",
        },
    )


def main():
    songs = json.loads((HERE / "songs.json").read_text(encoding="utf-8"))
    song = songs[int(sys.argv[2])] if len(sys.argv) > 2 else random.choice(songs)
    output = Path(sys.argv[1])
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(render(song), encoding="utf-8")
    print(ascii(f"{song['title']} - {song['artist']}"))


if __name__ == "__main__":
    main()
