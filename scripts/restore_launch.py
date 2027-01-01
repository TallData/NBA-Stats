"""Retrieve the approved article only on the release runner after its ET embargo."""
import hashlib
import json
import os
import subprocess

from research import LAUNCH, LAUNCH_DATE, datetime, ZoneInfo

DIGEST = "dea612660386285157efccaa7a79d81936b5767a0d4e6ed23f24aaaaa4fca701"


def restore(day):
    if day < LAUNCH_DATE:
        return
    published = LAUNCH.parent.parent / "site" / "alien.html"
    if published.is_file():
        raw = published.read_bytes().replace(b'<script defer src="player-cards.js"></script>', b"")
        if hashlib.sha256(raw).hexdigest() == DIGEST:
            LAUNCH.write_bytes(raw)
            return
    repo = os.environ["GITHUB_REPOSITORY"]
    releases = json.loads(subprocess.check_output(
        ["gh", "api", f"repos/{repo}/releases?per_page=100"]))
    assets = [a for r in releases if r["draft"] and r["tag_name"] == "editorial-2027-03-01"
              for a in r["assets"] if a["name"] == "alien.html"]
    if len(assets) != 1:
        raise RuntimeError("Expected one approved launch asset in the editorial draft")
    data = subprocess.check_output(["gh", "api", "-H", "Accept: application/octet-stream",
                                    f"repos/{repo}/releases/assets/{assets[0]['id']}"])
    if hashlib.sha256(data).hexdigest() != DIGEST:
        raise ValueError("Unexpected launch asset")
    LAUNCH.write_bytes(data)


if __name__ == "__main__":
    restore(datetime.now(ZoneInfo("America/New_York")).date().isoformat())
