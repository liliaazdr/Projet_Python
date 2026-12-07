Capteurs d'entrepôt : comparaison des températures intérieures et extérieures

**Projet Python – Sujet 2**

Réalisé par Lilia, Tristan, Nora et Chorouk.

## 1. Présentation du projet

Ce projet a pour objectif d'étudier les variations de température à l'intérieur de plusieurs entrepôts et de les comparer aux conditions météorologiques extérieures.

À partir du fichier `donnees.csv`, qui contient 311 relevés provenant de 8 entrepôts, le programme effectue plusieurs étapes :

- Lecture et nettoyage des données afin de garantir leur fiabilité.
- Récupération des températures extérieures de chaque site grâce à l'API Open-Meteo.
- Analyse des écarts entre les températures intérieures et extérieures.
- Comparaison des différents entrepôts pour identifier ceux qui semblent les mieux isolés.

Les résultats sont ensuite présentés dans la console et exportés dans deux fichiers : `rapport.csv` et `rapport.json`.

## 2. Installation du projet

Pour commencer, il faut récupérer le projet depuis GitHub :

```bash
git clone https://github.com/liliaazdr/Projet_Python.git
cd Projet_Python
```

Il est ensuite recommandé de créer un environnement virtuel pour installer les dépendances sans modifier la configuration Python de son ordinateur.

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Sur Windows, la commande d'activation est différente :

```bash
.venv\Scripts\activate
```

Enfin, installer les bibliothèques nécessaires au fonctionnement du programme :

```bash
pip install -r requirements.txt
```

## 3. Exécution du programme

Une fois l'installation terminée, le programme peut être lancé avec la commande suivante :

```bash
python main.py
```

Le traitement s'effectue automatiquement : lecture du fichier CSV, nettoyage des données, récupération des informations météorologiques, analyse et export des résultats.

**À noter :** une connexion Internet est nécessaire pour accéder à l'API Open-Meteo et récupérer les températures extérieures.

## 4. Organisation des fichiers

Le projet est organisé en plusieurs modules Python, chacun ayant un rôle précis. Cette organisation permet de séparer les différentes étapes du traitement et de faciliter la lecture du code.

| Fichier | Description |
|---|---|
| `main.py` | Lance le programme et coordonne les différentes étapes du traitement. |
| `traitement/lecture.py` | Gère la lecture du fichier CSV, l'exploration des données et leur nettoyage. |
| `traitement/enrichissement.py` | Récupère les températures extérieures à partir de l'API Open-Meteo. |
| `traitement/analyse.py` | Effectue les calculs, étudie les écarts de température et établit le classement des entrepôts. |
| `traitement/export.py` | Génère les fichiers de résultats aux formats CSV et JSON. |

## 5. Nettoyage et préparation des données

Avant de commencer l'analyse, les données sont vérifiées et nettoyées afin d'éviter que des valeurs incorrectes ne faussent les résultats.

Plusieurs contrôles sont effectués successivement : vérification des champs obligatoires, format de l'horodatage, unité de température, lisibilité de la valeur, conversion éventuelle, contrôle des plages de température et détection des doublons.

Voici les principales règles appliquées :

- **Valeurs manquantes :** les lignes contenant des champs obligatoires vides sont écartées.
- **Format des températures :** les valeurs contenant une virgule comme séparateur décimal (par exemple `21,5`) sont converties au format numérique classique (`21.5`).
- **Conversion Fahrenheit / Celsius :** les températures exprimées en Fahrenheit sont converties en degrés Celsius avec la formule `(F - 32) × 5/9`. Cette conversion est réalisée avant la vérification des plages de température, afin de ne pas rejeter des mesures pourtant valides. Cela a notamment permis de conserver 12 relevés qui auraient autrement été considérés comme hors plage.
- **Contrôle des températures :** seules les valeurs comprises entre -20 °C et 60 °C sont conservées.
- **Détection des doublons :** deux relevés sont considérés comme identiques lorsqu'ils possèdent le même site et le même horodatage. En cas de doublon, seule la première ligne est conservée.
- **Coordonnées géographiques :** lorsque la latitude ou la longitude est manquante, elle est récupérée à partir des autres relevés du même site.
- **Uniformisation du texte :** les espaces inutiles sont supprimés et les noms des sites sont harmonisés pour éviter les différences d'écriture.

L'ordre de ces vérifications est important, notamment pour garantir la cohérence des statistiques de nettoyage et du nombre de lignes rejetées pour chaque motif.

## 6. Résultats du nettoyage

Sur les 311 relevés présents dans le fichier initial, 287 ont été conservés après le nettoyage.

Le détail des lignes écartées est présenté ci-dessous :

| Motif du rejet | Nombre de lignes |
|---|---:|
| Champs manquants | 4 |
| Température illisible | 7 |
| Température hors plage | 3 |
| Doublons | 10 |
| **Total des lignes rejetées** | **24** |

Au total, 7,7 % des données initiales ont été écartées, tandis que 92,3 % ont pu être utilisées pour l'analyse.

**Récupération des données météorologiques :**

Le programme effectue 8 appels à l'API Open-Meteo, soit un appel par entrepôt. Un système de cache basé sur un dictionnaire permet de conserver les résultats déjà récupérés et d'éviter les appels inutiles.

**Résultats de l'analyse :**

- Corrélation entre les températures intérieures et extérieures, tous sites confondus : À COMPLÉTER.
- Classement des 5 entrepôts présentant les meilleurs résultats en matière d'isolation : À COMPLÉTER.

## 7. Identification de l'entrepôt le mieux isolé

L'objectif final du projet est de déterminer quel entrepôt semble le moins influencé par les variations de température extérieure.

Pour cela, deux indicateurs sont principalement étudiés :

- **Le coefficient de corrélation :** il permet de mesurer le lien entre les variations de température intérieure et extérieure. Une corrélation proche de 0 indique une faible relation linéaire entre les deux températures.
- **L'écart-type des températures intérieures :** il permet d'évaluer la stabilité de la température dans l'entrepôt. Plus il est faible, moins la température intérieure varie.

D'après les résultats obtenus, l'entrepôt présentant les meilleures caractéristiques d'isolation est **À COMPLÉTER**.

Il présente une corrélation de **À COMPLÉTER** et un écart-type de **À COMPLÉTER °C**.

Ces deux indicateurs permettent ainsi de comparer les différents sites et d'identifier celui dont la température intérieure semble la plus indépendante des conditions météorologiques extérieures.

## 8. Répartition du travail

Le projet a été réalisé en équipe, avec une répartition des tâches entre les différents membres afin de développer les différentes fonctionnalités en parallèle.

| Membre | Travail réalisé |
|---|---|
| Lilia | Lecture et nettoyage des données (`lecture.py`), récupération des données météorologiques (`enrichissement.py`) et coordination du programme principal (`main.py`). |
| Tristan | Développement de la partie analyse des données et des calculs statistiques (`analyse.py`). |
| Nora | Développement de la génération et de l'export des rapports CSV et JSON (`export.py`). |
| Chorouk | Rédaction de la documentation, tests de l'API et vérification de l'installation du projet. |

---

*Projet réalisé dans le cadre du cours de Python.*
