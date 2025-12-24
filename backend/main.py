"""
Simple FastAPI Backend for Product Recommendation Demo
No authentication - just upload CSV and get recommendations
"""

from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import pandas as pd
import numpy as np
import json
import uuid
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional, Tuple
import logging
import re
from difflib import SequenceMatcher
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import your existing pipeline modules
from pipeline.data_processor import DataProcessor
from pipeline.svm_filter import SVMFilter
from pipeline.sentiment_analyzer import SentimentAnalyzer
from pipeline.recommendation_generator import RecommendationGenerator

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Product Recommendation API",
    description="Upload CSV → Filter → Sentiment Analysis → Recommendations",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Directories
BASE_DIR = Path(__file__).parent
UPLOAD_DIR = BASE_DIR / "uploads"
RESULTS_DIR = BASE_DIR / "results"
UPLOAD_DIR.mkdir(exist_ok=True)
RESULTS_DIR.mkdir(exist_ok=True)

# In-memory job storage
jobs: Dict[str, dict] = {}


# ============================================================
# SMART COLUMN MAPPER - Fixed Version
# ============================================================

class ColumnMapper:
    """
    Smart column mapper - tự động map các tên cột khác nhau
    về tên chuẩn: comment, rating, product_id, product_name
    """
    
    # FIX: Tách riêng synonyms cho product và user để tránh nhầm lẫn
    COLUMN_SYNONYMS = {
        'comment': [
            'comment', 'comments', 'review', 'reviews', 'feedback', 
            'bình luận', 'binh luan', 'đánh giá', 'danh gia', 
            'nhận xét', 'nhan xet', 'nội dung', 'noi dung',
            'text', 'content', 'message', 'description'
        ],
        'rating': [
            'rating', 'ratings', 'rate', 'score', 'point', 'star', 'stars',
            'điểm', 'diem', 'số sao', 'so sao', 'đánh giá', 'danh gia',
            'xếp hạng', 'xep hang', 'evaluation', 'detail rating'
        ],
        'product_id': [
            'product_id', 'productid', 'prod_id', 'id_product', 
            'product id', 'product code', 'product_code', 'productcode',
            'mã sp', 'ma sp', 'mã sản phẩm', 'ma san pham',
            'sku', 'item_id', 'itemid', 'item code',
            # IMPORTANT: Must contain both "product"/"item" AND "id"/"code"
        ],
        'product_name': [
            'product_name', 'productname', 'prod_name', 'name_product',
            'product name', 'product title', 'product_title', 'producttitle',
            'tên sp', 'ten sp', 'tên sản phẩm', 'ten san pham',
            'item_name', 'itemname', 'item title',
            # IMPORTANT: Must contain both "product"/"item" AND "name"/"title"
        ]
    }
    
    # FIX: Blacklist để tránh nhầm với user columns
    BLACKLIST_PATTERNS = {
        'product_id': ['user', 'shop', 'seller', 'customer', 'buyer', 'name', 'title', 'url', 'image', 'bought', 'products', 'variant'],
        'product_name': ['user', 'shop', 'seller', 'customer', 'buyer', 'id', 'code', 'url', 'image', 'brand'],
        'comment': ['id', 'date', 'time', 'count', 'image', 'video', 'url', 'media'],
        'rating': ['detail', 'count', 'max']
    }
    
    @staticmethod
    def normalize_column_name(col: str) -> str:
        """Chuẩn hóa tên cột: lowercase, remove spaces/underscores"""
        return re.sub(r'[_\s-]+', '', col.lower().strip())
    
    @staticmethod
    def similarity_score(str1: str, str2: str) -> float:
        """Tính độ tương đồng giữa 2 string (0-1)"""
        return SequenceMatcher(None, str1, str2).ratio()
    
    @classmethod
    def is_blacklisted(cls, column: str, target_field: str) -> bool:
        """
        FIX: Kiểm tra xem column có chứa từ blacklist không
        VD: "User Name" sẽ bị reject cho product_name
        """
        if target_field not in cls.BLACKLIST_PATTERNS:
            return False
        
        normalized_col = cls.normalize_column_name(column).lower()
        blacklist = cls.BLACKLIST_PATTERNS[target_field]
        
        # Check standard normalized string
        for word in blacklist:
            if word in normalized_col:
                # Exception: 'product_id' contains 'id', but blacklist has 'id' only for 'product_name'?
                # Need to be careful.
                # If target is product_name, and col is Product Id -> norm: productid. blacklist: id. Match! -> Reject. Correct.
                logger.info(f"   ⛔ '{column}' rejected for '{target_field}' (contains blacklisted word: '{word}')")
                return True
                
        # Double check raw column for specific words like "Bought Products"
        column_lower = column.lower()
        if target_field == 'product_id' and 'bought' in column_lower:
             logger.info(f"   ⛔ '{column}' rejected for '{target_field}' (contains 'bought')")
             return True
             
        if target_field == 'comment' and 'id' in column_lower:
             logger.info(f"   ⛔ '{column}' rejected for '{target_field}' (contains 'id')")
             return True

        return False
    
    @classmethod
    def find_best_match(cls, column: str, target_field: str, threshold: float = 0.6) -> bool:
        """
        Kiểm tra xem column có match với target_field không
        
        Args:
            column: Tên cột trong CSV
            target_field: Trường chuẩn cần tìm (comment, rating, ...)
            threshold: Ngưỡng similarity (0.6 = 60% giống)
        """
        # FIX: Check blacklist first
        if cls.is_blacklisted(column, target_field):
            return False
        
        normalized_col = cls.normalize_column_name(column)
        synonyms = cls.COLUMN_SYNONYMS.get(target_field, [])
        
        # Check exact match sau khi normalize
        for synonym in synonyms:
            normalized_syn = cls.normalize_column_name(synonym)
            
            # Exact match - highest priority
            if normalized_col == normalized_syn:
                return True
            
            # FIX: Stricter matching for product fields
            if target_field in ['product_id', 'product_name']:
                # Must contain product/item/sp keywords
                has_product_keyword = any(
                    kw in normalized_col 
                    for kw in ['product', 'prod', 'item', 'sp', 'sanpham']
                )
                
                if target_field == 'product_id':
                    # Must have 'id' or 'code' or 'ma'
                    has_id_keyword = any(
                        kw in normalized_col 
                        for kw in ['id', 'code', 'ma', 'sku']
                    )
                    if has_product_keyword and has_id_keyword:
                        return True
                
                elif target_field == 'product_name':
                    # Must have 'name' or 'title' or 'ten'
                    has_name_keyword = any(
                        kw in normalized_col 
                        for kw in ['name', 'title', 'ten', 'tên']
                    )
                    if has_product_keyword and has_name_keyword:
                        return True
            else:
                # For comment and rating, less strict
                if normalized_syn in normalized_col or normalized_col in normalized_syn:
                    return True
            
            # Similarity match
            if cls.similarity_score(normalized_col, normalized_syn) >= threshold:
                return True
        
        return False
    
    @classmethod
    def map_columns(cls, df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict[str, str]]:
        """
        Tự động map các cột của DataFrame về tên chuẩn
        
        Returns:
            (DataFrame với tên cột chuẩn, dict mapping cũ -> mới)
        """
        column_mapping = {}
        required_fields = ['comment', 'rating', 'product_id', 'product_name']
        
        logger.info(f"🔍 Analyzing columns: {list(df.columns)}")
        
        # Tìm mapping cho mỗi required field
        for required_field in required_fields:
            matched = False
            matched_col = None
            
            for col in df.columns:
                if cls.find_best_match(col, required_field):
                    column_mapping[col] = required_field
                    matched_col = col
                    matched = True
                    logger.info(f"   ✅ '{col}' → '{required_field}'")
                    break
            
            if not matched:
                # DEBUG: Show why each column failed
                logger.error(f"   ❌ No match for '{required_field}'")
                logger.error(f"   Available columns to check:")
                for col in df.columns:
                    normalized = cls.normalize_column_name(col)
                    is_blacklisted = cls.is_blacklisted(col, required_field)
                    logger.error(f"      - '{col}' (normalized: '{normalized}', blacklisted: {is_blacklisted})")
                
                # Không tìm thấy cột phù hợp
                raise ValueError(
                    f"Cannot find column for '{required_field}'. "
                    f"Available columns: {list(df.columns)}"
                )
        
        # DEBUG: Show sample values for each mapped column
        logger.info(f"📊 Sample values for mapped columns:")
        for old_col, new_col in column_mapping.items():
            sample = df[old_col].head(3).tolist()
            logger.info(f"   {new_col}: {sample}")
        
        # Rename DataFrame
        df_renamed = df.rename(columns=column_mapping)
        
        # Chỉ giữ lại các cột cần thiết
        df_final = df_renamed[required_fields].copy()
        
        return df_final, column_mapping


# Initialize pipeline components
try:
    data_processor = DataProcessor()
    svm_filter = SVMFilter(model_path=BASE_DIR / "models" / "linear_SVM_sampling_model.joblib")
    sentiment_analyzer = SentimentAnalyzer(model_path=BASE_DIR / "models" / "phobert_sentiment_model")
    
    # Load Coze config from environment
    coze_api_key = os.getenv('COZE_API_KEY')
    coze_bot_id = os.getenv('COZE_BOT_ID', '7586187612831498293')
    
    recommendation_generator = RecommendationGenerator(
        coze_api_key=coze_api_key,
        bot_id=coze_bot_id
    )
    
    logger.info("✅ All pipeline components loaded successfully")
except Exception as e:
    logger.error(f"❌ Failed to load models: {e}")
    raise


class JobResponse(BaseModel):
    job_id: str
    status: str
    message: str


class JobStatus(BaseModel):
    job_id: str
    status: str
    progress: Dict[str, str]
    current_step: str
    error: Optional[str] = None
    results: Optional[dict] = None


@app.get("/")
def root():
    return {
        "service": "Product Recommendation API",
        "status": "online",
        "endpoints": {
            "upload": "/api/upload",
            "status": "/api/status/{job_id}",
            "results": "/api/results/{job_id}"
        }
    }


@app.post("/api/upload", response_model=JobResponse)
async def upload_csv(
    file: UploadFile = File(...),
    background_tasks: BackgroundTasks = None
):
    """
    Upload CSV file and start processing
    Required columns: comment, rating, product_id, product_name
    """
    
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="Only CSV files accepted")
    
    job_id = str(uuid.uuid4())[:8]
    file_path = UPLOAD_DIR / f"{job_id}_{file.filename}"
    
    try:
        content = await file.read()
        with open(file_path, 'wb') as f:
            f.write(content)
        
        logger.info(f"📁 File uploaded: {file.filename} → Job ID: {job_id}")
        
        df = pd.read_csv(file_path)
        logger.info(f"📊 Original columns: {list(df.columns)}")
        
        try:
            df_mapped, column_mapping = ColumnMapper.map_columns(df)
            df_mapped.to_csv(file_path, index=False, encoding='utf-8')
            logger.info(f"✅ Column mapping successful: {column_mapping}")
            
        except ValueError as e:
            available_cols = list(df.columns)
            error_msg = (
                f"Cannot auto-map columns. {str(e)}\n\n"
                f"Available columns: {available_cols}\n\n"
                f"Required fields: comment, rating, product_id, product_name\n"
                f"(Accepts synonyms like: 'review', 'feedback', 'điểm', 'tên sp', etc.)"
            )
            raise HTTPException(status_code=400, detail=error_msg)
        
        jobs[job_id] = {
            "job_id": job_id,
            "status": "processing",
            "filename": file.filename,
            "created_at": datetime.now().isoformat(),
            "column_mapping": column_mapping,
            "progress": {
                "step1_clean": "pending",
                "step2_filter": "pending",
                "step3_sentiment": "pending",
                "step4_recommend": "pending"
            },
            "current_step": "Initializing...",
            "total_rows": len(df_mapped),
            "error": None,
            "results": None
        }
        
        background_tasks.add_task(process_pipeline, job_id, file_path)
        
        return JobResponse(
            job_id=job_id,
            status="processing",
            message=f"Processing started. Total rows: {len(df_mapped)}. Columns mapped: {column_mapping}"
        )
        
    except Exception as e:
        logger.error(f"❌ Upload failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


def process_pipeline(job_id: str, csv_path: Path):
    """Background task to run the full pipeline"""
    
    try:
        logger.info(f"🚀 Starting pipeline for job {job_id}")
        
        # STEP 1: Data Cleaning
        jobs[job_id]["current_step"] = "Step 1: Cleaning data..."
        jobs[job_id]["progress"]["step1_clean"] = "running"
        
        # Read with explicit dtypes to prevent float conversion of IDs
        df = pd.read_csv(csv_path, dtype={
            'product_id': str,
            'product_name': str,
            'comment': str
        })
        logger.info(f"📊 Loaded {len(df)} rows")
        
        required_cols = ['comment', 'rating', 'product_id', 'product_name']
        # Ensure all required columns exist (padding if missing, though mapping should cover it)
        for col in required_cols:
            if col not in df.columns:
                df[col] = ''
                
        df = df[required_cols]
        df_clean = df.dropna(subset=['comment', 'product_id'])
        
        # Debugging: Log unique IDs before normalization
        unique_ids_raw = df_clean['product_id'].unique().tolist()
        logger.info(f"🐛 Raw Unique IDs found ({len(unique_ids_raw)}): {unique_ids_raw[:20]}")

        df_clean['comment'] = df_clean['comment'].astype(str).str.strip()
        df_clean = df_clean[df_clean['comment'].str.len() > 5]
        df_clean['rating'] = pd.to_numeric(df_clean['rating'], errors='coerce')
        # Fill missing ratings with 0 or drop? User fixed rating sentiment logic relies on it.
        # Dropping is safer for now.
        df_clean = df_clean.dropna(subset=['rating'])
        
        # FIX: Normalize product_id for consistent grouping (lowercase + strip)
        # We store original name for display, but use normalized ID for grouping
        # Handle float strings like "123.0" -> "123" by removing .0 suffix if present
        # Also remove potential scientific notation if persistent
        def clean_id(val):
            s = str(val).strip().lower()
            # Remove .0
            if s.endswith('.0'):
                s = s[:-2]
            return s

        df_clean['product_id_norm'] = df_clean['product_id'].apply(clean_id)
        
        # Debugging: Log unique IDs after normalization
        unique_ids_norm = df_clean['product_id_norm'].unique().tolist()
        logger.info(f"🐛 Normalized Unique IDs ({len(unique_ids_norm)}): {unique_ids_norm[:20]}")
        
        rows_after_clean = len(df_clean)
        logger.info(f"✅ Step 1 done: {rows_after_clean} rows after cleaning")
        jobs[job_id]["progress"]["step1_clean"] = "completed"
        jobs[job_id]["rows_after_clean"] = rows_after_clean
        
        # STEP 2: SVM Filtering
        jobs[job_id]["current_step"] = "Step 2: Filtering irrelevant comments (SVM)..."
        jobs[job_id]["progress"]["step2_filter"] = "running"
        
        predictions = svm_filter.predict(df_clean['comment'].tolist())
        df_filtered = df_clean[predictions == 1].copy()
        
        rows_after_filter = len(df_filtered)
        logger.info(f"✅ Step 2 done: {rows_after_filter} relevant comments")
        jobs[job_id]["progress"]["step2_filter"] = "completed"
        jobs[job_id]["rows_after_filter"] = rows_after_filter
        
        # STEP 3: Sentiment Analysis with Hybrid Logic (Rating + AI)
        jobs[job_id]["current_step"] = "Step 3: Analyzing sentiment (Hybrid: Rating + AI)..."
        jobs[job_id]["progress"]["step3_sentiment"] = "running"
        
        # 3.1: Run AI Model first
        sentiments = sentiment_analyzer.predict_batch(df_filtered['comment'].tolist())
        df_filtered['ai_sentiment'] = sentiments
        
        # 3.2: Apply Hybrid Logic (Rating Override)
        def apply_hybrid_sentiment(row):
            rating = float(row['rating'])
            if rating >= 4:
                return 'positive'
            elif rating <= 2:
                return 'negative'
            else:
                return row['ai_sentiment'] # Trust AI for 3 stars or middle ground
                
        df_filtered['sentiment'] = df_filtered.apply(apply_hybrid_sentiment, axis=1)
        
        sentiment_counts = df_filtered['sentiment'].value_counts().to_dict()
        logger.info(f"✅ Step 3 done: {sentiment_counts}")
        jobs[job_id]["progress"]["step3_sentiment"] = "completed"
        jobs[job_id]["sentiment_distribution"] = sentiment_counts
        
        # STEP 4: Generate Recommendations
        jobs[job_id]["current_step"] = "Step 4: Generating recommendations (Coze AI)..."
        jobs[job_id]["progress"]["step4_recommend"] = "running"
        
        recommendations = {}
        # Group by normalized ID
        products = df_filtered.groupby('product_id_norm')
        
        for product_id, group in products:
            product_name = group['product_name'].iloc[0]
            negative_comments = group[group['sentiment'] == 'negative']['comment'].tolist()
            positive_comments = group[group['sentiment'] == 'positive']['comment'].tolist()
            neutral_comments = group[group['sentiment'] == 'neutral']['comment'].tolist()
            
            product_recommendations = recommendation_generator.generate(
                product_id=product_id,
                product_name=product_name,
                negative_comments=negative_comments,
                positive_comments=positive_comments,
                neutral_comments=neutral_comments,
                total_reviews=len(group),
                avg_rating=group['rating'].mean()
            )
            
            recommendations[product_id] = {
                "product_id": str(product_id),  # FIX: Ensure string
                "product_name": str(product_name),
                "total_reviews": int(len(group)),  # FIX: Convert to Python int
                "avg_rating": float(round(group['rating'].mean(), 2)),  # FIX: Convert to Python float
                "sentiment_distribution": {k: int(v) for k, v in group['sentiment'].value_counts().to_dict().items()},  # FIX
                "recommendations": product_recommendations,
                "sample_negative_comments": negative_comments[:3],
                "sample_positive_comments": positive_comments[:3],
                "sample_neutral_comments": neutral_comments[:3]
            }
            
            logger.info(f"✅ Generated recommendations for {product_name}")
        
        jobs[job_id]["progress"]["step4_recommend"] = "completed"
        
        # Save Results
        result_path = RESULTS_DIR / f"{job_id}_results.json"
        final_results = {
            "job_id": job_id,
            "summary": {
                "total_products": len(recommendations),
                "total_reviews_processed": int(rows_after_filter),  # FIX: Convert numpy int64 to Python int
                "original_rows": int(len(df)),
                "sentiment_distribution": {k: int(v) for k, v in sentiment_counts.items()}  # FIX: Convert values to int
            },
            "products": recommendations
        }
        
        with open(result_path, 'w', encoding='utf-8') as f:
            json.dump(final_results, f, ensure_ascii=False, indent=2)
        
        jobs[job_id]["status"] = "completed"
        jobs[job_id]["current_step"] = "Completed!"
        jobs[job_id]["results"] = final_results
        jobs[job_id]["completed_at"] = datetime.now().isoformat()
        
        logger.info(f"✅✅✅ Pipeline completed for job {job_id}")
        
    except Exception as e:
        logger.error(f"❌ Pipeline failed for job {job_id}: {e}")
        jobs[job_id]["status"] = "failed"
        jobs[job_id]["error"] = str(e)
        jobs[job_id]["current_step"] = "Failed"


@app.get("/api/status/{job_id}", response_model=JobStatus)
def get_status(job_id: str):
    """Get processing status"""
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job = jobs[job_id]
    return JobStatus(
        job_id=job_id,
        status=job["status"],
        progress=job["progress"],
        current_step=job["current_step"],
        error=job.get("error"),
        results=job.get("results") if job["status"] == "completed" else None
    )


@app.get("/api/results/{job_id}")
def get_results(job_id: str):
    """Get final recommendations"""
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job = jobs[job_id]
    if job["status"] != "completed":
        raise HTTPException(
            status_code=400, 
            detail=f"Job not completed yet. Current status: {job['status']}"
        )
    
    result_path = RESULTS_DIR / f"{job_id}_results.json"
    if not result_path.exists():
        raise HTTPException(status_code=404, detail="Results file not found")
    
    with open(result_path, 'r', encoding='utf-8') as f:
        results = json.load(f)
    
    return results


@app.get("/api/jobs")
def list_jobs():
    """List all jobs (for debugging)"""
    return {
        "total_jobs": len(jobs),
        "jobs": [
            {
                "job_id": k,
                "status": v["status"],
                "filename": v["filename"],
                "created_at": v["created_at"],
                "column_mapping": v.get("column_mapping", {})
            }
            for k, v in jobs.items()
        ]
    }


@app.post("/api/debug-csv")
async def debug_csv(file: UploadFile = File(...)):
    """Debug endpoint to check CSV structure without processing"""
    try:
        temp_path = UPLOAD_DIR / f"debug_{file.filename}"
        content = await file.read()
        with open(temp_path, 'wb') as f:
            f.write(content)
        
        df = pd.read_csv(temp_path)
        
        analysis = {
            "filename": file.filename,
            "total_rows": len(df),
            "columns": list(df.columns),
            "normalized_columns": {
                col: ColumnMapper.normalize_column_name(col) 
                for col in df.columns
            },
            "sample_data": df.head(3).to_dict('records'),
            "column_matching": {}
        }
        
        required_fields = ['comment', 'rating', 'product_id', 'product_name']
        for field in required_fields:
            matches = []
            for col in df.columns:
                if ColumnMapper.find_best_match(col, field):
                    matches.append(col)
            
            analysis["column_matching"][field] = {
                "found": len(matches) > 0,
                "matched_columns": matches
            }
        
        temp_path.unlink()
        return analysis
    
    except Exception as e:
        logger.error(f"Debug CSV error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
