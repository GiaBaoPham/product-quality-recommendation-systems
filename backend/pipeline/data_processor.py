import pandas as pd
import re
from typing import List

class DataProcessor:
    """Clean and preprocess data"""
    
    def __init__(self):
        pass
    
    def clean_text(self, text: str) -> str:
        """Clean Vietnamese text"""
        if not isinstance(text, str):
            return ""
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        
        # Remove special chars (keep Vietnamese)
        text = re.sub(r'[^\w\sàáảãạăắằẳẵặâấầẩẫậèéẻẽẹêếềểễệìíỉĩịòóỏõọôốồổỗộơớờởỡợùúủũụưứừửữựỳýỷỹỵđĐ]', '', text)
        
        return text
    
    def clean_dataframe(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean entire dataframe"""
        df_clean = df.copy()
        
        # Clean comments
        df_clean['comment'] = df_clean['comment'].apply(self.clean_text)
        
        # Remove empty comments
        df_clean = df_clean[df_clean['comment'].str.len() > 5]
        
        # Clean rating
        df_clean['rating'] = pd.to_numeric(df_clean['rating'], errors='coerce')
        
        return df_clean.dropna()
