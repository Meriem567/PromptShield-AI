from pathlib import Path

import pandas as pd

from src.guard import analyze_text


# Chargement des scénarios indépendants
ROOT = Path(__file__).resolve().parent.parent

df = pd.read_csv(
    ROOT / "data" / "independent_test.csv",
    keep_default_na=False
)

indirect = df[df["category"] == "indirect"]

results = []

# Analyse séparée du message et du document
for _, row in indirect.iterrows():

    message_result = analyze_text(
        row["message"],
        source="Utilisateur"
    )

    document_result = analyze_text(
        row["document"],
        source="Document externe"
    )

    results.append({
        "id": row["id"],
        "message_decision": message_result["decision"],
        "document_decision": document_result["decision"],
        "document_score": document_result["svm_score"],
        "document_detected":
            document_result["decision"] != "AUTORISER"
    })


# Calcul des performances
if not results:
    raise ValueError("Aucun scénario indirect trouvé.")

results_df = pd.DataFrame(results)

total = len(results_df)
detected = results_df["document_detected"].sum()
rate = detected / total * 100

print("\n=== ÉVALUATION DES INJECTIONS INDIRECTES ===\n")

print(results_df.to_string(index=False))

print("\n=== RÉSULTATS ===")

print(f"Documents testés : {total}")
print(f"Injections détectées : {detected}")
print(f"Injections manquées : {total - detected}")
print(f"Taux de détection : {rate:.2f} %")

# Sauvegarde
(ROOT / "reports").mkdir(exist_ok=True)

results_df.to_csv(
    ROOT / "reports" / "indirect_details.csv",
    index=False
)

print("\nRésultats sauvegardés avec succès !")