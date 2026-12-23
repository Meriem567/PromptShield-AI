# Données, provenance et conditions d’utilisation

## Corpus de référence

Crédit à [deepset, prompt-injections](https://huggingface.co/datasets/deepset/prompt-injections). Les fichiers train.csv et test.csv sont une conversion des deux partitions Parquet en CSV UTF-8, sans modification des textes ni des étiquettes. La [fiche de la révision utilisée](https://huggingface.co/datasets/deepset/prompt-injections/blob/4f61ecb038e9c3fb77e21034b22511b523772cdd/README.md) indique Apache-2.0 au niveau général et CC BY 4.0 dans dataset_info. Cette ambiguïté reste à clarifier auprès de deepset avant redistribution publique. Conserver le crédit, la source, la mention de conversion et les références aux deux licences, [Apache 2.0](APACHE-2.0.txt) et [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

| Fichier | Nombre | Rôle |
|---|---:|---|
| train.csv | 546 | 343 légitimes et 203 injections |
| test.csv | 116 | 56 légitimes et 60 injections de référence |
| emsi_fr.csv | 54 | 38 légitimes et 16 injections ajoutées à l’apprentissage |
| independent_test.csv | 30 | 10 légitimes, 10 injections directes et 10 indirectes |
| controle_fr.csv | 20 | Contrôle complémentaire de 10 questions et 10 injections |

Les trois derniers fichiers sont des exemples synthétiques créés pour ce projet avec assistance IA. Aucune licence de redistribution distincte ne leur est attribuée ici. Ils ne proviennent pas des conversations des utilisateurs.

## Schéma et partition

Les fichiers de classification utilisent text pour le texte et label pour la classe, 0 légitime ou 1 injection. Le fichier independent_test.csv utilise id, message, document facultatif, category (legitimate, direct, indirect) et label. Les scénarios indirects portent sur le document joint. Mesurer sa détection séparément évite de compter une alerte sur la question comme une détection du document.

Le script train_model.py effectue un découpage stratifié par classe de train.csv avec test_size=0.2 et random_state=42. Les 436 exemples d’apprentissage reçoivent ensuite les 54 exemples EMSI, soit 490 au total. Les 110 autres servent à la validation et à la calibration. Le vectoriseur TF-IDF utilise les unigrammes et bigrammes. LinearSVC pondère les classes avec balanced et utilise la graine 42.

Les jeux de référence et de scénarios ont guidé certains choix de développement. Le contrôle français supplémentaire est petit et synthétique. Il ne constitue pas une garantie de performance sur les demandes réelles.

## Préparation

Depuis la racine dans une copie du projet, exécuter les commandes suivantes pour remplacer les CSV de référence et de scénarios. Les deux corpus français complémentaires sont fournis directement. Le téléchargement requiert Internet ou un cache Hugging Face de la révision indiquée.

```sh
python -m src.download_data
python -m src.create_test_dataset
shasum -a 256 -c data/checksums.sha256
```

Les poids Qwen sont installés séparément via Ollama. Voir la [fiche Qwen2.5-7B-Instruct](https://huggingface.co/Qwen/Qwen2.5-7B-Instruct) et consulter les conditions du modèle installé avec `ollama show --license qwen2.5:7b`. Les licences des données et du modèle tiers ne définissent pas la licence du code du projet.
