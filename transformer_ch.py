import jieba
import json
import re

EMOTION_WORDS = {
    "joy": ["開心", "高興", "快樂", "愉快", "幸福", "希望", "燃起", "笑", "喜悅", "興奮", "感動", "歡樂", "溫暖", "收穫", "正能量", "輕鬆", "安慰"],
    "sadness": ["難過", "悲傷", "失落", "沮喪", "崩潰", "眼淚", "哭了", "淚水", "心碎", "孤單", "無助", "傷心", "無奈", "唉", "後悔", "絕望", "低落", "鬱悶", "痛心"],
    "anger": ["生氣", "憤怒", "火大", "氣死", "受不了", "抓狂", "爆氣", "不爽", "怒火", "不滿", "抗議", "激動", "反感", "冒火", "火冒三丈"],
    "fear": ["害怕", "恐懼", "擔心", "緊張", "焦慮", "心慌", "膽小", "不安", "手足無措", "膽戰心驚", "疑惑"],
    "surprise": ["驚訝", "驚喜", "震驚", "感謝", "意外", "驚奇", "有趣", "哇", "沒想到", "竟然", "居然", "原來", "想不到", "不可思議", "出乎意料"],
    "disgust": ["討厭", "厭惡", "噁心", "無語", "膩", "煩", "反胃", "排斥", "嫌棄", "崩壞", "惡心"],
    "neutral": ["還好", "普通", "一般", "沒感覺", "沒什麼特別", "就那樣", "無所謂"]
}

def emotion_dict(text):
    segs = jieba.lcut(text)
    scores = {k: 0 for k in EMOTION_WORDS}
    for word in segs:
        for emo, words in EMOTION_WORDS.items():
            if word in words:
                scores[emo] += 1
    # 如果全是零就給 neutral
    if all(v == 0 for v in scores.values()):
        return "neutral"
    return max(scores, key=scores.get)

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

def split_chinese(text, n=3):
    sentences = re.split(r'(?<=[。！？])', text)
    segments = [''.join(sentences[i:i+n]).strip() for i in range(0, len(sentences), n)]
    return [seg for seg in segments if seg]

def split_text_and_emotion(input_path, output_name, n, unique_id = None):
    # Step 1: 讀入原始檔，in-memory 修正換行
    with open(input_path, 'r', encoding='utf-8') as f:
        raw_text = f.read()
    fixed_text = fix_newlines_in_memory(raw_text)
    # with open("input_fixed.txt", "w", encoding="utf-8") as f:
    #    f.write(fixed_text)
    # Step 2: 依句分段
    segments = split_chinese(fixed_text, n=n)

    # Step 3: 情緒標註
    output = []
    for i, seg in enumerate(segments, 0):
        emo = emotion_dict(seg)
        output.append({
            "seq": i,
            "sentence": seg,
            "score": emo
        })

    if unique_id:
        output_json = f"text/{output_name}_{unique_id}.json"
    else:
        output_json = f"output_data/{output_name}.json"

    # Step 4: 輸出 JSON
    with open(output_json, 'w', encoding='utf-8') as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    split_text_and_emotion('input2.txt', 'split_ch_emotion', n=2)
