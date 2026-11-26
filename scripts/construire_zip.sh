#!/bin/sh
# Construit dist/droit-du-travail.zip pour l'upload sur claude.ai ou ChatGPT :
# un dossier racine droit-du-travail/ contenant SKILL.md, references/, scripts/
# et profil.example.json. Les fichiers de développement (evals, manifestes de
# plugin, README) ne sont pas inclus.
set -eu
cd "$(dirname "$0")/.."
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
mkdir -p "$tmp/droit-du-travail" dist
cp -R SKILL.md profil.example.json references scripts "$tmp/droit-du-travail/"
find "$tmp" -name '.DS_Store' -delete
rm -f dist/droit-du-travail.zip
(cd "$tmp" && zip -qr - droit-du-travail) > dist/droit-du-travail.zip
echo "dist/droit-du-travail.zip"
unzip -l dist/droit-du-travail.zip | tail -n +4 | sed '$d' | sed '$d' | awk '{print "  " $4}'
