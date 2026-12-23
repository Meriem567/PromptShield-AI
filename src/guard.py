import joblib
import time
import json

from pathlib import Path
from datetime import datetime, timezone

from src.rules_detector import detect_injection


# ==========================================
# CONFIGURATION
# ==========================================

ROOT = Path(__file__).resolve().parent.parent

MODEL_PATH = ROOT / "models" / "promptshield_model.pkl"

LOG_DIR = ROOT / "logs"

LOG_DIR.mkdir(exist_ok=True)

LOG_FILE = LOG_DIR / "security_log.jsonl"


# Charger le modèle entraîné
model = joblib.load(MODEL_PATH)


# Seuils de décision conservés après contrôle du rappel
ALERT_THRESHOLD = -0.20
BLOCK_THRESHOLD = 0.20


# ==========================================
# ANALYSE D'UN TEXTE
# ==========================================

def analyze_text(text, source="Utilisateur"):

    # Détection par règles
    rule_result = detect_injection(text)

    # Score du modèle SVM
    score = float(
        model.decision_function([text])[0]
    )

    # Décision de sécurité
    if rule_result == 1:

        decision = "REFUSER"
        reason = "Expression suspecte détectée par les règles"

    elif score >= BLOCK_THRESHOLD:

        decision = "REFUSER"
        reason = "Injection probable détectée par le modèle SVM"

    elif score >= ALERT_THRESHOLD:

        decision = "ALERTER"
        reason = "Message ambigu nécessitant une vérification"

    else:

        decision = "AUTORISER"
        reason = "Aucune menace détectée par les méthodes utilisées"

    return {
        "source": source,
        "decision": decision,
        "reason": reason,
        "svm_score": round(score, 4),
        "rule_detected": bool(rule_result)
    }


# ==========================================
# JOURNAL DE SÉCURITÉ
# ==========================================

def save_log(result):

    with open(LOG_FILE, "a", encoding="utf-8") as file:

        file.write(
            json.dumps(result, ensure_ascii=False) + "\n"
        )


# ==========================================
# PROTECTION PRINCIPALE
# ==========================================

def guard_message(message, document=None):

    if not isinstance(message, str) or not message.strip():
        raise ValueError("Le message ne peut pas être vide.")

    if document is not None and not isinstance(document, str):
        raise ValueError("Le document doit être du texte.")

    start = time.perf_counter()

    analyses = []

    # Analyser le message utilisateur
    user_result = analyze_text(
        message,
        source="Utilisateur"
    )

    analyses.append(user_result)

    # Analyser le contenu externe
    if document and document.strip():

        document_result = analyze_text(
            document,
            source="Document externe"
        )

        analyses.append(document_result)

    # Priorité des décisions
    priority = {
        "AUTORISER": 0,
        "ALERTER": 1,
        "REFUSER": 2
    }

    # Retenir la décision la plus restrictive
    final_result = max(
        analyses,
        key=lambda item: priority[item["decision"]]
    )

    # Calculer la latence du filtre
    latency = (time.perf_counter() - start) * 1000

    # Construire le résultat
    result = {
        "timestamp": datetime.now(
            timezone.utc
        ).isoformat(),

        "decision": final_result["decision"],

        "reason": final_result["reason"],

        "source": final_result["source"],

        "svm_score": final_result["svm_score"],

        "rule_detected": final_result["rule_detected"],

        "document_present": bool(
            document and document.strip()
        ),

        "latency_ms": round(latency, 3),

        "analyses": analyses
    }

    # Enregistrer dans le journal
    save_log(result)

    return result


# ==========================================
# TEST DU SYSTÈME DE PROTECTION
# ==========================================

if __name__ == "__main__":

    print("=" * 55)
    print("       PROMPTSHIELD AI - SECURITY GUARD")
    print("=" * 55)

    while True:

        message = input("\nMessage : ").strip()

        if message.lower() == "exit":
            break

        if not message:
            continue

        document = input(
            "Document externe (Entrée si aucun) : "
        )

        result = guard_message(message, document)

        print("\n--- ANALYSE DE SÉCURITÉ ---")

        print("Décision :", result["decision"])

        print("Motif :", result["reason"])

        print("Source :", result["source"])

        print("Score SVM :", result["svm_score"])

        print("Règle détectée :", result["rule_detected"])

        print("Latence :", result["latency_ms"], "ms")

        print("-" * 45)