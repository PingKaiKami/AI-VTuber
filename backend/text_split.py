import json
import re
from transformers import pipeline
import csv
import os
import datetime
from collections import defaultdict


def emotion(text):
    emotion_classifier = pipeline("text-classification", model="j-hartmann/emotion-english-distilroberta-base", return_all_scores=True)
    emotions = emotion_classifier(text)[0]
    emotions_sorted = sorted(emotions, key=lambda x: x["score"], reverse=True)

    all_labels = sorted([emo["label"] for emo in emotions_sorted])

    csv_file = "history.csv"
    row = {"timestamp": datetime.datetime.now().isoformat()}
    for emo in emotions_sorted:
        row[emo["label"]] = emo["score"]
    for label in all_labels:
        if label not in row:
            row[label] = 0.0

    file_exists = os.path.isfile(csv_file)
    with open(csv_file, mode="a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["timestamp"] + all_labels)
        if not file_exists:
            writer.writeheader()
        writer.writerow(row)

    history = []
    with open(csv_file, newline="", encoding="utf-8") as f:
        reader = list(csv.DictReader(f))
        recent = reader[-3:]
        for row in recent:
            history.append({k: float(v) for k, v in row.items() if k != "timestamp"})

    avg_scores = defaultdict(float)
    for row in history:
        for k, v in row.items():
            avg_scores[k] += v
    for k in avg_scores:
        avg_scores[k] /= len(history)

    final_scores = {}
    for label in all_labels:
        current = next((e["score"] for e in emotions_sorted if e["label"] == label), 0.0)
        history_avg = avg_scores.get(label, 0.0)
        final_scores[label] = 0.6 * current + 0.4 * history_avg

    """print("\n當前情緒機率：")
    for emo in emotions_sorted:
        print(f"  {emo['label']}: {emo['score']:.2f}")"""

    #print("\n綜合歷史權重判斷：")
    final_sorted = sorted(final_scores.items(), key=lambda x: x[1], reverse=True)
    #for label, score in final_sorted:
    #    print(f"  {label}: {score:.2f}")

    return final_sorted[0][0]

def text_split(filepath, output_name):
    with open(filepath, encoding="utf-8") as f:
        text = f.read()

    results = []
    sentences = [s for s in re.split(r'(?<=[。！？!?])\s*', text.strip()) if s]

    for i, s in enumerate(sentences, 0):
        print(f"{i:>2}. {s}")
        score = emotion(s)
        results.append({"seq": i, "sentence": s, "exp": score})

    with open(f"./output_data/{output_name}.json", "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
