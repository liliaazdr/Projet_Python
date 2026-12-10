"""Analyse : écart intérieur/extérieur, statistiques par site, classement."""
import numpy as np
import pandas as pd


# ecart = interieur - exterieur : positif si l'entrepot est plus chaud que dehors
def ajouter_ecart(df):
    """Ajoute la colonne 'ecart' = température intérieure - température extérieure."""
    df = df.copy()
    df["temp_ext"] = pd.to_numeric(df["temp_ext"], errors="coerce")
    df["ecart"] = (df["temp"] - df["temp_ext"]).round(2)
    return df


def ecart_type_par_site(df):
    """Écart-type (NumPy) de la température intérieure de chaque site."""
    return {site: round(float(np.std(g["temp"].to_numpy())), 2)
            for site, g in df.groupby("site")}


# np.corrcoef renvoie une matrice 2x2 : la correlation est a l'element [0, 1]
def correlation_par_site(df):
    """Corrélation (np.corrcoef) entre température intérieure et extérieure, par site.

    Les relevés sans température extérieure sont ignorés. Un site avec moins de
    3 relevés exploitables, ou dont une série est constante, est laissé de côté.
    """
    exploitable = df.dropna(subset=["temp_ext"])
    resultat = {}
    for site, g in exploitable.groupby("site"):
        interieur = g["temp"].to_numpy()
        exterieur = g["temp_ext"].to_numpy()
        if len(g) < 3 or np.std(interieur) == 0 or np.std(exterieur) == 0:
            continue
        resultat[site] = round(float(np.corrcoef(interieur, exterieur)[0, 1]), 3)
    return resultat


def correlation_globale(df):
    """Corrélation intérieur/extérieur sur tous les relevés, ou None."""
    exploitable = df.dropna(subset=["temp_ext"])
    if len(exploitable) < 3:
        return None
    if np.std(exploitable["temp"]) == 0 or np.std(exploitable["temp_ext"]) == 0:
        return None
    return round(float(np.corrcoef(exploitable["temp"], exploitable["temp_ext"])[0, 1]), 3)


# groupby + agg : plusieurs statistiques calculees d'un coup pour chaque site
def stats_par_site(df):
    """Premier groupby : plusieurs statistiques par site (agg).

    Colonnes : nb_releves, temp_int_moyenne, ecart_moyen, ecart_type, correlation.
    """
    stats = df.groupby("site").agg(
        nb_releves=("temp", "count"),
        temp_int_moyenne=("temp", "mean"),
        ecart_moyen=("ecart", "mean"),
        ecart_type=("temp", lambda s: float(np.std(s.to_numpy()))),
    ).round(2)
    stats["correlation"] = pd.Series(correlation_par_site(df), dtype=float)
    return stats


def stats_par_jour(df):
    """Deuxième groupby : moyennes intérieure et extérieure par jour."""
    return df.groupby("date").agg(
        temp_int_moyenne=("temp", "mean"),
        temp_ext_moyenne=("temp_ext", "mean"),
        ecart_moyen=("ecart", "mean"),
    ).round(2)


# Plus la correlation est proche de 0, moins l'interieur suit lineairement la meteo
def classement_top5(stats):
    """Les 5 sites classés selon la corrélation la plus proche de zéro.

    En cas d'égalité, l'écart-type le plus petit (température la plus stable).
    """
    classement = stats.dropna(subset=["correlation"]).copy()
    classement["correlation_absolue"] = classement["correlation"].abs()
    classement = classement.sort_values(["correlation_absolue", "ecart_type"])
    return classement.head(5)


# Le site mieux isole est le premier du classement ; on renvoie aussi ses chiffres pour le README
def site_mieux_isole(stats):
    """Le site estimé le mieux isolé, avec les chiffres qui le justifient, ou None."""
    top = classement_top5(stats)
    if top.empty:
        return None
    meilleur = top.iloc[0]
    return {
        "site": str(top.index[0]),
        "correlation": float(meilleur["correlation"]),
        "ecart_type": float(meilleur["ecart_type"]),
        "ecart_moyen": float(meilleur["ecart_moyen"]),
    }


if __name__ == "__main__":
    # Petit test avec des données fabriquées : le site B suit la météo, le site A non.
    test = pd.DataFrame({
        "site": ["A"] * 4 + ["B"] * 4,
        "date": ["2026-03-01", "2026-03-02", "2026-03-03", "2026-03-04"] * 2,
        "temp": [20.0, 20.1, 19.9, 20.0, 12.0, 15.0, 18.0, 21.0],
        "temp_ext": [5.0, 9.0, 12.0, 15.0, 5.0, 9.0, 12.0, 15.0],
    })
    test = ajouter_ecart(test)
    stats = stats_par_site(test)
    print(stats)
    print(stats_par_jour(test))
    print(classement_top5(stats))
