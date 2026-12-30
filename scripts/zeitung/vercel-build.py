#!/usr/bin/env python3
"""Vercel-Build für die Startseiten-Verlinkung der Branchenzeitungen.

Produktion: Startseiten-Block nur, wenn die Zeitungsübersichten existieren und
das Startdatum (Europe/Berlin) erreicht ist. Vor dem 1.1.2027 bleibt der Block aus.

Preview: erzeugt Beispiel-Zeitungsseiten im Seitenbaum (noindex, nicht committen)
und blendet den Block ein, damit die Vorschau die Links prüfen kann.

Die Beispieldateien entstehen nur im Build und gehören nicht ins Repository.
zeitung/branchen/ und zeitung/state/seen.json werden nicht verändert.
"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
START = "2027-01-01"


def run(args, env=None):
    subprocess.run(args, cwd=ROOT, check=True, env=env)


def main():
    env_name = os.environ.get("VERCEL_ENV") or ""
    py = sys.executable
    if env_name == "preview":
        print("Vercel-Preview: Beispiel-Zeitungsseiten erzeugen und Startseiten-Block einblenden")
        run([py, os.path.join("scripts", "zeitung", "render.py"), "--date", START, "--preview-publish"])
        env = os.environ.copy()
        env["ZEITUNG_HOME_LINKS"] = "1"
        run([py, os.path.join("scripts", "build-nodes.py"), "--news-only"], env=env)
        return
    print(f"Vercel-Build ({env_name or 'lokal'}): Startseiten-Block nach Zeitungsseiten und Startdatum setzen")
    run([py, os.path.join("scripts", "build-nodes.py"), "--news-only"])


if __name__ == "__main__":
    main()
