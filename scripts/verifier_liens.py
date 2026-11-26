#!/usr/bin/env python3
"""Vérifie que les URL citées dans SKILL.md et references/ répondent encore.

Usage : python3 scripts/verifier_liens.py
Les URL contenant un gabarit (<IDCC>, <slug>, *.) sont ignorées.
Un 403 signale souvent un site qui refuse les robots : vérifier à la main.
"""
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
MOTIF = re.compile(r"https?://[^\s`)\]>|\"']+")


def urls():
    trouvees = {}
    for f in [RACINE / "SKILL.md", *sorted((RACINE / "references").glob("*.md"))]:
        for u in MOTIF.findall(f.read_text(encoding="utf-8")):
            u = u.rstrip(".,;:")
            if "<" in u or "*" in u or u.endswith("/contribution/"):
                continue
            trouvees.setdefault(u, f.name)
    return trouvees


def tester(u):
    for methode in ("HEAD", "GET"):
        req = urllib.request.Request(u, method=methode, headers={"User-Agent": "Mozilla/5.0 (link-check)"})
        try:
            with urllib.request.urlopen(req, timeout=15) as r:
                return r.status
        except urllib.error.HTTPError as e:
            if methode == "HEAD" and e.code in (403, 405, 501):
                continue
            return e.code
        except Exception as e:  # réseau, DNS, TLS
            return type(e).__name__
    return "?"


def main():
    ko = 0
    for u, f in urls().items():
        s = tester(u)
        ok = isinstance(s, int) and s < 400
        ko += not ok
        print(f"{'OK ' if ok else 'KO '} {s!s:<20} {u}  ({f})")
    print(f"\n{ko} lien(s) à vérifier.")
    sys.exit(1 if ko else 0)


if __name__ == "__main__":
    main()
