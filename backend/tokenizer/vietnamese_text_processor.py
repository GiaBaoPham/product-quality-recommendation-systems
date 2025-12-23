"""
Vietnamese Text Processing Module
Sử dụng PhoBERT tokenizer thay vì underthesea
"""

from transformers import AutoTokenizer
import re

class VietnameseTextProcessor:
    """Xử lý text tiếng Việt với PhoBERT"""
    
    def __init__(self, model_name='vinai/phobert-base'):
        """
        Initialize PhoBERT tokenizer
        
        Args:
            model_name: PhoBERT model name ('vinai/phobert-base' or 'vinai/phobert-large')
        """
        print(f"📦 Loading PhoBERT tokenizer: {model_name}...")
        try:
            self.tokenizer = AutoTokenizer.from_pretrained(model_name, use_fast=False)
            print("✅ PhoBERT tokenizer loaded successfully")
        except Exception as e:
            print(f"❌ Error loading PhoBERT tokenizer: {e}")
            self.tokenizer = None
    
    def word_tokenize(self, text):
        """
        Tokenize Vietnamese text using PhoBERT
        
        Args:
            text: Input Vietnamese text
            
        Returns:
            List of tokens
        """
        if self.tokenizer is None:
            # Fallback to simple splitting
            return text.split()
        
        try:
            # Clean text first
            text = self._clean_text(text)
            
            # Tokenize
            tokens = self.tokenizer.tokenize(text)
            
            # Remove special tokens
            tokens = [t for t in tokens if t not in ['<s>', '</s>', '<pad>', '<unk>']]
            
            # Clean subword tokens (remove @@ marker)
            tokens = [t.replace('@@', '') for t in tokens]
            
            return tokens
        except Exception as e:
            print(f"⚠️ Tokenization error: {e}, falling back to simple split")
            return text.split()
    
    def _clean_text(self, text):
        """Clean text before tokenization"""
        if not isinstance(text, str):
            return ""
        
        # Lowercase
        text = text.lower()
        
        # Remove multiple spaces
        text = re.sub(r'\s+', ' ', text)
        
        # Trim
        text = text.strip()
        
        return text
    
    def segment_words(self, text):
        """
        Segment Vietnamese compound words
        PhoBERT works better with properly segmented text
        """
        # Vietnamese compound word patterns
        compound_patterns = {
            'chất liệu': 'chất_liệu',
            'màu sắc': 'màu_sắc',
            'kích cỡ': 'kích_cỡ',
            'kích thước': 'kích_thước',
            'đóng gói': 'đóng_gói',
            'giao hàng': 'giao_hàng',
            'vận chuyển': 'vận_chuyển',
            'chất lượng': 'chất_lượng',
            'sản phẩm': 'sản_phẩm',
            'người bán': 'người_bán',
            'bán hàng': 'bán_hàng',
            'thái độ': 'thái_độ',
            'phục vụ': 'phục_vụ',
            'co giãn': 'co_giãn',
            'form dáng': 'form_dáng',
            'thiết kế': 'thiết_kế',
            'bao bì': 'bao_bì',
        }
        
        for phrase, replacement in compound_patterns.items():
            text = text.replace(phrase, replacement)
        
        return text
    
    def tokenize_with_segmentation(self, text):
        """
        Tokenize with Vietnamese word segmentation
        Better for aspect extraction
        """
        # Step 1: Clean
        text = self._clean_text(text)
        
        # Step 2: Segment compound words
        text = self.segment_words(text)
        
        # Step 3: Tokenize with PhoBERT
        tokens = self.word_tokenize(text)
        
        return tokens
    
    def batch_tokenize(self, texts, max_length=256):
        """
        Tokenize batch of texts
        
        Args:
            texts: List of texts
            max_length: Maximum sequence length
            
        Returns:
            Dictionary with input_ids, attention_mask
        """
        if self.tokenizer is None:
            raise ValueError("PhoBERT tokenizer not loaded")
        
        # Clean texts
        texts = [self._clean_text(t) for t in texts]
        
        # Tokenize
        encoded = self.tokenizer(
            texts,
            padding=True,
            truncation=True,
            max_length=max_length,
            return_tensors='pt'
        )
        
        return encoded
    
    def get_embeddings(self, text, model=None):
        """
        Get PhoBERT embeddings for text
        
        Args:
            text: Input text
            model: PhoBERT model (if None, only tokenize)
            
        Returns:
            Embeddings or tokens
        """
        if model is None:
            # Just return tokens
            return self.tokenize_with_segmentation(text)
        
        # Get embeddings using model
        import torch
        
        text = self._clean_text(text)
        inputs = self.tokenizer(text, return_tensors='pt', 
                               truncation=True, max_length=256)
        
        with torch.no_grad():
            outputs = model(**inputs)
        
        # Return [CLS] token embedding
        embeddings = outputs.last_hidden_state[:, 0, :].numpy()
        return embeddings[0]

# Global instance (singleton pattern)
_global_processor = None

def get_processor(model_name='vinai/phobert-base'):
    """Get global Vietnamese text processor instance"""
    global _global_processor
    
    if _global_processor is None:
        _global_processor = VietnameseTextProcessor(model_name)
    
    return _global_processor

def word_tokenize(text):
    """
    Convenience function for tokenization
    Compatible with old underthesea API
    """
    processor = get_processor()
    return processor.tokenize_with_segmentation(text)

# Test
if __name__ == "__main__":
    print("🧪 Testing Vietnamese Text Processor\n")
    print("=" * 60)
    
    # Initialize
    processor = VietnameseTextProcessor()
    
    # Test cases
    test_texts = [
        "Sản phẩm chất lượng tốt, màu sắc đẹp",
        "Chất liệu vải mềm mại, co giãn tốt",
        "Đóng gói cẩn thận, giao hàng nhanh",
        "Shop phục vụ nhiệt tình, thái độ tốt",
        "Kích cỡ chuẩn, form dáng đẹp"
    ]
    
    for text in test_texts:
        print(f"\nOriginal: {text}")
        
        # Simple tokenize
        tokens = processor.word_tokenize(text)
        print(f"Tokens: {' '.join(tokens)}")
        
        # With segmentation
        seg_tokens = processor.tokenize_with_segmentation(text)
        print(f"Segmented: {' '.join(seg_tokens)}")
    
    print("\n" + "=" * 60)
    print("✅ Test completed!")
    