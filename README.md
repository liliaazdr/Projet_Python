# Capteurs d'entrepôt : températures internes vs météo extérieure

Projet Python (Sujet 2) réalisé par Lilia, Tristan, Nora et Chorouk.

## 1. Ce que fait le programme

Le programme lit `donnees.csv` (311 relevés de température de 8 entrepôts, en °C et en °F), le nettoie, récupère la température extérieure de chaque site via l'API Open-Meteo, puis compare l'intérieur à l'extérieur pour estimer quel entrepôt est le mieux isolé.

Il produit trois sorties : un bilan dans la console, `rapport.csv` et `rapport.json`.

## 2. Installation

```bash
git clone https://github.com/liliaazdr/Projet_Python.git
cd Projet_Python
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Sur Windows, pour créer et activer l'environnement virtuel depuis l'invite de commandes :

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## 3. Lancement

```bash
python main.py
```

Une connexion Internet est nécessaire pour récupérer les températures extérieures via l'API Open-Meteo.

## 4. Structure du projet

| Fichier | Rôle |
|---|---|
| `main.py` | Point d'entrée : enchaîne les modules et affiche le bilan |
| `traitement/lecture.py` | Lecture, exploration et nettoyage du CSV |
| `traitement/enrichissement.py` | Appels à l'API Open-Meteo (un appel par site) |
| `traitement/analyse.py` | Écarts, groupby, calculs NumPy, classement |
| `traitement/export.py` | Écriture de `rapport.csv` et `rapport.json` |

## 5. Choix de nettoyage

Ordre des tests : champ vide, horodatage, unité, coordonnées géographiques, température lisible, conversion F vers C, plage, doublon. L'ordre des tests est important pour compter chaque rejet dans le bon motif.

- **Fahrenheit** : mesures valides, converties en °C avec la formule `(F - 32) x 5/9` avant le test de plage.
- **Plage** : températures gardées entre -20 et 60 °C.
- **Doublon** : même site et même horodatage, même si la valeur diffère. On garde la première ligne valide.
- **Virgule décimale** (`21,5`) : lisible, donc convertie en `21.5`.
- **Latitude/longitude vides** : complétées depuis les autres lignes du même site, car les entrepôts ont une localisation fixe.
- **Coordonnées invalides** : vérification de la latitude entre -90 et 90 et de la longitude entre -180 et 180.
- **Texte** : espaces retirés, nom de site en casse homogène et unité en majuscule.

## 6. Résultats

Rejets du nettoyage :

| Motif | Lignes |
|---|---:|
| champ_vide | 4 |
| horodatage_illisible | 0 |
| unite_invalide | 0 |
| coordonnees_invalides | 0 |
| temperature_illisible | 7 |
| hors_plage | 3 |
| doublon | 10 |
| **Total** | **24 sur 311 (7,7 %)** |

311 lignes lues, 287 retenues.

Nous associons chaque relevé à la température extérieure moyenne du même site et du même jour. Nous utilisons ensuite deux groupby pour calculer les statistiques par site et par jour, ainsi que NumPy pour calculer les écarts-types et les corrélations.

- **Appels API** : 8 (un par site, grâce à un dictionnaire de cache).
- **Corrélation intérieur/extérieur tous sites** : 0.085.
- **Classement des 5 sites les mieux isolés** :

| Site | Nb relevés | Temp. int. moyenne (°C) | Écart moyen (°C) | Écart-type (°C) | Corrélation |
|---|---:|---:|---:|---:|---:|
| Entrepot Est | 43 | 20.49 | 12.69 | 3.32 | -0.001 |
| Entrepot Sud | 36 | 20.88 | 9.19 | 3.09 | 0.027 |
| Depot Atlantique | 38 | 20.67 | 9.45 | 3.40 | 0.041 |
| Depot Alpes | 38 | 19.76 | 10.53 | 3.50 | -0.090 |
| Entrepot Ouest | 44 | 20.72 | 10.32 | 2.97 | 0.116 |

## 7. Le site le mieux isolé

D'après nos calculs, le site estimé le mieux isolé est **Entrepot Est**, avec une corrélation de **-0.001** entre sa température intérieure et la température extérieure, et un écart-type de **3.32 °C**.

Pour notre classement, nous utilisons la valeur absolue de la corrélation. Plus elle est proche de 0, moins la température intérieure est liée à la température extérieure de manière linéaire. En cas d'égalité, on privilégie le site ayant le plus petit écart-type, car sa température est plus stable.

L'Entrepot Est arrive donc en première position avec notre méthode de classement.

Cependant, le chauffage et la climatisation peuvent aussi avoir une influence sur les températures intérieures. Notre classement reste donc une estimation de l'isolation.

## 8. Travail de groupe et répartition des commits

Le projet a été réalisé en groupe. Une fois les différentes parties terminées, nous avons effectué quelques modifications pour améliorer le programme et vérifier qu'il répondait bien à toutes les consignes.

Lors de cette phase finale, certains membres du groupe, notamment Nora et Tristan, ont rencontré des problèmes techniques avec GitHub. Ils pouvaient modifier le code, mais ne parvenaient pas à enregistrer leurs modifications ni à effectuer leurs commits.

C'est pourquoi Lilia a effectué la majorité des derniers commits afin de centraliser les corrections et de finaliser le projet. Le nombre de commits sur GitHub n'est donc pas entièrement représentatif de la répartition du travail au sein du groupe.

Nous avons également utilisé l'intelligence artificielle comme outil d'aide à la correction et à la vérification de notre code lors de la finalisation du projet.
