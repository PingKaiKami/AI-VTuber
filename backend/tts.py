import os
import json
from pydub import AudioSegment
from elevenlabs.client import ElevenLabs
from elevenlabs import save, play


def tts_process(filepath, unique_id = "123", debug = False):
    data_list = json_to_list(filepath)
    if not data_list:
       print("fail")
       return
    previous = []
    for i in range(len(data_list)):
        input = data_list[i]
        previous.append(input)
        tts_play(input, previous, unique_id, i, debug)

def json_to_list(filepath):
  with open(filepath, 'r', encoding='utf-8') as f:
    data = json.load(f)
    data_list = []
    for item in data:
       data_list.append(item["sentence"])

  return data_list

def tts_play(input = "Hi there! How are you doing today?", 
             previous_sentences = ['hello', 'good morning'], 
             unique_id = "123",
             times = "0",
             debug = False):
  if debug:
    return
  client = ElevenLabs(
    api_key=os.environ["ELEVENLABS_API_KEY"],
  )
  previous_text = " ".join(previous_sentences)

  audio = client.text_to_speech.convert(
      text=input,
      voice_id="cgSgspJ2msm6clMCkdW9",
      model_id="eleven_multilingual_v2",
      voice_settings={
          "stability": 0.1,
          "similarity_boost": 0.8,
          "style": 0.9,
          "speed": 1.1,
          "use_speaker_boost": True
      },
      output_format="mp3_44100_128",
      previous_text=previous_text
  )
  # print("正在播放音頻...")
  # play(audio)

  mp3_path = f"audio/output_{unique_id}_{times}.mp3"
  print(f"正在儲存 MP3 到：{mp3_path}")
  save(audio, mp3_path)

  wav_path = f"audio/output_{unique_id}_{times}.wav"
  sound = AudioSegment.from_mp3(mp3_path)
  sound.export(wav_path, format="wav")
  print(f"MP3 已轉換為 WAV：{wav_path}")
  os.remove(mp3_path)

if __name__ == "__main__":
  data_list = ['你有沒有過這種經驗？', 
        '水煮蛋有時候剝殼超級順，但有時怎麼剝，蛋白都黏在殼上，整顆蛋變得慘不忍睹，超級崩潰對不對！',
        '其實這背後，有個很有趣的小科學！',
        '答案就是——雞蛋的新鮮度！',
        '你可能沒想到，越新鮮的蛋，反而越難剝殼哦！',
        '為什麼會這樣呢？因為新鮮雞蛋的蛋白，會緊緊巴在蛋殼內膜上。',
        '這樣一來，你在剝的時候，蛋白就會黏住，結果剝下來一坨一坨，看了都想哭。',
        '可是如果蛋在冰箱放個幾天，蛋裡面的 pH 值會慢慢變高，蛋白跟蛋殼的黏性就會降低，這時候剝殼就超級輕鬆！',
        '還有一個小技巧～蛋煮好之後，馬上放進冰水裡冰鎮，也可以幫助蛋白和蛋殼分開，讓你剝殼更簡單！',
        '所以下次想煮出好剝的水煮蛋，記得用「放過幾天」的蛋，煮好再冰鎮一下，包你成功！']
  tts_process("emotion_results.json")