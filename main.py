"""Point d'entrée : enchaîne les modules et affiche le bilan."""
from pathlib import Path

from traitement import analyse, enrichissement, export, lecture

DOSSIER = Path(__file__).parent
FICHIER = "donnees.csv"


def main():
    # 1. Lecture et exploration
    brut = lecture.charger(DOSSIER / FICHIER)
    exploration = lecture.explorer(brut)
    print("=== EXPLORATION ===")
    print("Forme :", exploration["forme"])
    print("Colonnes :", exploration["colonnes"])
    print("Types :", exploration["types"])
    print("Valeurs manquantes :", exploration["manquants"])
    print("Colonnes à convertir en numérique :", exploration["numeriques_mal_typees"])

    # 2. Nettoyage
    propre, rejets = lecture.nettoyer(brut)
    lues, retenues = len(brut), len(propre)
    total_rejets = sum(rejets.values())
    taux = round(100 * total_rejets / lues, 1) if lues > 0 else 0
    print("\n=== NETTOYAGE ===")
    print("Lignes lues     :", lues)
    print("Lignes retenues :", retenues)
    print("Rejets par motif:")
    for motif, nombre in rejets.items():
        print(f"  - {motif}: {nombre}")
    print(f"Taux de rejet   : {taux} %")

    # 3. Enrichissement (API)
    enrichi, appels = enrichissement.enrichir(propre)
    manquantes = int(enrichi["temp_ext"].isna().sum())
    print("\n=== API OPEN-METEO ===")
    print("Appels API :", appels)
    if manquantes:
        print(f"Attention : {manquantes} relevés sans température extérieure (API indisponible ?)")

    # 4. Analyse
    enrichi = analyse.ajouter_ecart(enrichi)
    stats = analyse.stats_par_site(enrichi)
    par_jour = analyse.stats_par_jour(enrichi)
    top5 = analyse.classement_top5(stats)
    meilleur = analyse.site_mieux_isole(stats)
    corr_globale = analyse.correlation_globale(enrichi)
    print("\n=== ANALYSE ===")
    print("Statistiques par site :")
    print(stats.to_string())
    print("\nCorrélation intérieur/extérieur (tous sites) :", corr_globale)
    print("\nTop 5 des sites les mieux isolés (corrélation la plus proche de zéro) :")
    print(top5.to_string())
    if meilleur:
        print(f"\nSite le mieux isolé : {meilleur['site']} "
              f"(corrélation {meilleur['correlation']}, écart-type {meilleur['ecart_type']} °C)")
    else:
        print("\nSite le mieux isolé : impossible à déterminer (pas de température extérieure)")

    # 5. Sorties
    colonnes = ["site", "latitude", "longitude", "horodatage",
                "temperature_origine", "unite", "temp",
                "date", "temp_ext", "ecart"]

    tableau = enrichi[colonnes].rename(columns={
        "temperature_origine": "temperature",
        "temp": "temperature_celsius",
        "temp_ext": "temperature_exterieure"
    })

    export.ecrire_csv(tableau, DOSSIER / "rapport.csv")

    rapport = {
        "source": FICHIER,
        "lignes_lues": lues,
        "lignes_retenues": retenues,
        "rejets": rejets,
        "appels_api": appels,
        "resultats": {
            "taux_rejet_pct": taux,
            "correlation_globale": corr_globale,
            "ecart_moyen_par_site": stats["ecart_moyen"].to_dict(),
            "ecart_type_par_site": analyse.ecart_type_par_site(enrichi),
            "correlation_par_site": analyse.correlation_par_site(enrichi),
            "nb_jours_couverts": int(len(par_jour)),
            "classement_top5": top5.reset_index().to_dict(orient="records"),
            "site_le_mieux_isole": meilleur,
        },
    }

    export.ecrire_json(rapport, DOSSIER / "rapport.json")
    print("\nFichiers écrits : rapport.csv, rapport.json")


if __name__ == "__main__":
    main()
