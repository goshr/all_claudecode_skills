"""Title ledger (never repeat a topic).
python titles.py --ws <ws> list
python titles.py --ws <ws> check "Australia Lost a War to Birds"     -> warns if too similar to a used title
python titles.py --ws <ws> add "Title" [--topic "short topic words"]"""
import argparse, difflib, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa

ap = argparse.ArgumentParser()
ap.add_argument("--ws", default=None)
ap.add_argument("cmd", choices=["list", "check", "add"])
ap.add_argument("title", nargs="?")
ap.add_argument("--topic", default="")
a = ap.parse_args()
ws = ws_of(a.ws)
c = load_cfg(ws)
used = c.get("used_titles", [])
norm = lambda s: re.sub(r"[^a-z0-9 ]", "", s.lower())  # noqa


def entries():
    for u in used:
        yield (u["title"], u.get("topic", "")) if isinstance(u, dict) else (u, "")


if a.cmd == "list":
    for t, tp in entries():
        print(f"- {t}" + (f"   [{tp}]" if tp else ""))
    print(f"({len(used)} used)")
elif a.cmd == "check":
    best = max(((difflib.SequenceMatcher(None, norm(a.title), norm(t + ' ' + tp)).ratio(), t) for t, tp in entries()), default=(0, ""))
    words = set(norm(a.title).split()) - {"the", "a", "an", "of", "to", "why", "how", "and", "with", "had", "was", "for", "in", "on"}
    overlap = [t for t, tp in entries() if len(words & set(norm(t + " " + tp).split())) >= 2]
    print(f"closest used: '{best[1]}' similarity {best[0]:.2f}")
    if best[0] >= 0.6 or overlap:
        print("TOO CLOSE to:", ", ".join(overlap or [best[1]]), "-> pick another topic")
        sys.exit(1)
    print("OK - new topic")
else:
    if not a.title:
        raise SystemExit("give a title")
    used.append({"title": a.title, "topic": a.topic})
    c["used_titles"] = used
    save_cfg(ws, c)
    print(f"added: {a.title}")
