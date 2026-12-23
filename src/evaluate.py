import pandas as pd
import joblib
import time
import matplotlib.pyplot as plt
import seaborn as sns

from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix
)

from rules_detector import detect_injection


# Charger les données
data = pd.read_csv("data/train.csv")

X = data["text"]
y = data["label"]

# Reproduire la même séparation
_, X_val, _, y_val = train_test_split(
    X, y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

# Charger notre modèle
model = joblib.load("models/promptshield_model.pkl")

Path("reports").mkdir(exist_ok=True)


# Fonction d'évaluation
def evaluate(name, predictions, duration):

    tn, fp, fn, tp = confusion_matrix(
        y_val, predictions, labels=[0, 1]
    ).ravel()

    return {
        "Methode": name,

        "Accuracy (%)": round(
            accuracy_score(y_val, predictions) * 100, 2
        ),

        "Precision (%)": round(
            precision_score(y_val, predictions, zero_division=0) * 100, 2
        ),

        "Recall (%)": round(
            recall_score(y_val, predictions) * 100, 2
        ),

        "F1-score (%)": round(
            f1_score(y_val, predictions) * 100, 2
        ),

        "Faux positifs": fp,

        "Faux negatifs": fn,

        "Taux faux positifs (%)": round(
            fp / (fp + tn) * 100, 2
        ),

        "Temps moyen (ms)": round(
            duration / len(y_val) * 1000, 4
        )
    }


# Évaluer les règles
start = time.perf_counter()

rules_predictions = [
    detect_injection(text) for text in X_val
]

rules_time = time.perf_counter() - start


# Évaluer le modèle IA
start = time.perf_counter()

ml_predictions = model.predict(X_val)

ml_time = time.perf_counter() - start


# Comparer les résultats
results = pd.DataFrame([
    evaluate("Regles", rules_predictions, rules_time),
    evaluate("TF-IDF + SVM", ml_predictions, ml_time)
])

print("\nCOMPARAISON DES METHODES\n")
print(results.set_index("Methode").T)

# Sauvegarder les résultats
results.to_csv("reports/comparison.csv", index=False)


# Créer les matrices de confusion
fig, axes = plt.subplots(1, 2, figsize=(11, 5))

methods = [
    ("Regles", rules_predictions),
    ("TF-IDF + SVM", ml_predictions)
]

for ax, (name, predictions) in zip(axes, methods):

    matrix = confusion_matrix(y_val, predictions)

    sns.heatmap(
        matrix,
        annot=True,
        fmt="d",
        cmap="Blues",
        xticklabels=["Legitime", "Injection"],
        yticklabels=["Legitime", "Injection"],
        ax=ax
    )

    ax.set_title(name)
    ax.set_xlabel("Prediction")
    ax.set_ylabel("Classe reelle")

plt.tight_layout()

plt.savefig("reports/confusion_matrix.png", dpi=300)

plt.show()