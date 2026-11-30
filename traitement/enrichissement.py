"""Enrichissement : température extérieure quotidienne via Open-Meteo."""
import requests

URL = "https://archive-api.open-meteo.com/v1/archive"


def temperature_exterieure(latitude, longitude, debut, fin):
    """Renvoie {date: température moyenne du jour} ou None si l'API ne donne rien.

    None dans trois cas : erreur réseau, statut différent de 200, réponse vide.
    """
    params = {
        "latitude": round(float(latitude), 2),
        "longitude": round(float(longitude), 2),
        "start_date": debut,
        "end_date": fin,
        "daily": "temperature_2m_mean",
        "timezone": "Europe/Paris",
    }
    try:
        reponse = requests.get(URL, params=params, timeout=5)
    except requests.RequestException:
        return None
    if reponse.status_code != 200:
        return None
    daily = reponse.json().get("daily") or {}
    dates = daily.get("time") or []
    temperatures = daily.get("temperature_2m_mean") or []
    if not dates or len(dates) != len(temperatures):
        return None
    return dict(zip(dates, temperatures))


def enrichir(df):
    """Ajoute la colonne temp_ext. Un seul appel API par site distinct.

    Renvoie (DataFrame enrichi, nombre d'appels API).
    """
    df = df.copy()
    cache = {}  # site -> {date: température} ou None
    appels = 0
    for site, groupe in df.groupby("site"):
        if site in cache:
            continue
        cache[site] = temperature_exterieure(
            groupe["latitude"].iloc[0],
            groupe["longitude"].iloc[0],
            groupe["date"].min(),
            groupe["date"].max(),
        )
        appels += 1
    df["temp_ext"] = [
        (cache[site] or {}).get(date) for site, date in zip(df["site"], df["date"])
    ]
    return df, appels


if __name__ == "__main__":
    test = temperature_exterieure(47.21, -1.55, "2026-03-01", "2026-03-05")
    print(test)
