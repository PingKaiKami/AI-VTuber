from transformers import AutoProcessor, AutoModelForSpeechSeq2Seq
from transformers import AutoTokenizer, AutoModelForSequenceClassification


model_id = "openai/whisper-base"
cache_path = "./models/whisper-base"

processor = AutoProcessor.from_pretrained(model_id, cache_dir=cache_path)
model = AutoModelForSpeechSeq2Seq.from_pretrained(model_id, cache_dir=cache_path)

emo_id = "j-hartmann/emotion-english-distilroberta-base"
emo_path = "./models/emotion-model"

tokenizer = AutoTokenizer.from_pretrained(emo_id, cache_dir=emo_path)
model = AutoModelForSequenceClassification.from_pretrained(emo_id, cache_dir=emo_path)
