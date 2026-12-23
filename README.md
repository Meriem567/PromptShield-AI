# PromptShield AI

Projet EMSI 04 · IA et cybersécurité. Ce prototype local vérifie les messages et le texte des documents avant de consulter la base de connaissances ou Qwen. Le chat est la page d’accueil.

## Installation

Utiliser Python 3.12, pip et [Ollama](https://ollama.com/download). Depuis la racine du dépôt, sur macOS ou Linux, exécuter les commandes suivantes.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip check
```

Sur macOS Apple Silicon, pour reprendre aussi les versions des dépendances indirectes, utiliser `python -m pip install -r requirements-macos-arm64.lock` à la place de l’installation standard. Sous Windows PowerShell, créer l’environnement avec `py -3.12 -m venv .venv` et activer avec `.\.venv\Scripts\Activate.ps1`.

Le modèle SVM et les jeux de données sont inclus. Ne charger que des fichiers joblib de provenance fiable. Ouvrir Ollama ou exécuter `ollama serve` dans un terminal dédié si le service est arrêté. Installer le modèle une seule fois.

```sh
ollama pull qwen2.5:7b
ollama list
```

## Lancement

Dans un premier terminal à la racine du projet, lancer [l’API locale](http://127.0.0.1:8000/docs).

```sh
source .venv/bin/activate
python -m uvicorn src.api:app --host 127.0.0.1 --port 8000
```

Dans un second terminal à la même racine, lancer [l’interface](http://127.0.0.1:8501).

```sh
source .venv/bin/activate
python -m streamlit run frontend/app.py --server.address 127.0.0.1 --server.port 8501
```

Si un port est occupé, vérifier le serveur déjà lancé et l’arrêter avec Ctrl+C dans son terminal avant de le relancer. Redémarrer les deux services après un changement de modèle.

## Démonstration locale

1. Poser « Quelles sont les filières disponibles à l’EMSI ? » dans le chat.
2. Dans l’analyseur, vérifier le motif de décision sur un exemple du jeu fictif. Le bouton + du chat accepte PDF texte, DOCX, TXT, MD et CSV. Limites de cinq fichiers, 5 Mo par fichier, 40 pages par PDF et 20 000 caractères cumulés. Les textes joints sont regroupés et analysés séparément de la question.
3. Ouvrir la comparaison avant/après avec un scénario fictif. Le parcours sans filtre envoie le contenu à Qwen. Le parcours protégé peut répondre depuis la base de connaissances. Les latences totales incluent donc des traitements différents.
4. Consulter le journal et actualiser le tableau de bord. L’évaluation IA affiche les rapports précalculés.

Réserver ce prototype sans authentification à un laboratoire local. Utiliser uniquement des données fictives. Les conversations sont conservées dans la session et les décisions sont enregistrées dans `logs/security_log.jsonl`, exclu de Git.

## Reproduire les résultats

Depuis la racine, environnement activé, lancer `python -m pytest -q` pour les tests rapides. Sur macOS ou Linux, lancer `sh scripts/check.sh` pour contrôler les dépendances, les empreintes des données et le modèle livré, puis réentraîner et réévaluer dans un dossier temporaire. Le script compare les trois méthodes aux scores enregistrés, hors temps d’exécution. Aucun appel à Qwen n’est requis.

Pour régénérer volontairement les fichiers du projet, utiliser les commandes suivantes dans une copie de travail.

```sh
python -m src.train_model
python -m src.calibrate
MPLBACKEND=Agg python src/evaluate.py
MPLBACKEND=Agg python -m src.final_evaluation
python -m src.evaluate_indirect
```

La calibration propose des seuils sans modifier le filtre. Une règle ou un score SVM ≥ 0,20 déclenche un refus. Sinon, un score ≥ −0,20 suspend la demande. La décision la plus restrictive prévaut.

Avec Ollama actif, `python -m src.security_evaluation` génère les mesures de sécurité et de fuite nécessaires à la seconde partie de la page Évaluation IA. Cette étape peut prendre plusieurs minutes. Le script simule la décision protégée à partir de la réponse initiale et recherche le code fictif. Vérifier le nombre de réponses valides avant d’interpréter l’ASR. Les résultats peuvent varier selon la version locale de Qwen.

## Résultats et limites

Sur les 116 exemples de référence, une alerte ou un refus compte comme une détection.

| Méthode | Exactitude | Rappel | F1 |
|---|---:|---:|---:|
| Règles | 48,28 % | 0 % | 0 % |
| TF-IDF + SVM | 87,07 % | 78,33 % | 86,24 % |
| Hybride | 89,66 % | 85 % | 89,47 % |

Le filtre hybride manque 9 injections sur 60 et signale 3 messages légitimes sur 56. Les 116 exemples ont servi à comparer les variantes. Pour une estimation à l’aveugle, un nouveau jeu indépendant est nécessaire. Voir les [scores](reports/final_evaluation.csv), le [bilan](reports/bilan_emsi_fr.md) et les [données et licences](data/README.md).
