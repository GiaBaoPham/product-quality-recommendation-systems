from transformers import AutoTokenizer, AutoModel
import torch

# Load PhoBERT
tokenizer = AutoTokenizer.from_pretrained("vinai/phobert-base")
model = AutoModel.from_pretrained("vinai/phobert-base")

def encode_text(texts, max_length=256):
    """Chuyển text thành embedding vector"""
    if type(texts) != list:
        inputs = tokenizer(
            texts.tolist(),
            padding=True,
            truncation=True,
            max_length=max_length,
            return_tensors="pt"
        )
    else:
        inputs = tokenizer(
            texts,
            padding=True,
            truncation=True,
            max_length=max_length,
            return_tensors="pt"
        )
    with torch.no_grad():
        outputs = model(**inputs)

    # Lấy [CLS] token embedding
    embeddings = outputs.last_hidden_state[:, 0, :].numpy()
    return embeddings

# Encode (chia nhỏ batch để tránh OOM)
batch_size = 32
