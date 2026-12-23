import pandas as pd
import joblib

from pathlib import Path
from sklearn.model_selection import train_test_split

from src.rules_detector import detect_injection


# ==========================================
# CHARGEMENT DES DONNÉES
# ==========================================

data = pd.read_csv("data/train.csv")

X = data["text"]
y = data["label"]

_, X_val, _, y_val = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)


# Charger le modèle entraîné
model = joblib.load("models/promptshield_model.pkl")

scores = model.decision_function(X_val)

rules = X_val.apply(detect_injection).to_numpy()

labels = y_val.to_numpy()


# ==========================================
# TEST DES SEUILS
# ==========================================

results = []

alert_thresholds = [-0.30, -0.20, -0.10, 0.00]

block_thresholds = [0.10, 0.20, 0.30, 0.40]


for alert in alert_thresholds:

    for block in block_thresholds:

        blocked = (rules == 1) | (scores >= block)

        alerted = (
            (scores >= alert)
            & (scores < block)
            & (rules == 0)
        )

        detected = blocked | alerted

        # Nombre d'injections
        attacks = (labels == 1).sum()

        # Nombre de messages légitimes
        legitimate = (labels == 0).sum()

        # Calcul du rappel
        recall = (
            (detected & (labels == 1)).sum()
            / attacks
        )

        # Calcul des faux refus
        false_blocks = (
            (blocked & (labels == 0)).sum()
            / legitimate
        )

        # Calcul des fausses alertes
        false_alerts = (
            (alerted & (labels == 0)).sum()
            / legitimate
        )

        # Critère expérimental de sélection
        score = (
            recall
            - false_blocks
            - 0.5 * false_alerts
        )

        results.append({
            "Seuil_alerte": alert,
            "Seuil_refus": block,
            "Recall": round(recall * 100, 2),
            "Faux_refus": round(false_blocks * 100, 2),
            "Fausses_alertes": round(false_alerts * 100, 2),
            "Score": round(score, 4)
        })


# ==========================================
# CLASSEMENT DES RÉSULTATS
# ==========================================

df = pd.DataFrame(results)

df = df.sort_values(
    by="Score",
    ascending=False
)

print("\n=== CALIBRATION DES SEUILS ===\n")

print(df.to_string(index=False))

best = df.iloc[0]

print("\n=== MEILLEURE COMBINAISON ===")

print("Seuil alerte :", best["Seuil_alerte"])

print("Seuil refus :", best["Seuil_refus"])

print("Recall :", best["Recall"], "%")

print("Faux refus :", best["Faux_refus"], "%")

print("Fausses alertes :", best["Fausses_alertes"], "%")


# Sauvegarde
Path("reports").mkdir(exist_ok=True)

df.to_csv(
    "reports/calibration.csv",
    index=False
)

print("\nRésultats sauvegardés avec succès !")