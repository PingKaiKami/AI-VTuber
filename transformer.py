import nltk
nltk.download('punkt')
nltk.download('stopwords')
from nltk.tokenize import TextTilingTokenizer
import json
from transformers import (
    pipeline, AutoProcessor, AutoModelForSpeechSeq2Seq,
    AutoTokenizer, AutoModelForSequenceClassification, TextClassificationPipeline
)
import csv
import os
import datetime
from collections import defaultdict
import re

def emotion(text):
    emo_model_id = "j-hartmann/emotion-english-distilroberta-base"
    emo_model = AutoModelForSequenceClassification.from_pretrained(emo_model_id, cache_dir="./models/emotion-model")
    tokenizer = AutoTokenizer.from_pretrained(emo_model_id, cache_dir="./models/emotion-model")

    emotion_classifier = TextClassificationPipeline(
        model=emo_model,
        tokenizer=tokenizer,
        return_all_scores=True,
        function_to_apply="softmax"
    )

    # emotion_classifier = pipeline("text-classification", model="j-hartmann/emotion-english-distilroberta-base", return_all_scores=True)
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
        final_scores[label] = 0.7 * current + 0.3 * history_avg

    final_sorted = sorted(final_scores.items(), key=lambda x: x[1], reverse=True)
    return final_sorted[0][0]

def fix_newlines_in_memory(text):
    lines = text.splitlines()
    new_lines = []
    for line in lines:
        new_lines.append(line.rstrip())
        if line.strip() != '':
            new_lines.append('')  # 插入一個空行，組成兩個換行

    text_fixed = '\n'.join(new_lines)
    # 合併多餘的空行
    text_fixed = re.sub(r'\n{3,}', '\n\n', text_fixed)
    return text_fixed

def split_and_emotion_analysis(input_path, output_name, unique_id = None):

    with open(input_path, "r", encoding="utf-8") as f:
        text = f.read()

    fixed_text = fix_newlines_in_memory(text)

    #with open("input_fixed.txt", "w", encoding="utf-8") as f:
    #    f.write(fixed_text)

    ttt = TextTilingTokenizer(w=10, k=10, smoothing_width=1)
    try:
        segments = ttt.tokenize(fixed_text)
    except ValueError as e:
        print(f"Text too short to tokenize: {e}")
        segments = [fixed_text]  # 改成整段文字直接當一段

    output = []
    for i, seg in enumerate(segments, 0):
        emo = emotion(seg)
        output.append({
            "seq": i,
            "sentence": seg,
            "exp": emo
        })

    if unique_id:
        output_json = f"text/{output_name}_{unique_id}.json"
    else:
        output_json = f"output_data/{output_name}.json"

    # 寫入 JSON 檔案
    with open(output_json, 'w', encoding='utf-8') as f:
        json.dump(output, f, ensure_ascii=False, indent=2)
    # print(f"\n已輸出到 {output_json}！")

if __name__ == "__main__":
    split_and_emotion_analysis("input.txt", "split_en_emotion")