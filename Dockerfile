# 使用較輕量的 Python 映像檔
FROM python:3.11-slim

# 安裝必要的系統工具，例如 ffmpeg
RUN apt-get update && apt-get install -y \
    ffmpeg \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# 設定工作資料夾
WORKDIR /app

# 複製 requirements 並安裝套件
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY ./models /app/models

# 複製其他所有檔案
COPY . .

# 開放對外 port（可選）
EXPOSE 5001

# 預設執行指令
CMD ["python", "vtuber_flask.py"]
