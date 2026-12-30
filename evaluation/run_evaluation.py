
import json
import sys
from pathlib import Path
from collections import defaultdict

from langchain_core.messages import HumanMessage, AIMessage

# Make project root accessible
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.llm import OllamaLLM
from src.semantic_engine import SemanticEngine
from src.emotion_engine import EmotionEngine


EVALUATION_DIR = Path(__file__).resolve().parent

SEMANTIC_DATASET = EVALUATION_DIR / "semantic_dataset.json"
EMOTION_DATASET = EVALUATION_DIR / "emotion_dataset.json"

RESULTS_DIR = EVALUATION_DIR / "results"


def load_dataset(path):

    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def calculate_metrics(actual, predicted):

    labels = sorted(set(actual) | set(predicted))

    total = len(actual)

    correct = sum(
        a == p for a, p in zip(actual, predicted)
    )

    accuracy = correct / total if total else 0.0

    matrix = {
        actual_label: {
            predicted_label: 0
            for predicted_label in labels
        }
        for actual_label in labels
    }

    for a, p in zip(actual, predicted):
        matrix[a][p] += 1

    metrics = {}

    for label in labels:

        true_positive = matrix[label][label]

        false_positive = sum(
            matrix[other][label]
            for other in labels
            if other != label
        )

        false_negative = sum(
            matrix[label][other]
            for other in labels
            if other != label
        )

        precision_denominator = (
            true_positive + false_positive
        )

        recall_denominator = (
            true_positive + false_negative
        )

        precision = (
            true_positive / precision_denominator
            if precision_denominator else 0.0
        )

        recall = (
            true_positive / recall_denominator
            if recall_denominator else 0.0
        )

        f1 = (
            2 * precision * recall / (precision + recall)
            if precision + recall else 0.0
        )

        metrics[label] = {
            "precision": precision,
            "recall": recall,
            "f1": f1,
            "support": sum(matrix[label].values())
        }

    macro_f1 = (
        sum(item["f1"] for item in metrics.values())
        / len(metrics)
        if metrics else 0.0
    )

    return {
        "accuracy": accuracy,
        "macro_f1": macro_f1,
        "class_metrics": metrics,
        "confusion_matrix": matrix,
        "labels": labels
    }


def build_history(history_data):

    messages = []

    for role, content in history_data:

        if role == "human":
            messages.append(
                HumanMessage(content=content)
            )

        elif role == "ai":
            messages.append(
                AIMessage(content=content)
            )

    return messages


def evaluate_semantics(engine):

    dataset = load_dataset(SEMANTIC_DATASET)

    actual_intents = []
    predicted_intents = []

    actual_contexts = []
    predicted_contexts = []

    details = []

    print("\n" + "=" * 60)
    print("SEMANTIC EVALUATION")
    print("=" * 60)

    for index, item in enumerate(dataset, start=1):

        question = item["question"]

        history = build_history(
            item.get("history", [])
        )

        try:

            result = engine.analyze(
                question,
                history
            )

            predicted_intent = result["intent"]
            predicted_context = result["context_type"]

        except Exception as error:

            print(
                f"[ERROR] Semantic case {index}: {error}"
            )

            predicted_intent = "general"
            predicted_context = "standalone"

        expected_intent = item["intent"]
        expected_context = item["context_type"]

        actual_intents.append(expected_intent)
        predicted_intents.append(predicted_intent)

        actual_contexts.append(expected_context)
        predicted_contexts.append(predicted_context)

        passed = (
            expected_intent == predicted_intent
            and expected_context == predicted_context
        )

        details.append({
            "question": question,
            "expected_intent": expected_intent,
            "predicted_intent": predicted_intent,
            "expected_context": expected_context,
            "predicted_context": predicted_context,
            "passed": passed
        })

        status = "PASS" if passed else "FAIL"

        print(
            f"[{status}] {index}/{len(dataset)} "
            f"{question[:65]}"
        )

        if not passed:

            print(
                f"  Expected: {expected_intent}, "
                f"{expected_context}"
            )

            print(
                f"  Predicted: {predicted_intent}, "
                f"{predicted_context}"
            )

    intent_metrics = calculate_metrics(
        actual_intents,
        predicted_intents
    )

    context_metrics = calculate_metrics(
        actual_contexts,
        predicted_contexts
    )

    return {
        "total_cases": len(dataset),
        "intent": intent_metrics,
        "context": context_metrics,
        "details": details
    }


def evaluate_emotions(engine):

    dataset = load_dataset(EMOTION_DATASET)

    actual = []
    predicted = []

    details = []

    print("\n" + "=" * 60)
    print("EMOTIONAL EVALUATION")
    print("=" * 60)

    for index, item in enumerate(dataset, start=1):

        text = item["text"]

        try:

            result = engine.analyze(text)

            predicted_emotion = result["emotion"]

        except Exception as error:

            print(
                f"[ERROR] Emotion case {index}: {error}"
            )

            predicted_emotion = "neutral"

        expected_emotion = item["emotion"]

        actual.append(expected_emotion)
        predicted.append(predicted_emotion)

        passed = expected_emotion == predicted_emotion

        details.append({
            "text": text,
            "expected": expected_emotion,
            "predicted": predicted_emotion,
            "passed": passed
        })

        status = "PASS" if passed else "FAIL"

        print(
            f"[{status}] {index}/{len(dataset)} "
            f"{text[:65]}"
        )

        if not passed:

            print(
                f"  Expected: {expected_emotion}"
            )

            print(
                f"  Predicted: {predicted_emotion}"
            )

    metrics = calculate_metrics(
        actual,
        predicted
    )

    return {
        "total_cases": len(dataset),
        "metrics": metrics,
        "details": details
    }


def print_metrics(title, result):

    print("\n" + "-" * 60)
    print(title)
    print("-" * 60)

    print(
        f"Accuracy: {result['accuracy'] * 100:.2f}%"
    )

    print(
        f"Macro F1: {result['macro_f1']:.4f}"
    )

    print("\nClass-wise metrics:")

    print(
        f"{'Class':<20}"
        f"{'Precision':<12}"
        f"{'Recall':<12}"
        f"{'F1':<12}"
        f"{'Support':<10}"
    )

    for label, values in result["class_metrics"].items():

        print(
            f"{label:<20}"
            f"{values['precision']:<12.3f}"
            f"{values['recall']:<12.3f}"
            f"{values['f1']:<12.3f}"
            f"{values['support']:<10}"
        )

    print("\nConfusion Matrix:")

    labels = result["labels"]

    print(
        f"{'Actual / Predicted':<20}"
        + "".join(
            f"{label[:10]:<12}"
            for label in labels
        )
    )

    for actual_label in labels:

        row = result["confusion_matrix"][actual_label]

        print(
            f"{actual_label:<20}"
            + "".join(
                f"{row[label]:<12}"
                for label in labels
            )
        )


def save_results(semantic_results, emotion_results):

    RESULTS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    output = {
        "semantic": semantic_results,
        "emotion": emotion_results
    }

    output_path = RESULTS_DIR / "evaluation_results.json"

    with open(
        output_path,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            output,
            file,
            indent=4,
            ensure_ascii=False
        )

    print(
        "\nResults saved to:",
        output_path
    )


def main():

    print("=" * 60)
    print("RAG CHATBOT MODEL EVALUATION")
    print("=" * 60)

    print("\nInitializing local Qwen model...")

    llm = OllamaLLM()

    semantic_engine = SemanticEngine(llm)

    emotion_engine = EmotionEngine()

    print("Engines initialized.")

    semantic_results = evaluate_semantics(
        semantic_engine
    )

    emotion_results = evaluate_emotions(
        emotion_engine
    )

    print_metrics(
        "SEMANTIC INTENT METRICS",
        semantic_results["intent"]
    )

    print_metrics(
        "CONVERSATIONAL CONTEXT METRICS",
        semantic_results["context"]
    )

    print_metrics(
        "EMOTIONAL CLASSIFICATION METRICS",
        emotion_results["metrics"]
    )

    save_results(
        semantic_results,
        emotion_results
    )

    print("\nEvaluation completed.")


if __name__ == "__main__":
    main()
