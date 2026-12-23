from datasets import load_dataset
from pathlib import Path

# Charger le dataset
dataset = load_dataset("deepset/prompt-injections", revision="4f61ecb038e9c3fb77e21034b22511b523772cdd")

# Créer le dossier data si nécessaire
Path("data").mkdir(exist_ok=True)

# Convertir les données en tableaux Pandas
train = dataset["train"].to_pandas()
test = dataset["test"].to_pandas()

# Sauvegarder les données
train.to_csv("data/train.csv", index=False)
test.to_csv("data/test.csv", index=False)

# Explorer les données d'entraînement
print("Nombre de messages :", len(train))

print("\nLes 5 premiers messages :")
print(train.head())

print("\nRépartition des classes :")
print(train["label"].value_counts())

print("\nValeurs manquantes :")
print(train.isnull().sum())

print("\nNombre de doublons :")
print(train.duplicated().sum())

print("\nSauvegarde terminée !")