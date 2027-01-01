#!/usr/bin/env python3
"""Pull my accepted LeetCode solutions that aren't in this repo yet.

Needs my LeetCode login cookie in the LEETCODE_SESSION environment variable
(and, optionally, LEETCODE_CSRF_TOKEN). In the workflow both come from repo
secrets. Without them, or once the cookie expires, it prints a note and exits
without error, and the README keeps updating from public data.

For each solved problem with no code here, it takes the latest accepted
submission and writes it the way the LeetSync extension does:
    <questionId>-<slug>/README.md      problem statement
    <questionId>-<slug>/<slug>.<ext>   my solution
Existing files are never overwritten.
"""
import json
import os
import re
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / ".github" / "leetcode" / "problems.json"
FOLDER = re.compile(r"^(\d+)-([a-z0-9]+(?:-[a-z0-9]+)*)$")
MAX_PER_RUN = int(os.environ.get("SYNC_MAX_PER_RUN", "200"))
EXT = {
    "bash": "sh", "c": "c", "cpp": "cpp", "csharp": "cs", "dart": "dart", "elixir": "ex",
    "erlang": "erl", "golang": "go", "java": "java", "javascript": "js", "kotlin": "kt",
    "mssql": "sql", "mysql": "sql", "oraclesql": "sql", "php": "php", "postgresql": "sql",
    "python": "py", "python3": "py", "pythondata": "py", "racket": "rkt", "ruby": "rb",
    "rust": "rs", "scala": "scala", "swift": "swift", "typescript": "ts",
}
BADGE = {"Easy": "brightgreen", "Medium": "orange", "Hard": "red"}
ACCEPTED = 10  # LeetCode's status code for "Accepted"


class SessionError(Exception):
    pass


def clean_session(raw):
    """Accept the bare cookie value, "LEETCODE_SESSION=value", or a whole cookie
    row copied from Chrome DevTools (name, value, domain, expiry... separated by tabs)."""
    m = re.search(r"eyJ[\w-]+\.[\w-]+\.[\w-]+", raw)
    return m.group(0) if m else raw.strip()


def clean_csrf(raw):
    """Same for csrftoken, whose value is plain letters and digits."""
    raw = re.sub(r"^\s*csrftoken\s*[=\s]\s*", "", raw)
    m = re.match(r"[A-Za-z0-9]+", raw.strip())
    return m.group(0) if m else raw.strip()


def make_gql(session, csrf):
    cookie = f"LEETCODE_SESSION={session}" + (f"; csrftoken={csrf}" if csrf else "")
    headers = {
        "Content-Type": "application/json",
        "Referer": "https://leetcode.com",
        "Origin": "https://leetcode.com",
        "User-Agent": "Mozilla/5.0",
        "Cookie": cookie,
    }
    if csrf:
        headers["x-csrftoken"] = csrf

    def gql(query, variables):
        body = json.dumps({"query": query, "variables": variables}).encode()
        err = None
        for attempt in range(4):
            try:
                req = urllib.request.Request("https://leetcode.com/graphql", data=body, headers=headers)
                with urllib.request.urlopen(req, timeout=30) as resp:
                    out = json.load(resp)
                if out.get("errors"):
                    raise RuntimeError(out["errors"][0].get("message", "GraphQL error"))
                time.sleep(0.7)  # stay well under LeetCode's rate limits
                return out["data"]
            except Exception as e:
                err = e
                time.sleep(3 * (attempt + 1))
        raise err

    return gql


def solved_problems(gql):
    """Every problem I've solved: [{slug, id, title, difficulty}]"""
    query = (
        "query($f:UserProgressQuestionListInput){userProgressQuestionList(filters:$f)"
        "{totalNum questions{titleSlug frontendId title difficulty}}}"
    )
    out, skip = [], 0
    while True:
        page = gql(query, {"f": {"skip": skip, "limit": 50, "questionStatus": "SOLVED"}})["userProgressQuestionList"]
        if page is None:
            raise SessionError("LeetCode didn't accept the login cookie (it may have expired)")
        qs = page.get("questions") or []
        out += [
            {"slug": q["titleSlug"], "id": str(q["frontendId"]), "title": q["title"],
             "difficulty": (q.get("difficulty") or "").capitalize()}
            for q in qs
        ]
        skip += len(qs)
        if not qs or skip >= (page.get("totalNum") or 0):
            return out


def latest_accepted(gql, slug):
    """(code, language slug) of my most recent accepted submission, or None."""
    subs = gql(
        "query($o:Int!,$l:Int!,$s:String!,$st:Int){questionSubmissionList(offset:$o,limit:$l,questionSlug:$s,status:$st)"
        "{submissions{id statusDisplay lang timestamp}}}",
        {"o": 0, "l": 20, "s": slug, "st": ACCEPTED},
    )["questionSubmissionList"]
    subs = [s for s in (subs or {}).get("submissions") or [] if s.get("statusDisplay") == "Accepted"]
    if not subs:
        return None
    newest = max(subs, key=lambda s: int(s["timestamp"]))
    detail = gql(
        "query($id:Int!){submissionDetails(submissionId:$id){code lang{name}}}",
        {"id": int(newest["id"])},
    )["submissionDetails"]
    if not detail or not detail.get("code"):
        return None
    return detail["code"], (detail.get("lang") or {}).get("name") or newest["lang"]


def question(gql, slug):
    return gql(
        "query($s:String!){question(titleSlug:$s){questionId title difficulty content}}", {"s": slug}
    )["question"]


def existing_folders():
    """slug -> (folder, has_code)"""
    found = {}
    for d in ROOT.iterdir():
        m = FOLDER.match(d.name)
        if d.is_dir() and m:
            has_code = any(f.is_file() and f.suffix.lower() != ".md" for f in d.iterdir())
            if has_code or m.group(2) not in found:
                found[m.group(2)] = (d, has_code)
    return found


def main():
    session = clean_session(os.environ.get("LEETCODE_SESSION", ""))
    if not session:
        print("LEETCODE_SESSION is not set; skipping the solution sync.")
        return
    gql = make_gql(session, clean_csrf(os.environ.get("LEETCODE_CSRF_TOKEN", "")))

    try:
        solved = solved_problems(gql)
    except SessionError as e:
        print(f"warning: {e}. Update the LEETCODE_SESSION secret to resume syncing code.", file=sys.stderr)
        return
    print(f"LeetCode reports {len(solved)} solved problems.")

    # Record every solved problem, so the README lists it even if its code can't be fetched.
    data = json.loads(DATA.read_text()) if DATA.exists() else {}
    data.setdefault("solved", {})
    for p in solved:
        data["solved"].setdefault(p["slug"], 0)
    DATA.parent.mkdir(parents=True, exist_ok=True)
    DATA.write_text(json.dumps(data, indent=1, sort_keys=True) + "\n")

    folders = existing_folders()
    missing = [p for p in solved if not folders.get(p["slug"], (None, False))[1]]
    print(f"{len(missing)} of them have no code in the repo yet.")

    added = 0
    for p in missing[:MAX_PER_RUN]:
        slug = p["slug"]
        try:
            sub = latest_accepted(gql, slug)
            if not sub:
                print(f"  {slug}: no accepted submission found, skipping")
                continue
            code, lang = sub
            q = question(gql, slug) or {}
            folder = folders.get(slug, (None, False))[0] or ROOT / f"{q.get('questionId') or p['id']}-{slug}"
            folder.mkdir(exist_ok=True)

            readme = folder / "README.md"
            if not readme.exists():
                title = q.get("title") or p["title"]
                diff = q.get("difficulty") or p["difficulty"]
                readme.write_text(
                    f"<h2><a href=\"https://leetcode.com/problems/{slug}\">{title}</a></h2> "
                    f"<img src='https://img.shields.io/badge/Difficulty-{diff}-{BADGE.get(diff, 'blue')}' "
                    f"alt='Difficulty: {diff}' /><hr>{q.get('content') or ''}"
                )
            target = folder / f"{slug}.{EXT.get(lang, lang)}"
            if not target.exists():
                target.write_text(code if code.endswith("\n") else code + "\n")
                added += 1
                print(f"  added {target.relative_to(ROOT)}")
        except Exception as e:
            print(f"  warning: {slug}: {e}", file=sys.stderr)

    left = max(0, len(missing) - MAX_PER_RUN)
    print(f"Added {added} solutions." + (f" {left} more will be synced on the next run." if left else ""))


if __name__ == "__main__":
    main()
