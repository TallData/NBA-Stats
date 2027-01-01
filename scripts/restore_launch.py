"""Retrieve the approved article only on the release runner after its ET embargo."""
import base64
import gzip
import hashlib
import json
import os
import subprocess

from research import LAUNCH, LAUNCH_DATE, datetime, ZoneInfo

DIGEST = "53c666606e04bfd2248b1007217b316ad82becf2462ffb0adbff9e444c21bd64"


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
    draft = json.loads(subprocess.check_output(
        ["gh", "api", f"repos/{repo}/releases/506892287"]))
    if not draft["draft"] or draft["id"] != 506892287:
        raise RuntimeError("Expected private editorial draft")
    archive = draft["body"].splitlines()[-1]
    data = gzip.decompress(base64.b64decode(archive, validate=True))
    if hashlib.sha256(data).hexdigest() != DIGEST:
        raise ValueError("Unexpected launch asset")
    LAUNCH.write_bytes(data)


if __name__ == "__main__":
    restore(datetime.now(ZoneInfo("America/New_York")).date().isoformat())
