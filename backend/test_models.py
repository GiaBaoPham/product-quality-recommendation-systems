# test_models.py
from pathlib import Path
from pipeline.svm_filter import SVMFilter
from pipeline.sentiment_analyzer import SentimentAnalyzer


# Test SVM
try:
    svm = SVMFilter(Path("models/linear_SVM_sampling_model.joblib"))
    result = svm.predict(["Sản phẩm tốt", "spam spam spam"])
    print(f"✅ SVM OK: {result}")
except Exception as e:
    print(f"❌ SVM Error: {e}")

# Test PhoBERT
try:
    sentiment = SentimentAnalyzer(Path("models/phobert_sentiment_model"))
    result = sentiment.predict_batch(["Rất tốt", "Rất tệ"])
    print(f"✅ PhoBERT OK: {result}")
except Exception as e:
    print(f"❌ PhoBERT Error: {e}")
