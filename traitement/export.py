"""Export : écriture de rapport.csv et rapport.json."""
import json
import math

import numpy as np
import pandas as pd


# index=False : on n'ajoute pas de colonne de numeros (0, 1, 2...) dans le CSV
def ecrire_csv(df, chemin="rapport.csv"):
    """Écrit le tableau dans un CSV, sans colonne d'index. Renvoie le chemin."""
    df.to_csv(chemin, index=False, encoding="utf-8")
    return chemin


# Le JSON refuse les nombres NumPy et les valeurs vides (NaN) : on les convertit avant d'ecrire
def _convertir(valeur):
    """Rend une valeur compatible JSON : types NumPy convertis, NaN remplacé par None."""
    if isinstance(valeur, dict):
        return {str(cle): _convertir(v) for cle, v in valeur.items()}
    if isinstance(valeur, (list, tuple)):
        return [_convertir(v) for v in valeur]
    if isinstance(valeur, np.integer):
        return int(valeur)
    if isinstance(valeur, (np.floating, float)):
        valeur = float(valeur)
        return None if math.isnan(valeur) else valeur
    if isinstance(valeur, np.ndarray):
        return _convertir(valeur.tolist())
    if isinstance(valeur, pd.Timestamp):
        return valeur.isoformat()
    return valeur


# ensure_ascii=False garde les accents lisibles, indent=2 rend le fichier facile a lire
def ecrire_json(donnees, chemin="rapport.json"):
    """Écrit un dictionnaire dans un fichier JSON lisible (accents conservés)."""
    with open(chemin, "w", encoding="utf-8") as fichier:
        json.dump(_convertir(donnees), fichier, ensure_ascii=False, indent=2, allow_nan=False)
    return chemin


if __name__ == "__main__":
    tableau = pd.DataFrame({"site": ["Entrepot Ouest", "Entrepot Sud"], "temp": [22.1, np.float64(19.5)]})
    print(ecrire_csv(tableau, "test_rapport.csv"))
    print(ecrire_json({"source": "test.csv", "total": np.int64(2), "moyenne": np.float64(20.8),
                       "manquant": float("nan"), "accents": "température"}, "test_rapport.json"))
    print(open("test_rapport.csv", encoding="utf-8").read())
    print(open("test_rapport.json", encoding="utf-8").read())
    print("Pensez à supprimer test_rapport.csv et test_rapport.json avant le commit.")
