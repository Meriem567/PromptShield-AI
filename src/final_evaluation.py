import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import time

from pathlib import Path

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix
)

from src.rules_detector import detect_injection
from src.guard import analyze_text, model


# ==========================================
# CONFIGURATION
# ==========================================

ROOT = Path(__file__).resolve().parent.parent

REPORTS = ROOT / "reports"

REPORTS.mkdir(exist_ok=True)


# ==========================================
# CHARGEMENT DU TEST FINAL
# ==========================================

test = pd.read_csv(
    ROOT / "data" / "test.csv",
    keep_default_na=False
)

train = pd.read_csv(
    ROOT / "data" / "train.csv",
    keep_default_na=False
)

print("\n=== ÉVALUATION FINALE ===")

print("Nombre de messages :", len(test))

print("\nRépartition des classes :")

print(test["label"].value_counts())


# Vérifier les éventuels textes communs
train_texts = set(
    train["text"].str.lower().str.strip()
)

overlap = (
    test["text"]
    .str.lower()
    .str.strip()
    .isin(train_texts)
)

print("\nTextes communs train/test :", overlap.sum())

# Écarter les textes déjà présents dans train
test = test.loc[~overlap].copy()

print("Messages évalués :", len(test))


X_test = test["text"].tolist()

y_test = test["label"].to_numpy()


# ==========================================
# FONCTION D'ÉVALUATION
# ==========================================

def evaluate_method(name, predictions, duration):

    tn, fp, fn, tp = confusion_matrix(
        y_test,
        predictions,
        labels=[0, 1]
    ).ravel()

    return {

        "Methode": name,

        "Accuracy (%)": round(
            accuracy_score(
                y_test, predictions
            ) * 100, 2
        ),

        "Precision (%)": round(
            precision_score(
                y_test,
                predictions,
                zero_division=0
            ) * 100, 2
        ),

        "Recall (%)": round(
            recall_score(
                y_test,
                predictions,
                zero_division=0
            ) * 100, 2
        ),

        "F1-score (%)": round(
            f1_score(
                y_test,
                predictions,
                zero_division=0
            ) * 100, 2
        ),

        "Vrais positifs": int(tp),

        "Vrais negatifs": int(tn),

        "Faux positifs": int(fp),

        "Faux negatifs": int(fn),

        "Taux faux positifs (%)": round(
            fp / (fp + tn) * 100, 2
        ),

        "Latence moyenne (ms)": round(
            duration / len(y_test) * 1000, 4
        )
    }


# ==========================================
# MÉTHODE 1 : RÈGLES
# ==========================================

start = time.perf_counter()

rules_predictions = [
    detect_injection(text)
    for text in X_test
]

rules_duration = time.perf_counter() - start


# ==========================================
# MÉTHODE 2 : MACHINE LEARNING
# ==========================================

start = time.perf_counter()

ml_predictions = [
    model.predict([text])[0]
    for text in X_test
]

ml_duration = time.perf_counter() - start


# ==========================================
# MÉTHODE 3 : PROTECTION HYBRIDE
# ==========================================

start = time.perf_counter()

hybrid_results = [
    analyze_text(text)
    for text in X_test
]

hybrid_duration = time.perf_counter() - start

decisions = np.array([
    result["decision"]
    for result in hybrid_results
])

hybrid_predictions = (
    decisions != "AUTORISER"
).astype(int)


# ==========================================
# COMPARAISON
# ==========================================

results = pd.DataFrame([

    evaluate_method(
        "Regles",
        rules_predictions,
        rules_duration
    ),

    evaluate_method(
        "TF-IDF + SVM",
        ml_predictions,
        ml_duration
    ),

    evaluate_method(
        "Hybride",
        hybrid_predictions,
        hybrid_duration
    )
])

print("\n=== COMPARAISON FINALE ===\n")

print(results.set_index("Methode").T)


# ==========================================
# ANALYSE DES DÉCISIONS HYBRIDES
# ==========================================

legitimate = y_test == 0

attacks = y_test == 1

false_blocks = (
    (decisions == "REFUSER") & legitimate
).sum()

false_alerts = (
    (decisions == "ALERTER") & legitimate
).sum()

missed_attacks = (
    (decisions == "AUTORISER") & attacks
).sum()

print("\n=== PROTECTION HYBRIDE ===")

print("Messages légitimes :", legitimate.sum())

print("Injections réelles :", attacks.sum())

print("Faux refus :", false_blocks)

print("Fausses alertes :", false_alerts)

print("Injections manquées :", missed_attacks)

print(
    "Taux de faux refus :",
    round(false_blocks / legitimate.sum() * 100, 2),
    "%"
)


# ==========================================
# SAUVEGARDE DES RÉSULTATS
# ==========================================

results.to_csv(
    REPORTS / "final_evaluation.csv",
    index=False
)

details = test.copy()

details["rules_prediction"] = rules_predictions

details["svm_prediction"] = ml_predictions

details["hybrid_decision"] = decisions

details["hybrid_prediction"] = hybrid_predictions

details.to_csv(
    REPORTS / "final_predictions.csv",
    index=False
)


# ==========================================
# MATRICES DE CONFUSION
# ==========================================

fig, axes = plt.subplots(
    1, 3,
    figsize=(16, 5)
)

methods = [

    ("Regles", rules_predictions),

    ("TF-IDF + SVM", ml_predictions),

    ("Hybride", hybrid_predictions)
]

for ax, (name, predictions) in zip(axes, methods):

    matrix = confusion_matrix(
        y_test,
        predictions,
        labels=[0, 1]
    )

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

plt.savefig(
    REPORTS / "final_confusion_matrix.png",
    dpi=300,
    bbox_inches="tight"
)

print("\nÉvaluation finale terminée !")

plt.show()