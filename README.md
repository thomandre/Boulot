# droit-du-travail

Skill Claude pour le droit du travail français, inspiré de [paperasse](https://github.com/romainsimon/paperasse).

Il répond à partir des sources officielles à jour (Légifrance, code.travail.gouv.fr, service-public.fr, BOSS, Unédic, France Travail) plutôt que de mémoire, avec une spécialité sur les fins de contrat et les droits au chômage qui en découlent.

## Contenu

| Fichier | Rôle |
|---|---|
| `SKILL.md` | Instructions principales du skill |
| `profil.example.json` | Modèle de profil (statut, entreprise, IDCC, contrat…) à copier en `profil.json` |
| `references/` | Fiches : fin de contrat, chômage, indemnités et solde, cas sensibles, exécution du contrat, onboarding, sources officielles |
| `references/veille.md` | Réformes récentes et leurs dates d'effet |
| `scripts/echeancier.py` | Calcul de dates (délais en jours calendaires, ouvrables ou ouvrés, mois, fériés, Alsace-Moselle, ancienneté). Aucune règle de droit : les durées vérifiées sont passées en argument |
| `scripts/verifier_liens.py` | Contrôle des URL citées dans les fiches |
| `scripts/construire_zip.sh` | Construit le zip à uploader sur claude.ai ou ChatGPT |
| `.claude-plugin/` | Manifestes de plugin et de marketplace pour Claude Code |
| `evals/evals.json` | Cas de test |

## Installation

### Option 1 : demander à votre agent

Avec un agent qui a accès au terminal (Claude Code, Codex, Cursor, Gemini CLI…), copiez-collez :

```
Installe le skill du repo github https://github.com/thomandre/droit-du-travail
```

L'agent clone le dépôt et place le dossier là où il charge ses skills.

### Option 2 : Claude Code (plugin)

Le dépôt est aussi une marketplace de plugins Claude Code. Avec Claude Code 2.1.275 ou plus récent :

```
/plugin install droit-du-travail --marketplace thomandre/droit-du-travail
```

Avec une version plus ancienne :

```
/plugin marketplace add thomandre/droit-du-travail
/plugin install droit-du-travail@droit-du-travail
```

Le skill se charge tout seul dès qu'une question touche au droit du travail. Mise à jour : `/plugin update droit-du-travail@droit-du-travail`.

### Option 3 : copie manuelle du dossier

Le dossier est autonome : le copier suffit.

```sh
git clone https://github.com/thomandre/droit-du-travail.git
# Claude Code
cp -R droit-du-travail ~/.claude/skills/
# Codex
mkdir -p ~/.codex/skills && cp -R droit-du-travail ~/.codex/skills/
```

Vérification : `ls ~/.claude/skills/droit-du-travail/references` (ou `~/.codex/skills/…`) doit lister les fiches.

### Option 4 : claude.ai, Claude Desktop, ChatGPT (upload d'un zip)

Construisez le zip, qui ne contient que les fichiers utiles au skill (pas les evals ni les manifestes) :

```sh
git clone https://github.com/thomandre/droit-du-travail.git
cd droit-du-travail && scripts/construire_zip.sh   # → dist/droit-du-travail.zip
```

- **claude.ai / Claude Desktop** : dans les réglages, section *Capabilities*, activez **Code execution and file creation** (sans cette option l'upload échoue), puis dans *Customize → Skills*, uploadez `dist/droit-du-travail.zip`.
- **ChatGPT** : sur les offres Business, Enterprise, Healthcare et Edu, si l'administrateur de l'espace de travail l'autorise ([aide OpenAI](https://help.openai.com/en/articles/20001066-skills-in-chatgpt)), uploadez le même zip.

Attention aux doublons : si le skill est déjà uploadé sur claude.ai **et** installé dans Claude Code, les deux versions sont chargées. Gardez-en une seule.

### Profil

Le skill répond d'abord et ne pose que les questions qui changent la conclusion. Pour un suivi dans la durée, il propose un entretien plus complet (statut, entreprise, convention collective, contrat) et la conservation du profil :

- **Claude Code** : copiez `profil.example.json` en `profil.json` dans votre dossier de travail et remplissez-le. Le fichier est ignoré par git.
- **claude.ai / ChatGPT** : gardez la fiche profil dans les connaissances d'un projet, dans la mémoire, ou recollez-la en début de conversation.

## Maintenance

- Chaque fiche de `references/` porte en tête sa date de révision et sa durée de validité (3 mois pour le chômage et la veille, 6 à 12 mois pour le reste). Le skill signale lui-même une fiche dont la validité est dépassée. Mettre à jour la ligne `Révision` à chaque relecture, et `metadata.last_updated` dans `SKILL.md`.
- Consigner toute réforme dans `references/veille.md`, puis l'intégrer à la fiche thématique.
- Lancer `python3 scripts/verifier_liens.py` à chaque révision. Légifrance répond 403 aux robots : vérifier ce lien à la main.
- La `description` du frontmatter doit rester sous 1024 caractères (limite de claude.ai).
