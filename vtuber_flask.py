import os
import uuid
from flask import Flask, request, send_from_directory
from werkzeug.utils import secure_filename
import subprocess
import vtuber
from flask_cors import CORS
import random

app = Flask(__name__)
CORS(app)

AUDIO_FOLDER = './audio'
TEXT_FOLDER = './text'
os.makedirs(AUDIO_FOLDER, exist_ok=True)
os.makedirs(TEXT_FOLDER, exist_ok=True)

reply_history = []

def delete_old_files():
    for filename in os.listdir(AUDIO_FOLDER):
        if filename.startswith('output') or filename.startswith('recording'):
            file_path = os.path.join(AUDIO_FOLDER, filename)
            try:
                os.remove(file_path)
                print(f"已刪除檔案: {file_path}")
            except Exception as e:
                print(f"刪除檔案失敗 {file_path}: {e}")
    for filename in os.listdir(TEXT_FOLDER):
        if filename.startswith('custom') or filename.startswith('output'):
            file_path = os.path.join(TEXT_FOLDER, filename)
            try:
                os.remove(file_path)
                print(f"已刪除檔案: {file_path}")
            except Exception as e:
                print(f"刪除檔案失敗 {file_path}: {e}")

# 聊天
@app.route('/audio', methods=['POST'])
def upload_audio():
    global reply_history
    if 'audio' not in request.files:
        return {'success': False, 'error': 'No audio file part'}, 400

    file = request.files['audio']
    if file.filename == '':
        return {'success': False, 'error': 'No selected file'}, 400

    # 產生唯一檔名，避免覆蓋
    unique_id = uuid.uuid4().hex[:8]
    orig_filename = secure_filename(file.filename)
    filename_base = os.path.splitext(orig_filename)[0]
    webm_filename = f"{filename_base}_{unique_id}.webm"
    webm_path = os.path.join(AUDIO_FOLDER, webm_filename)
    file.save(webm_path)

    wav_filename = f"{filename_base}_{unique_id}.wav"
    wav_path = os.path.join(AUDIO_FOLDER, wav_filename)

    # 使用 ffmpeg 轉檔
    command = [
        'ffmpeg',
        '-y',               # 覆蓋輸出檔案
        '-i', webm_path,    # 輸入檔案
        '-ar', '16000',     # 採樣率 16kHz
        '-ac', '1',         # 單聲道
        '-f', 'wav',        # 強制輸出 wav 格式
        wav_path
    ]
    subprocess.run(command, check=True)

    if os.path.exists(webm_path):
        os.remove(webm_path)

    result = vtuber.talk(wav_path, unique_id, reply_history)
    reply_history = result["reply_history"]

    return {'success': True,
            'unique_id': result['unique_id'],
            'path': result["path"], 
            'emotion': result['emotion']
    }

@app.route('/audio/<path:filename>')
def serve_audio(filename):
    return send_from_directory(AUDIO_FOLDER, filename)

# 客製化文本
@app.route('/text', methods=['POST'])
def upload_text():
    text = request.form.get('text')
    print("收到 POST /text 請求")
    if not text:
        return {'success': False, 'error': 'No text provided'}, 400

    unique_id = uuid.uuid4().hex[:8]
    filename = f"custom_{unique_id}.txt"
    filepath = os.path.join(TEXT_FOLDER, filename)

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(text)

    print(f"已儲存自製文本：{filepath}")

    vtuber.broadcast_custom(filepath, unique_id)
    result_data = f"./text/output_{unique_id}.json"

    return {
        'success': True,
        'filename': filename,
        'json_data': result_data,
        'unique_id': unique_id
    }
@app.route('/text/<path:filename>')
def serve_analysis_json(filename):
    return send_from_directory('./text', filename)

# news
@app.route('/trigger/get_news', methods=['POST'])
def get_latest_news():
    unique_id = uuid.uuid4().hex[:8]
    idx = random.randint(0, 20)
    vtuber.broadcast_news(idx, unique_id)
    result_data = f"./text/output_{unique_id}.json"
    return {
        'success': True,
        'json_data': result_data,
        'unique_id': unique_id
    }


if __name__ == '__main__':
    delete_old_files()
    port = int(os.environ.get('PORT', 5001))
    app.run(host='0.0.0.0', port=port)
