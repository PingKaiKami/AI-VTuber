import os
from openai import OpenAI

api_key = os.environ["OPENAI_API_KEY"]
client = OpenAI(api_key = api_key)

def get_answer(file_path):
    messages = [
        {"role": "system",
         "content": "你是一位新聞編輯，請將我提供的內容濃縮成大約 20 秒的摘要，用**繁體中文**回答。"},
    ]
    with open(file_path, "r", encoding="utf-8") as f:
        user_input = f.read()
    if user_input == "" or user_input == "over" or user_input == "結束" or user_input == "break":
        return None
    
    messages.append({"role": "user", "content": user_input})

    completion = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages
    )
    answer = completion.choices[0].message.content
    print(answer)
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(answer)
    print(f"成功將news_chatgpt回覆寫回{file_path}")