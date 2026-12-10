"""Lecture, exploration et nettoyage du fichier des relevés de capteurs."""
import pandas as pd

CHAMPS_OBLIGATOIRES = ["site", "horodatage", "temperature", "unite"]
TEMP_MIN, TEMP_MAX = -20.0, 60.0

# Ordre des motifs = ordre des tests dans nettoyer()
MOTIFS = ["champ_vide", "horodatage_illisible", "unite_invalide",
          "coordonnees_invalides", "temperature_illisible",
          "hors_plage", "doublon"]


def charger(chemin):
    """Lit le CSV entièrement en texte : on garde la main sur les conversions."""
    return pd.read_csv(chemin, dtype=str, keep_default_na=False)


def explorer(df):
    """Forme, colonnes, types, valeurs manquantes, colonnes à convertir."""
    vides = df.apply(lambda col: col.str.strip() == "").sum()
    #Identification des colonnes qui devraient être numériques
    a_convertir = []
    for col in ["latitude", "longitude", "temperature"]:
        if not pd.api.types.is_numeric_dtype(df[col]):
            a_convertir.append(col)
    return {
        "forme": df.shape,
        "colonnes": list(df.columns),
        "types": {c: str(t) for c, t in df.dtypes.items()},
        "manquants": vides.to_dict(),
        "numeriques_mal_typees": a_convertir,
    }


def normaliser(df):
    """Espaces retirés, casse homogène."""
    df = df.copy()
    for col in df.columns:
        df[col] = df[col].str.strip()
    df["site"] = df["site"].str.title()
    df["unite"] = df["unite"].str.upper()
    return df


def completer_coordonnees(df):
    """Latitude/longitude vides : reprises depuis les autres lignes du même site."""
    df = df.copy()

    for col in ["latitude", "longitude"]:
        num = pd.to_numeric(df[col], errors="coerce")

        complete = num.groupby(df["site"]).transform(lambda s: s.fillna(s.mode().iloc[0]) if s.notna().any() else s)
        df[col] = num.where(df[col] != "", complete)

    return df


def nettoyer(df):
def nettoyer(df):
    """Renvoie (DataFrame propre, dict des rejets par motif).

    Ordre des tests (il décide des compteurs) :
    1 champ vide -> 2 horodatage -> 3 unité
    -> coordonnées valides -> 4 température lisible
    -> conversion F->C -> 5 plage -> 6 doublon.
    """
    rejets = {m: 0 for m in MOTIFS}
    df = normaliser(df)

    # 1. champs obligatoires vides
    masque = (df[CHAMPS_OBLIGATOIRES] == "").any(axis=1)
    rejets["champ_vide"] = int(masque.sum())
    df = df[~masque].copy()

    # 2. horodatage illisible
    df["horodatage"] = pd.to_datetime(df["horodatage"], format="%Y-%m-%d %H:%M", errors="coerce")
    masque = df["horodatage"].isna()
    rejets["horodatage_illisible"] = int(masque.sum())
    df = df[~masque].copy()

    # 3. unité autre que C / F
    masque = ~df["unite"].isin(["C", "F"])
    rejets["unite_invalide"] = int(masque.sum())
    df = df[~masque].copy()

    # Compléter les coordonnées manquantes par site
    df = completer_coordonnees(df)

    # Vérification des coordonnées géographiques
    masque = ~(df["latitude"].between(-90, 90) &
               df["longitude"].between(-180, 180))

    rejets["coordonnees_invalides"] = int(masque.sum())
    df = df[~masque].copy()

    rejets["coordonnees_invalides"] = int(masque.sum())
    df = df[~masque].copy()

    # 4. température illisible (la virgule décimale est lisible : "21,5" -> 21.5)
    df["temp_brute"] = pd.to_numeric(df["temperature"].str.replace(",", ".", regex=False), errors="coerce")
    masque = df["temp_brute"].isna()
    rejets["temperature_illisible"] = int(masque.sum())
    df = df[~masque].copy()

    # conversion F -> C AVANT le test de plausibilité
    df["temp"] = df["temp_brute"]
    est_f = df["unite"] == "F"
    df.loc[est_f, "temp"] = ((df.loc[est_f, "temp_brute"] - 32) * 5 / 9).round(2)

    # 5. hors plage
    masque = (df["temp"] < TEMP_MIN) | (df["temp"] > TEMP_MAX)
    rejets["hors_plage"] = int(masque.sum())
    df = df[~masque].copy()

    # 6. doublon : même site + même horodatage, même si la valeur diffère
    masque = df.duplicated(subset=["site", "horodatage"], keep="first")
    rejets["doublon"] = int(masque.sum())
    df = df[~masque].copy()

    df["date"] = df["horodatage"].dt.strftime("%Y-%m-%d")
    df["horodatage"] = df["horodatage"].dt.strftime("%Y-%m-%d %H:%M")
    df = df.drop(columns=["temperature"]).rename(columns={"temp_brute": "temperature_origine"})
    return df.reset_index(drop=True), rejets


if __name__ == "__main__":
    brut = charger("donnees.csv")
    print(explorer(brut))
    propre, rejets = nettoyer(brut)
    print(len(brut), len(propre), rejets)
    assert len(brut) == len(propre) + sum(rejets.values())
    print(propre.head())
