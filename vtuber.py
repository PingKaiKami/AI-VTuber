import tts
import emotion_guess
import chatgpt_api
import translation
import transformer
import transformer_ch
import news_spider
import news_chatgpt
import json
import os

reply_history = []

def talk(file_path, unique_id, reply_history):
    reply = chatgpt_api.get_answer(file_path, unique_id)
    reply_history.append(reply)
    emotion = emotion_guess.get_emotion(reply)

    if emotion is None or reply is None:
        return

    tts.tts_play(reply, reply_history, unique_id, debug=False)

    result = [{
        "seq": 0,
        "sentence": reply,
        "exp": emotion
    }]

    output_path = os.path.join("./text", f"output_{unique_id}.json")
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    return{
        "path" : f"audio/output_{unique_id}.wav",
        "unique_id" : unique_id,
        "emotion" : emotion,
        "reply_history" : reply_history
    }

def broadcast_news(idx, unique_id):
    got_news, output_path = news_spider.get_news(idx, unique_id)
    if got_news:
        news_chatgpt.get_answer(output_path)
        broadcast_custom(output_path, unique_id)
    else:
        print("fail")
        return

def broadcast_custom(file_path, unique_id):
    lang = translation.translate_file(file_path)
    if lang in ['zh-cn', 'zh-tw']:
        transformer_ch.split_text_and_emotion(file_path, "output", 2, unique_id)
    else:
        transformer.split_and_emotion_analysis(file_path, "output", unique_id)

    tts.tts_process(f"./text/output_{unique_id}.json", unique_id)


def broadcast(input_name = "input", output_name = "output"):
    lang = translation.translate_file(f"input_data/{input_name}.txt")
    if lang in ['zh-cn', 'zh-tw']:
        transformer_ch.split_text_and_emotion(f"input_data/{input_name}_translated.txt", output_name, 2)
    else:
        transformer.split_and_emotion_analysis(f"input_data/{input_name}_translated.txt", output_name)
    
    tts.tts_process(f"./output_data/{output_name}.json", f"{output_name}")


if __name__ == "__main__":
    reply_history = []
    broadcast_custom("./temp.txt", "123")
    #broadcast_news(1, "123")
