#!/usr/bin/env python3
"""Rebuild the problem list in README.md.

Problems come from two places:
  1. The problem folders in this repo, which the LeetSync extension pushes.
  2. My latest accepted submissions on LeetCode (public API, last 20), so a
     problem is listed even when the extension didn't push its code.

Only the part of README.md between the leetcode:start and leetcode:end markers
is rewritten; everything outside them stays as written. Uses only the standard
library, so the workflow needs no installs.
"""
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

USERNAME = os.environ.get("LEETCODE_USERNAME", "PrinceTomar1")
ROOT = Path(__file__).resolve().parents[2]
README = ROOT / "README.md"
DATA = ROOT / ".github" / "leetcode" / "problems.json"
START, END = "<!-- leetcode:start -->", "<!-- leetcode:end -->"
IST = timezone(timedelta(hours=5, minutes=30))
FOLDER = re.compile(r"^(\d+)-([a-z0-9]+(?:-[a-z0-9]+)*)$")
LANGS = {
    "c": "C", "cpp": "C++", "cs": "C#", "dart": "Dart", "go": "Go", "java": "Java",
    "js": "JavaScript", "kt": "Kotlin", "php": "PHP", "py": "Python", "rb": "Ruby",
    "rs": "Rust", "scala": "Scala", "sh": "Bash", "sql": "SQL", "swift": "Swift",
    "ts": "TypeScript", "rkt": "Racket", "erl": "Erlang", "ex": "Elixir",
}
ORDER = {"Easy": 0, "Medium": 1, "Hard": 2}

DEFAULT_INTRO = """# LeetCode Solutions

My solutions to LeetCode problems, from daily practice. Each folder holds the problem statement (`README.md`) next to my accepted solution.
"""


def warn(msg):
    print(f"warning: {msg}", file=sys.stderr)


def gql(query, variables):
    req = urllib.request.Request(
        "https://leetcode.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={
            "Content-Type": "application/json",
            "Referer": "https://leetcode.com",
            "User-Agent": "Mozilla/5.0",
        },
    )
    err = None
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                body = json.load(resp)
            if body.get("errors"):
                raise RuntimeError(body["errors"][0].get("message", "GraphQL error"))
            return body["data"]
        except Exception as e:  # network error, rate limit, bad JSON
            err = e
            time.sleep(2 * (attempt + 1))
    raise err


def fetch_question(slug):
    q = gql(
        "query($s:String!){question(titleSlug:$s){questionFrontendId title difficulty topicTags{name}}}",
        {"s": slug},
    )["question"]
    if not q:
        raise RuntimeError("no such problem")
    time.sleep(0.3)  # be gentle when fetching many new problems at once
    return {
        "id": q["questionFrontendId"],
        "title": q["title"],
        "difficulty": q["difficulty"],
        "tags": [t["name"] for t in q["topicTags"]],
    }


def from_folder_readme(folder, number):
    """Fallback when LeetCode can't be reached: read LeetSync's problem README."""
    text = (folder / "README.md").read_text(errors="ignore") if (folder / "README.md").exists() else ""
    title = re.search(r"<a href=[^>]*>([^<]+)</a>", text)
    diff = re.search(r"Difficulty-(Easy|Medium|Hard)", text)
    if not (title and diff):
        return None
    return {"id": number, "title": title.group(1), "difficulty": diff.group(1), "tags": [], "fallback": True}


def scan_repo():
    """slug -> {"folder": Path, "number": str, "files": [(language, relative path)]}

    A folder with only LeetSync's README.md (the code push failed) is still a
    solved problem, just one with no code here.
    """
    found = {}
    for d in sorted(ROOT.iterdir()):
        m = FOLDER.match(d.name)
        if not (d.is_dir() and m):
            continue
        files = [
            (LANGS.get(f.suffix[1:].lower(), f.suffix[1:] or f.name), f"{d.name}/{f.name}")
            for f in sorted(d.iterdir())
            if f.is_file() and f.suffix.lower() != ".md"
        ]
        if files or (d / "README.md").exists():
            entry = found.setdefault(m.group(2), {"folder": d, "number": m.group(1), "files": []})
            entry["files"] += files
    return found


def has_code(slug, repo):
    return bool(repo.get(slug, {}).get("files"))


def sort_key(p):
    try:
        return (0, int(p["id"]))
    except ValueError:
        return (1, p["id"])


def render(rows, repo, data):
    total = len(rows)
    counts = {d: sum(1 for r in rows if r["difficulty"] == d) for d in ORDER}
    with_code = sum(1 for r in rows if has_code(r["slug"], repo))
    profile = data.get("profile") or {}
    profile_url = f"https://leetcode.com/u/{USERNAME}/"

    out = [START, ""]
    if profile.get("All"):
        # Headline is my real LeetCode total, which can be ahead of what's synced here.
        out.append(
            f"**{profile['All']} problems solved on [LeetCode]({profile_url})** · "
            f"{profile.get('Easy', 0)} Easy · {profile.get('Medium', 0)} Medium · {profile.get('Hard', 0)} Hard"
        )
        out.append("")
        if total < profile["All"]:
            out += [f"{total} of them are listed below so far, {with_code} with code in this repo.", ""]
        elif with_code < total:
            out += [f"My code for {with_code} of them is in this repo.", ""]
    else:
        out.append(f"**{total} problems** · {counts['Easy']} Easy · {counts['Medium']} Medium · {counts['Hard']} Hard")
        out.append("")
        if with_code < total:
            out += [f"My code for {with_code} of them is in this repo.", ""]

    meta = data["problems"]
    recent, seen = [], set()
    for sub in data.get("recent", []):
        if sub["slug"] in seen or sub["slug"] not in meta:
            continue
        seen.add(sub["slug"])
        recent.append(sub)
        if len(recent) == 5:
            break
    if recent:
        out += ["### Recently solved", ""]
        for sub in recent:
            p = meta[sub["slug"]]
            day = datetime.fromtimestamp(sub["timestamp"], IST).strftime("%-d %b %Y")
            out.append(f"- {day} · [{p['title']}](https://leetcode.com/problems/{sub['slug']}/) · {p['difficulty']}")
        out.append("")

    out += ["### All problems", "", "| # | Problem | Difficulty | Solution |", "|---:|---|---|---|"]
    for r in rows:
        files = repo.get(r["slug"], {}).get("files", [])
        code = ", ".join(f"[{lang}]({urllib.parse.quote(path)})" for lang, path in files) or "—"
        out.append(
            f"| {r['id']} | [{r['title']}](https://leetcode.com/problems/{r['slug']}/) | {r['difficulty']} | {code} |"
        )
    out += [
        "",
        "<sub>This list updates itself. A GitHub Action rebuilds it whenever a solution is pushed, "
        "and every 15 minutes it checks LeetCode for problems I've solved since. "
        "Problems marked — are solved on LeetCode but their code isn't in the repo yet.</sub>",
        "",
        END,
    ]
    return "\n".join(out)


def main():
    data = json.loads(DATA.read_text()) if DATA.exists() else {}
    data.setdefault("problems", {})
    data.setdefault("solved", {})
    before = json.dumps(data, sort_keys=True)

    repo = scan_repo()

    try:
        feed = gql(
            "query($u:String!,$l:Int!){recentAcSubmissionList(username:$u,limit:$l){titleSlug timestamp}}",
            {"u": USERNAME, "l": 20},
        )["recentAcSubmissionList"]
        data["recent"] = [{"slug": s["titleSlug"], "timestamp": int(s["timestamp"])} for s in feed]
        for s in data["recent"]:
            old = data["solved"].get(s["slug"])
            data["solved"][s["slug"]] = min(old, s["timestamp"]) if old else s["timestamp"]
    except Exception as e:
        warn(f"could not read recent submissions, keeping the last known list: {e}")

    try:
        stats = gql(
            "query($u:String!){matchedUser(username:$u){submitStatsGlobal{acSubmissionNum{difficulty count}}}}",
            {"u": USERNAME},
        )["matchedUser"]["submitStatsGlobal"]["acSubmissionNum"]
        data["profile"] = {s["difficulty"]: s["count"] for s in stats}
    except Exception as e:
        warn(f"could not read profile stats, keeping the last known numbers: {e}")

    slugs = set(repo) | set(data["solved"])
    for slug in sorted(slugs):
        cached = data["problems"].get(slug)
        if cached and not cached.get("fallback"):
            continue
        try:
            data["problems"][slug] = fetch_question(slug)
        except Exception as e:
            fallback = from_folder_readme(repo[slug]["folder"], repo[slug]["number"]) if slug in repo else None
            if fallback:
                data["problems"][slug] = fallback
            warn(f"could not fetch {slug} from LeetCode ({e}); {'using its folder README' if fallback else 'skipping for now'}")

    rows = sorted(
        ({"slug": s, **data["problems"][s]} for s in slugs if s in data["problems"]),
        key=sort_key,
    )
    block = render(rows, repo, data)

    text = README.read_text() if README.exists() else DEFAULT_INTRO
    if START in text and END in text:
        head, rest = text.split(START, 1)
        tail = rest.split(END, 1)[1]
        new = head + block + tail
    else:
        new = text.rstrip() + "\n\n" + block + "\n"

    if new != text:
        README.write_text(new)
        print(f"README.md updated: {len(rows)} problems, {sum(1 for r in rows if has_code(r['slug'], repo))} with code")
    else:
        print("README.md already up to date")
    if json.dumps(data, sort_keys=True) != before:
        DATA.parent.mkdir(parents=True, exist_ok=True)
        DATA.write_text(json.dumps(data, indent=1, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
