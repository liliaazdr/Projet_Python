# Capteurs d'entrepôt : températures internes vs météo extérieure

Projet Python (Sujet 2) réalisé par Lilia, Tristan, Nora et Chorouk.

## 1. Ce que fait le programme

Le programme lit `donnees.csv` (311 relevés de température de 8 entrepôts, en °C et en °F),
le nettoie, récupère la température extérieure de chaque site via l'API Open-Meteo,
puis compare l'intérieur à l'extérieur pour savoir quel entrepôt est le mieux isolé.

Il produit trois sorties : un bilan dans la console, `rapport.csv` et `rapport.json`.

## 2. Installation

```bash
git clone https://github.com/liliaazdr/Projet_Python.git
cd Projet_Python
python3 -m venv .venv
source .venv/bin/activate        # Windows : .venv\Scripts\activate
pip install -r requirements.txt
```

## 3. Lancement

```bash
python main.py
```

(Une connexion Internet est nécessaire pour l'API Open-Meteo.)

## 4. Structure du projet

| Fichier | Rôle |
|---|---|
| `main.py` | Point d'entrée : enchaîne les modules et affiche le bilan |
| `traitement/lecture.py` | Lecture, exploration et nettoyage du CSV |
| `traitement/enrichissement.py` | Appels à l'API Open-Meteo (un appel par site) |
| `traitement/analyse.py` | Écarts, groupby, calculs NumPy, classement |
| `traitement/export.py` | Écriture de `rapport.csv` et `rapport.json` |

## 5. Choix de nettoyage

Ordre des tests : champ vide, horodatage, unité, température lisible, conversion F vers C,
plage, doublon. L'ordre compte : les compteurs par motif seraient faux autrement.

- **Fahrenheit** : mesures valides, converties en °C `(F - 32) x 5/9` **avant** le test de plage.
  Sans cela, 12 relevés valides auraient été écartés à tort.
- **Plage** : températures gardées entre -20 et 60 °C.
- **Doublon** : même `(site, horodatage)`, même si la valeur diffère. On garde la première ligne.
- **Virgule décimale** (`21,5`) : lisible, donc convertie en `21.5`.
- **Latitude/longitude vides** : complétées depuis les autres lignes du même site.
- **Texte** : espaces retirés, nom de site en casse homogène.

## 6. Résultats

Rejets du nettoyage :

| Motif | Lignes |
|---|---|
| champ_vide | 4 |
| temperature_illisible | 7 |
| hors_plage | 3 |
| doublon | 10 |
| **Total** | **24 sur 311 (7,7 %)** |

311 lignes lues, 287 retenues.

- **Appels API** : 8 (un par site, grâce à un dictionnaire de cache).
- **Corrélation intérieur/extérieur tous sites** : 0.081
- **Classement des 5 sites les mieux isolés** :

| Site | Nb relevés | Temp. int. moyenne | Écart moyen | Écart-type | Corrélation |
|---|---|---|---|---|---|
| Depot Alpes | 38 | 19.76 | 10.53 | 3.50 | -0.090 |
| Entrepot Est | 43 | 20.49 | 12.65 | 3.32 | -0.027 |
| Entrepot Sud | 36 | 20.88 | 9.19 | 3.09 | 0.027 |
| Depot Atlantique | 38 | 20.67 | 9.45 | 3.40 | 0.041 |
| Entrepot Ouest | 44 | 20.72 | 10.32 | 2.97 | 0.116 |

## 7. Le site le mieux isolé

Le site le mieux isolé est **Depot Alpes**, avec une corrélation de **-0.09**
entre sa température intérieure et la température extérieure et un écart-type de
**3.5** °C. Plus la corrélation est proche de 0, moins l'intérieur dépend de
la météo ; plus l'écart-type est petit, plus la température est stable.

## 8. Répartition du travail

| Membre | Partie |
|---|---|
| Lilia | `lecture.py`, `enrichissement.py`, `main.py` |
| Tristan | `analyse.py` |
| Nora | `export.py` |
| Chorouk | README, tests de l'API et de l'installation |

## 9. Outils

Le projet a été réalisé avec l'aide de Claude (Anthropic), comme le permettent les consignes.
Chaque membre a relu et testé sa partie.