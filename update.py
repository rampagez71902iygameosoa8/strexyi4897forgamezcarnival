import urllib.request
import hashlib
import os
import sys
from pathlib import Path

# Original playlist source
SOURCE = "https://premiumplugx.live/stb/playlist.php"

OUTPUT = Path("playlist.m3u")
MAX_SIZE = 100 * 1024 * 1024

def fetch_playlist():
    print("[AXIOM] Fetching Sflex playlist...")

    request = urllib.request.Request(
        SOURCE,
        headers={
            "User-Agent": "Mozilla/5.0",
            "Accept": "*/*",
            "Cache-Control": "no-cache"
        }
    )

    with urllib.request.urlopen(request, timeout=90) as response:
        data = response.read(MAX_SIZE + 1)

    if len(data) > MAX_SIZE:
        raise RuntimeError("Playlist exceeds size limit.")

    return data

def validate(data):
    content = data.decode("utf-8-sig").strip()

    if not content.startswith("#EXTM3U"):
        raise RuntimeError(
            "Source did not return a valid M3U playlist."
        )

    if len(content.splitlines()) < 2:
        raise RuntimeError("Playlist appears empty.")

    return content + "\n"

def main():
    data = fetch_playlist()
    content = validate(data)

    new_hash = hashlib.sha256(
        content.encode("utf-8")
    ).hexdigest()

    if OUTPUT.exists():
        old_hash = hashlib.sha256(
            OUTPUT.read_bytes()
        ).hexdigest()

        if old_hash == new_hash:
            print("[AXIOM] Playlist unchanged.")
            return

    OUTPUT.write_text(content, encoding="utf-8")

    print("[AXIOM] Playlist updated successfully!")
    print("[AXIOM] SHA256:", new_hash)

if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print("[AXIOM ERROR]", error)
        sys.exit(1)
