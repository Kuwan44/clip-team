"""Reicht Links fertig geposteter Clips bei einer Whop-Kampagne (Content Rewards / Bounty) ein.

Nutzt die offizielle Whop-API: POST /api/v1/bounty_submissions.
Die API verlangt einen *Nutzer*-Token (OAuth-Login des Clippers), ein Firmen-API-Schlüssel reicht nicht.

Token-Quelle (in dieser Reihenfolge):
  1. Umgebungsvariable WHOP_TOKEN
  2. Whop-CLI (`whop login`), falls installiert: dann wird `whop bounty-submissions create` benutzt

Beispiele:
  python whop_submit.py --find TJR
  python whop_submit.py --bounty bnty_xxx --clip stbarths/clip_01 \
      --url https://www.tiktok.com/@wbk/video/123 \
      --url https://www.instagram.com/reel/abc/ \
      --url https://youtube.com/shorts/xyz

Jeder Link wird nur einmal eingereicht. Das Protokoll liegt in whop_submissions.json.
Ohne Netz/Token bricht das Skript mit klarer Meldung ab und reicht nichts doppelt ein.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

API = "https://api.whop.com/api/v1"
LOG = Path(__file__).with_name("whop_submissions.json")
ALLOWED_HOSTS = ("tiktok.com", "instagram.com", "youtube.com", "youtu.be")


def load_log() -> dict:
    if LOG.exists():
        return json.loads(LOG.read_text(encoding="utf-8"))
    return {"submissions": []}


def save_log(log: dict) -> None:
    LOG.write_text(json.dumps(log, indent=2, ensure_ascii=False), encoding="utf-8")


def already_submitted(log: dict, bounty: str, url: str) -> bool:
    return any(s["bounty_id"] == bounty and s["url"] == url and s.get("status") == "ok"
               for s in log["submissions"])


def idem_key(bounty: str, url: str) -> str:
    return "clipteam-" + hashlib.sha256(f"{bounty}|{url}".encode()).hexdigest()[:40]


def check_url(url: str) -> None:
    if not url.startswith("https://") or not any(h in url for h in ALLOWED_HOSTS):
        sys.exit(f"Abbruch: {url} ist kein TikTok-, Instagram- oder YouTube-Link (Kampagnenregel).")


def api_request(method: str, path: str, token: str, body: dict | None = None,
                idem: str | None = None) -> dict:
    req = urllib.request.Request(API + path, method=method,
                                 data=json.dumps(body).encode() if body is not None else None)
    req.add_header("Authorization", f"Bearer {token}")
    req.add_header("Content-Type", "application/json")
    if idem:
        req.add_header("Idempotency-Key", idem)
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read() or b"{}")
        except urllib.error.HTTPError as e:
            detail = e.read().decode(errors="replace")[:500]
            if e.code in (429, 500, 502, 503, 504) and attempt < 3:
                time.sleep(2 ** attempt * 2)
                continue
            raise RuntimeError(f"HTTP {e.code}: {detail}") from None
        except urllib.error.URLError as e:
            if attempt < 3:
                time.sleep(2 ** attempt * 2)
                continue
            raise RuntimeError(f"Netzwerkfehler: {e.reason}") from None
    raise RuntimeError("unerreichbar")


def cli_request(args: list[str], idem: str | None = None) -> dict:
    cmd = ["whop", *args, "--format", "json"]
    if idem:
        cmd += ["--idempotency-key", idem]
    r = subprocess.run(cmd, capture_output=True, text=True, shell=(os.name == "nt"))
    if r.returncode != 0:
        raise RuntimeError((r.stdout + r.stderr).strip()[:800])
    return json.loads(r.stdout or "{}")


def backend() -> tuple[str, str | None]:
    token = os.environ.get("WHOP_TOKEN", "").strip()
    if token:
        return "api", token
    if shutil.which("whop"):
        return "cli", None
    sys.exit("Kein Whop-Login: WHOP_TOKEN setzen oder einmal `whop login --method oauth` ausführen.")


def find_bounties(query: str) -> None:
    mode, token = backend()
    if mode == "api":
        res = api_request("GET", f"/bounties?query={urllib.request.quote(query)}&first=20", token)
    else:
        res = cli_request(["bounties", "list", "--query", query, "--first", "20"])
    for b in res.get("data", res if isinstance(res, list) else []):
        print(f"{b.get('id')}  {b.get('status', '')}  {b.get('business_goal_type', '')}  {b.get('title', '')}")


def submit(bounty: str, urls: list[str], clip: str | None, caption: str | None, dry: bool) -> int:
    log = load_log()
    todo = [u for u in urls if not already_submitted(log, bounty, u)]
    for u in urls:
        if u not in todo:
            print(f"übersprungen (schon eingereicht): {u}")
    if not todo:
        return 0
    for u in todo:
        check_url(u)
    mode, token = backend()
    failed = 0
    for u in todo:
        entry = {"bounty_id": bounty, "url": u, "clip": clip,
                 "time": time.strftime("%Y-%m-%dT%H:%M:%S%z")}
        deliverable = {"urls": [u]}
        if caption:
            deliverable["caption"] = caption
        if dry:
            print(f"[dry-run] würde einreichen: {u}")
            continue
        try:
            if mode == "api":
                res = api_request("POST", "/bounty_submissions", token,
                                  {"bounty_id": bounty, "deliverable": deliverable}, idem_key(bounty, u))
            else:
                res = cli_request(["bounty-submissions", "create", "--bounty_id", bounty,
                                   "--deliverable", json.dumps(deliverable)], idem_key(bounty, u))
            entry.update(status="ok", submission_id=res.get("id"))
            print(f"eingereicht: {u} -> {res.get('id')}")
        except RuntimeError as e:
            entry.update(status="fehler", error=str(e))
            print(f"FEHLER bei {u}: {e}", file=sys.stderr)
            failed += 1
        log["submissions"].append(entry)
        save_log(log)
    return 1 if failed else 0


def main() -> None:
    p = argparse.ArgumentParser(description="Clip-Links bei Whop einreichen")
    p.add_argument("--find", metavar="SUCHWORT", help="Kampagnen (Bounties) suchen, z. B. TJR")
    p.add_argument("--bounty", default=os.environ.get("WHOP_BOUNTY_ID"), help="bnty_… (oder WHOP_BOUNTY_ID)")
    p.add_argument("--url", action="append", default=[], help="öffentlicher Link zum Post (mehrfach)")
    p.add_argument("--clip", help="z. B. stbarths/clip_01 (nur fürs Protokoll)")
    p.add_argument("--caption", help="optionaler Hinweis für die Prüfer")
    p.add_argument("--dry-run", action="store_true")
    a = p.parse_args()
    if a.find:
        find_bounties(a.find)
        return
    if not a.bounty or not a.url:
        p.error("--bounty und mindestens ein --url nötig")
    sys.exit(submit(a.bounty, a.url, a.clip, a.caption, a.dry_run))


if __name__ == "__main__":
    main()
