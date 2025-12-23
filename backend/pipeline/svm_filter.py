import joblib
import numpy as np
from pathlib import Path
from typing import List
from tokenizer.phobert_vectorizer import encode_text, batch_size

class SVMFilter:
    """Filter irrelevant comments using trained SVM model"""
    
    def __init__(self, model_path: r'E:\deadlinecode\IE207\project\product-quality-recommendation-systems\backend\models\svm_irrelevant_filter.joblib'):
        self.model = joblib.load(model_path)
        # self.vectorizer = self.model.named_steps.get('tfidf', None)
        # self.classifier = self.model.named_steps.get('classifier', None)
        
    
    def predict(self, comments: List[str]) -> np.ndarray:
        """
        Predict relevance for comments
        Returns: array of 0 (irrelevant) or 1 (relevant)
        """
        if not comments:
            return np.array([])
        
        # Vectorize comments
        vectorized_comments = encode_text(comments, batch_size)

        predictions = self.model.predict(vectorized_comments)
        return predictions
    
    def predict_proba(self, comments: List[str]) -> np.ndarray:
        """Get probability scores"""
        if hasattr(self.model, 'predict_proba'):
            vectorized_comments = encode_text(comments, batch_size=32)
            return self.model.predict_proba(vectorized_comments)
        return None
