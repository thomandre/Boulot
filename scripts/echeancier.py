#!/usr/bin/env python3
"""Arithmétique de dates pour les échéanciers de droit du travail.

Ce script ne contient AUCUNE règle de droit : les durées (5 jours ouvrables,
15 jours calendaires, 2 mois...) doivent être vérifiées sur les sources
officielles puis passées en argument. Il ne fait que le calcul.

Exemples :
  echeancier.py delai 2026-11-26 15 --unite calendaires --report
  echeancier.py delai 2026-11-26 5 --unite ouvrables
  echeancier.py delai 2026-11-26 2 --unite mois
  echeancier.py anciennete 2019-03-15 2026-12-31
  echeancier.py feries 2026 --alsace-moselle
  echeancier.py compter 2026-11-26 2026-12-10 --unite ouvres

Conventions :
  - Le jour de l'événement (signature, réception...) n'est pas compté :
    le décompte commence le lendemain.
  - ouvrables = lundi à samedi hors jours fériés ;
    ouvres = lundi à vendredi hors jours fériés.
  - mois : même quantième N mois plus tard ; s'il n'existe pas, dernier jour
    du mois.
  - --report : si l'échéance tombe un samedi, un dimanche ou un jour férié,
    elle est reportée au premier jour suivant qui n'est ni l'un ni l'autre.
    Vérifier que la règle de report s'applique au délai concerné.
  - Le lundi de Pentecôte est compté comme férié (il l'est légalement, même
    s'il peut être travaillé au titre de la journée de solidarité).
"""
import argparse
import calendar
from datetime import date, timedelta

JOURS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]


def paques(annee: int) -> date:
    """Dimanche de Pâques (algorithme grégorien anonyme)."""
    a = annee % 19
    b, c = divmod(annee, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    mois, jour = divmod(h + l - 7 * m + 114, 31)
    return date(annee, mois, jour + 1)


def feries(annee: int, alsace_moselle: bool = False) -> dict:
    p = paques(annee)
    j = {
        date(annee, 1, 1): "Jour de l'an",
        p + timedelta(days=1): "Lundi de Pâques",
        date(annee, 5, 1): "Fête du travail",
        date(annee, 5, 8): "Victoire 1945",
        p + timedelta(days=39): "Ascension",
        p + timedelta(days=50): "Lundi de Pentecôte",
        date(annee, 7, 14): "Fête nationale",
        date(annee, 8, 15): "Assomption",
        date(annee, 11, 1): "Toussaint",
        date(annee, 11, 11): "Armistice 1918",
        date(annee, 12, 25): "Noël",
    }
    if alsace_moselle:
        j[p - timedelta(days=2)] = "Vendredi saint (Alsace-Moselle)"
        j[date(annee, 12, 26)] = "Saint-Étienne (Alsace-Moselle)"
    return dict(sorted(j.items()))


def est_ferie(d: date, am: bool) -> bool:
    return d in feries(d.year, am)


def compte(d: date, unite: str, am: bool) -> bool:
    if unite == "calendaires":
        return True
    if est_ferie(d, am):
        return False
    return d.weekday() < (6 if unite == "ouvrables" else 5)


def ajouter_mois(d: date, n: int) -> date:
    m = d.month - 1 + n
    a, m = d.year + m // 12, m % 12 + 1
    return date(a, m, min(d.day, calendar.monthrange(a, m)[1]))


def reporter(d: date, am: bool) -> date:
    while d.weekday() >= 5 or est_ferie(d, am):
        d += timedelta(days=1)
    return d


def fmt(d: date, am: bool) -> str:
    s = f"{d.isoformat()} ({JOURS[d.weekday()]})"
    nom = feries(d.year, am).get(d)
    return s + (f" — férié : {nom}" if nom else "")


def cmd_delai(a):
    am = a.alsace_moselle
    if a.unite == "mois":
        fin = ajouter_mois(a.date, a.n)
    else:
        fin, restant = a.date, a.n
        while restant > 0:
            fin += timedelta(days=1)
            if compte(fin, a.unite, am):
                restant -= 1
    print(f"Point de départ : {fmt(a.date, am)} (non compté)")
    print(f"Délai           : {a.n} {a.unite}")
    print(f"Échéance        : {fmt(fin, am)}")
    if a.report:
        r = reporter(fin, am)
        if r != fin:
            print(f"Après report    : {fmt(r, am)}")
        else:
            print("Après report    : inchangée")
    print(f"Lendemain       : {fmt(fin + timedelta(days=1), am)} (premier jour après l'échéance, avant report)")


def cmd_anciennete(a):
    deb, fin = a.debut, a.fin
    if fin < deb:
        raise SystemExit("La date de fin précède la date de début.")
    ans = fin.year - deb.year
    mois = fin.month - deb.month
    jours = fin.day - deb.day
    if jours < 0:
        mois -= 1
        prec = fin.month - 1 or 12
        annee_prec = fin.year if fin.month > 1 else fin.year - 1
        jours += calendar.monthrange(annee_prec, prec)[1]
    if mois < 0:
        ans -= 1
        mois += 12
    total_mois = ans * 12 + mois
    print(f"Du {deb.isoformat()} au {fin.isoformat()} : {ans} an(s), {mois} mois, {jours} jour(s)")
    print(f"Mois complets   : {total_mois}")
    print(f"Années décimales (mois complets / 12) : {total_mois / 12:.4f}")
    print("Attention : les périodes de suspension non assimilées à du travail effectif "
          "ne sont pas déduites ; les retirer selon les règles vérifiées en ligne.")


def cmd_feries(a):
    for d, nom in feries(a.annee, a.alsace_moselle).items():
        print(f"{d.isoformat()} {JOURS[d.weekday()]:<9} {nom}")


def cmd_compter(a):
    n, d = 0, a.debut
    while d < a.fin:
        d += timedelta(days=1)
        if compte(d, a.unite, a.alsace_moselle):
            n += 1
    print(f"Jours {a.unite} entre {a.debut} (exclu) et {a.fin} (inclus) : {n}")


def main():
    iso = date.fromisoformat
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = p.add_subparsers(dest="cmd", required=True)

    s = sp.add_parser("delai", help="échéance d'un délai")
    s.add_argument("date", type=iso)
    s.add_argument("n", type=int)
    s.add_argument("--unite", choices=["calendaires", "ouvrables", "ouvres", "mois"], required=True)
    s.add_argument("--report", action="store_true", help="reporter si samedi, dimanche ou férié")
    s.set_defaults(f=cmd_delai)

    s = sp.add_parser("anciennete", help="ancienneté entre deux dates")
    s.add_argument("debut", type=iso)
    s.add_argument("fin", type=iso)
    s.set_defaults(f=cmd_anciennete)

    s = sp.add_parser("feries", help="jours fériés d'une année")
    s.add_argument("annee", type=int)
    s.set_defaults(f=cmd_feries)

    s = sp.add_parser("compter", help="nombre de jours entre deux dates")
    s.add_argument("debut", type=iso)
    s.add_argument("fin", type=iso)
    s.add_argument("--unite", choices=["calendaires", "ouvrables", "ouvres"], required=True)
    s.set_defaults(f=cmd_compter)

    for sub in sp.choices.values():
        sub.add_argument("--alsace-moselle", action="store_true", help="ajouter Vendredi saint et 26 décembre")

    a = p.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
