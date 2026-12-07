import os
from openai import OpenAI
from transformers import pipeline
import librosa

api_key = os.environ["OPENAI_API_KEY"]
client = OpenAI(api_key = api_key)

conversation_history = [
    {"role": "system", "content": "Act as if you're speaking to a close friend about [insert topic here]. "
    "Keep the tone friendly, light, and engaging. Use casual phrases like [friendly phrase] (‘Here’s what I think...’) "
    "or [conversational phrase] (‘You won’t believe this, but...’). Make sure the sentences are short and flow naturally, "
    "with relaxed connectors like [connector] (‘So,’ ‘Well,’). Add a few casual questions like [question] (‘What do you think?’ or "
    "‘Can you imagine that?’) to keep the conversation interactive. Don’t be afraid to use informal words to make the reader feel comfortable."},


    {"role": "user", "content": ""},
]

def get_text(file_path, unique_id):
    asr = pipeline(task="automatic-speech-recognition", model="openai/whisper-base")
    audio, sr = librosa.load(file_path, sr=16000)

    result = asr(audio)
    with open(f"./text/output_{unique_id}.txt", 'w', encoding='utf-8') as f:
        f.write(result["text"])

    return result["text"]

def get_answer(file_path = "audio/first.wav", unique_id = "123"):
    user_input = get_text(file_path, unique_id)
    print("User input:", user_input)
    if user_input == "" or user_input == "over" or user_input == "結束" or user_input == "break":
        return None
    
    conversation_history.append({"role": "user", "content": user_input})

    completion = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=conversation_history
    )
    answer = completion.choices[0].message.content
    print(answer)
    return answer