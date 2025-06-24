import sounddevice as sd
from scipy.io.wavfile import write

def record_wav(filename="test", duration=5, fs=44100):
    print("開始錄音中...（{}秒）".format(duration))
    audio = sd.rec(int(duration * fs), samplerate=fs, channels=1)
    sd.wait()
    wav_path = f"{filename}.wav"
    write(wav_path, fs, audio)
    print(f"錄音已儲存為 {wav_path}")

# 執行錄音（例如錄5秒）
# record_wav("audio/test", duration=5)
