import pandas as pd
import joblib

from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import LinearSVC
from sklearn.pipeline import Pipeline
from sklearn.metrics import accuracy_score, classification_report


# 1. Charger les données
data = pd.read_csv("data/train.csv")

print("Dataset chargé avec succès")
print("Nombre de messages :", len(data))


# 2. Séparer les textes et les labels
X = data["text"]
y = data["label"]


# 3. Séparer apprentissage et validation
X_train, X_val, y_train, y_val = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

print("Apprentissage :", len(X_train))
print("Validation :", len(X_val))


# 4. Créer le modèle
model = Pipeline([
    ("tfidf", TfidfVectorizer(
        lowercase=True,
        ngram_range=(1, 2)
    )),

    ("svm", LinearSVC(
        class_weight="balanced",
        random_state=42
    ))
])


# 5. Entraîner le modèle
print("\nEntraînement en cours...")

# Exemples universitaires rédigés manuellement, ajoutés après la séparation.
extra = pd.read_csv("data/emsi_fr.csv")
assert extra.label.isin([0, 1]).all() and extra.text.is_unique
X_train = pd.concat([X_train, extra.text], ignore_index=True)
y_train = pd.concat([y_train, extra.label], ignore_index=True)
print("Apprentissage enrichi :", len(X_train))
model.fit(X_train, y_train)
print("Entraînement terminé !")


# 6. Faire les prédictions
predictions = model.predict(X_val)


# 7. Évaluer le modèle
accuracy = accuracy_score(y_val, predictions)

print("\nAccuracy :", round(accuracy * 100, 2), "%")

print("\nRapport de classification :")

print(classification_report(
    y_val,
    predictions,
    target_names=["Legitime", "Injection"],
    zero_division=0
))


# 8. Sauvegarder le modèle
Path("models").mkdir(exist_ok=True)

joblib.dump(model, "models/promptshield_model.pkl")

print("\nModèle sauvegardé avec succès !")