import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification
from typing import List
import logging

logger = logging.getLogger(__name__)

class SentimentAnalyzer:
    """Sentiment analysis using fine-tuned PhoBERT"""
    
    def __init__(self, model_path: r'E:\deadlinecode\IE207\project\product-quality-recommendation-systems\backend\models\phobert_sentiment_model'):
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        
        try:
            # Load your fine-tuned PhoBERT model
            self.tokenizer = AutoTokenizer.from_pretrained(str(model_path))
            self.model = AutoModelForSequenceClassification.from_pretrained(str(model_path))
            self.model.to(self.device)
            self.model.eval()
            
            # Label mapping
            self.id2label = {0: 'negative', 1: 'neutral', 2: 'positive'}
            
            logger.info(f"✅ PhoBERT model loaded from {model_path}")
            
        except Exception as e:
            logger.error(f"❌ Failed to load PhoBERT: {e}")
            raise
    
    def predict(self, text: str) -> str:
        """Predict sentiment for single text"""
        return self.predict_batch([text])[0]
    
    def predict_batch(self, texts: List[str], batch_size: int = 16) -> List[str]:
        """Predict sentiment for batch of texts"""
        if not texts:
            return []
        
        all_predictions = []
        
        # Process in batches to avoid OOM
        for i in range(0, len(texts), batch_size):
            batch_texts = texts[i:i+batch_size]
            
            # Tokenize
            inputs = self.tokenizer(
                batch_texts,
                padding=True,
                truncation=True,
                max_length=256,
                return_tensors='pt'
            ).to(self.device)
            
            # Predict
            with torch.no_grad():
                outputs = self.model(**inputs)
                predictions = torch.argmax(outputs.logits, dim=-1)
            
            # Convert to labels
            batch_predictions = [self.id2label[p.item()] for p in predictions]
            all_predictions.extend(batch_predictions)
        
        return all_predictions
