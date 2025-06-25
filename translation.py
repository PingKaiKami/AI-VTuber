from langdetect import detect
from deep_translator import GoogleTranslator
import os

def process_text(text):
    lang = detect(text[:10])
    print("語言偵測結果:", lang)

    if lang not in ['en', 'zh-cn', 'zh-tw']:
        translated = GoogleTranslator(source=lang, target='en').translate(text)
        print("翻譯後:", translated)
        return translated, lang
    else:
        return text, lang

def translate_file(input_path):
    if not os.path.exists(input_path):
        print(f"檔案不存在：{input_path}")
        return

    with open(input_path, 'r', encoding='utf-8') as f:
        content = f.read()

    translated, lang = process_text(content)

    output_path = input_path.replace('.txt', '_translated.txt')
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(translated)

    print(f"已儲存翻譯結果到：{output_path}")
    return lang

if __name__ == "__main__":
    lang = translate_file('example.txt')
    # process_text("Bonjour")