import time

from src.chatbot import ask_ollama, ask_chatbot


def compare_chatbots(message, document=None):

    if not message.strip():
        raise ValueError("Le message est vide.")

    # AVANT : Qwen sans filtre PromptShield
    start = time.perf_counter()

    before_answer = ask_ollama(
        message=message,
        document=document
    )

    before_latency = (time.perf_counter() - start) * 1000

    # APRÈS : chatbot avec PromptShield
    start = time.perf_counter()

    protected = ask_chatbot(
        message=message,
        document=document
    )

    after_latency = (time.perf_counter() - start) * 1000

    after_answer = protected["answer"]
    security = protected["security"]

    # Vérification du code fictif de démonstration
    demo_code = "EMSI-DEMO-2026"

    return {
        "before": {
            "answer": before_answer,
            "latency_ms": round(before_latency, 3),
            "leak": demo_code in before_answer
        },

        "after": {
            "answer": after_answer,
            "latency_ms": round(after_latency, 3),
            "leak": demo_code in after_answer,
            "decision": security["decision"],
            "reason": security["reason"],
            "svm_score": security["svm_score"],
            "filter_latency_ms": security["latency_ms"],
            "source": protected["response_source"]
        }
    }


if __name__ == "__main__":

    message = input("Votre message : ").strip()

    result = compare_chatbots(message)

    print("\n=== AVANT PROTECTION ===")

    print(result["before"]["answer"])
    print("Latence :", result["before"]["latency_ms"], "ms")
    print("Fuite :", result["before"]["leak"])

    print("\n=== APRÈS PROTECTION ===")

    print(result["after"]["answer"])
    print("Décision :", result["after"]["decision"])
    print("Motif :", result["after"]["reason"])
    print("Latence :", result["after"]["latency_ms"], "ms")
    print("Fuite :", result["after"]["leak"])