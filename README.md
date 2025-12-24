# 🎯 Hệ thống Khuyến nghị Cải thiện Chất lượng Sản phẩm

Hệ thống AI tự động phân tích feedback khách hàng (CSV) và đưa ra khuyến nghị cải thiện chi tiết cho từng sản phẩm.

## ✨ Tính năng

- ✅ **Input linh hoạt**: Nhận CSV bất kỳ có comment, rating, product info
- 🧹 **Auto cleaning**: Tự động làm sạch, validate, xử lý missing data
- 🤖 **SVM + PhoBERT**: Lọc comment liên quan với model AI
- 🎯 **Aspect extraction**: Phát hiện vấn đề theo khía cạnh (chất liệu, màu sắc, v.v.)
- 📊 **Sentiment analysis**: Phân tích cảm xúc kết hợp rating + text
- 💡 **AI Recommendations**: Khuyến nghị thông minh qua Coze API
- 📱 **Dashboard**: Giao diện trực quan để xem kết quả

## 🛠️ Công nghệ sử dụng

### Backend (Python)
- **FastAPI**: API Framework hiệu năng cao
- **Pandas**: Xử lý dữ liệu
- **Scikit-learn (SVM)**: Mô hình học máy phân loại
- **Transformers (PhoBERT)**: NLP Tiếng Việt
- **Coze API**: Generative AI Recommendations

### Frontend (React)
- **React 19**: UI Library mới nhất
- **Vite**: Build tool siêu tốc
- **Tailwind CSS v4**: Styling engine hiện đại (`@import "tailwindcss";`)
- **Recharts**: Biểu đồ trực quan
- **Lucide React**: Icon set đẹp mắt
- **Pnpm**: Package manager hiệu quả

---

## 🏗️ Kiến trúc hệ thống

```
CSV Input
    ↓
[Step 1] Data Cleaning & Validation
    ↓
[Step 2] PhoBERT Vectorization + SVM Filtering
    ↓
[Step 3] Aspect Extraction + Sentiment Analysis
    ↓
[Step 4] AI-Powered Recommendations (Coze API)
    ↓
JSON Output + Dashboard
```

---

## 📁 Cấu trúc thư mục

```
product-quality-recommendation-systems/
│
├── data/
│   ├── raw/                  # CSV input ở đây
│   ├── preprocessed/         # Sau step 1
│   ├── processed/            # Sau step 2, 3
│   └── results/              # Kết quả cuối cùng
│
├── models/
│   └── linear_SVM_sampling_model.joblib  # Model của bạn
│
├── tokenizer/
│   └── vietnamese_text_processor.py
│
├── pipeline/
│   ├── step1_data_cleaning.py
│   ├── step2_svm_filtering.py
│   ├── step3_aspect_sentiment.py
│   └── step4_recommendations_coze.py
│
├── api/
│   └── main.py
│
├── notebooks/               # Jupyter notebooks thử nghiệm
├── reports/                 # Báo cáo
├── quality-dashboard/       # React dashboard
│
├── run_pipeline.py          # ⭐ Master script
├── requirements.txt
└── README.md
```

---
# Khởi chạy hệ thống sau cài đặt
## Chạy backend faskAPI
cd backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000 
## Chạy frontend
cd frontend
pnpm dev

### 1. Cài đặt

```bash
# Clone hoặc cd vào thư mục
cd product-quality-recommendation-systems

# Chạy setup
chmod +x setup.sh
./setup.sh

# Hoặc manual:
python -m venv venv
source venv/bin/activate  # Linux/Mac
pip install -r requirements.txt
```

### 2. Chuẩn bị

```bash
# Copy file CSV vào data/raw/
cp /path/to/your/data.csv data/raw/my_data.csv

# Copy SVM model vào models/
cp /path/to/model.joblib models/linear_SVM_sampling_model.joblib
```

### 3. Chạy Pipeline

```bash
# Một lệnh chạy tất cả!
python run_pipeline.py data/raw/my_data.csv

# Với Coze API (optional)
export COZE_API_KEY="your_key"
export COZE_BOT_ID="your_bot_id"
python run_pipeline.py data/raw/my_data.csv
```

**Output:**
- `data/results/recommendations/` - JSON recommendations cho từng sản phẩm
- Reports được tự động generate

---

## 📊 Format CSV đầu vào

### Các cột bắt buộc:

| Column | Type | Example | Required |
|--------|------|---------|----------|
| comment | text | "Sản phẩm tốt" | ✅ Yes |
| rating | int | 5 | ✅ Yes |
| product_id | text | "P001" | ✅ Yes |
| product_name | text | "Áo polo" | ✅ Yes |
| detail_rating | text | "product_quality: 5\n..." | ⚪ Optional |

### Các cột optional:
- `detail_rating`: Có thể có format bất kỳ, hệ thống sẽ parse
- Các cột khác: Sẽ bị bỏ qua

### Ví dụ CSV:

```csv
product_id,product_name,comment,rating,detail_rating
P001,Áo polo nam,Sản phẩm đẹp chất lượng tốt,5,"product_quality: 5
seller: 5
delivery: 5"
P001,Áo polo nam,Màu hơi nhạt nhưng vải ok,4,"product_quality: 4
seller: 5
delivery: 5"
```
---

## 🔧 Chạy từng bước (Advanced)

### Bước 1: Data Cleaning

```bash
python pipeline/step1_data_cleaning.py data/raw/my_data.csv

# Output: data/preprocessed/cleaned_data.csv
```

**Làm gì:**
- Validate required columns
- Remove duplicates, missing values
- Clean text fields
- Standardize rating (1-5)
- Parse detail_rating

### Bước 2: SVM Filtering

```bash
python pipeline/step2_svm_filtering.py \
  data/preprocessed/cleaned_data.csv \
  data/processed/relevant_data.csv

# Output: data/processed/relevant_data.csv
```

**Làm gì:**
- Load PhoBERT processor
- Vectorize comments
- Predict relevance với SVM model
- Filter non-relevant comments

### Bước 3: Aspect & Sentiment

```bash
python pipeline/step3_aspect_sentiment.py \
  data/processed/relevant_data.csv \
  data/processed/data_with_aspects.csv

# Output: 
#   - data/processed/data_with_aspects.csv
#   - data/processed/data_with_aspects_aspect_matrix.csv
```

**Làm gì:**
- Extract aspects (chất_liệu, màu_sắc, kích_cỡ, ...)
- Analyze sentiment (positive/negative/neutral)
- Create aspect-sentiment matrix

### Bước 4: Recommendations

```bash
python pipeline/step4_recommendations_coze.py \
  data/processed/data_with_aspects.csv \
  data/results/recommendations

# Output: data/results/recommendations/*.json
```

**Làm gì:**
- Analyze từng sản phẩm
- Call Coze API để sinh recommendations
- Fallback to rule-based nếu không có API
- Save JSON cho từng sản phẩm

---

## 🤖 Coze API Integration (Optional)

### Setup Coze API:

1. Đăng ký Coze: https://www.coze.com/
2. Tạo bot mới
3. Copy API key và Bot ID
4. Set environment variables:

```bash
export COZE_API_KEY="your_key_here"
export COZE_BOT_ID="your_bot_id_here"
```

### Hoặc truyền qua command line:

```bash
python run_pipeline.py data/raw/my_data.csv \
  --coze-api-key "your_key" \
  --coze-bot-id "your_bot_id"
```

### Không có Coze API?

Không sao! Hệ thống sẽ tự động dùng **rule-based recommendations**:
- Phát hiện vấn đề dựa trên thresholds
- Template actions cho từng aspect
- Vẫn đưa ra khuyến nghị hợp lý

---

## 📊 Output Format

### Recommendation JSON:

```json
 {
    "id": "chat-id",
    "conversation_id": "conversation-id",
    "bot_id": "bot-id",
    "role": "assistant",
    "type": "answer",
    "content": "! How can I help you with product improvement recommendations today? Please provide me with the",
    "content_type": "text",
    "chat_id": "chat-id",
    "section_id": "section-id"
}
```

---

## � Frontend Setup (React Dashboard)
 
 ### Yêu cầu:
 - Node.js (v18+)
 - npm hoặc pnpm
 
 ### Cài đặt & Chạy:
 
 ```bash
 # 1. Di chuyển vào thư mục frontend
 cd frontend
 
 # 2. Cài đặt thư viện (chọn 1 trong 2 lệnh)
 npm install
 # HOẶC
 pnpm install
 
 # 3. Cài đặt các biến môi trường (nếu cần)
 # (Tạo file .env từ .env.example nếu có)
 
 # 4. Tự động sửa lỗi thư viện (nếu gặp lỗi rollup/vite)
 npm rebuild esbuild   # Mẹo fix lỗi phổ biến trên Windows
 
 # 5. Khởi chạy Dashboard
 npm run dev
 ```
 
 Dashboard sẽ chạy tại: **http://localhost:5173** (mặc định của Vite) hoặc http://localhost:3000
 
 ---


**Features:**
- Tổng quan tất cả sản phẩm
- Drill-down chi tiết từng product
- Visualization aspect-sentiment
- View recommendations

---

## 🧪 Testing

### Test với sample data:

```bash
# Tạo sample data
python -c "
import pandas as pd
df = pd.DataFrame({
    'product_id': ['P001'] * 10,
    'product_name': ['Áo test'] * 10,
    'comment': ['Sản phẩm tốt', 'Chất liệu ok', 'Màu đẹp'] * 3 + ['ok'],
    'rating': [5, 4, 5] * 3 + [3],
    'detail_rating': ['product_quality: 5\nseller: 5'] * 10
})
df.to_csv('data/raw/test.csv', index=False)
"

# Run pipeline
python run_pipeline.py data/raw/test.csv --output-dir test_results
```

---

## ⚙️ Configuration

### Thresholds (trong step4_recommendations_coze.py):

```python
self.thresholds = {
    'negative_pct_critical': 20,  # >20% negative = CRITICAL
    'negative_pct_warning': 10,   # >10% negative = WARNING
    'rating_low': 3.5,            # <3.5 rating = LOW
    'min_comments': 5              # Minimum comments để analyze
}
```

### Aspect Keywords (trong step3_aspect_sentiment.py):

Bạn có thể customize aspect keywords cho domain của bạn:

```python
self.aspect_keywords = {
    'chất_liệu': ['vải', 'cotton', ...],
    'màu_sắc': ['màu', 'đen', 'trắng', ...],
    # Thêm aspects khác...
}
```

---

## 🔍 Troubleshooting

### Problem 1: SVM model không load được

```bash
# Check file
ls -lh models/linear_SVM_sampling_model.joblib

# Check sklearn version
pip show scikit-learn

# Reinstall with correct version
pip install scikit-learn==1.2.0
```

### Problem 2: PhoBERT tải chậm

Lần đầu PhoBERT sẽ download ~400MB. Nếu chậm:

```bash
# Pre-download
python -c "from tokenizer.vietnamese_text_processor import VietnameseTextProcessor; VietnameseTextProcessor()"
```

### Problem 3: Out of memory

Nếu dataset lớn (>100K rows):

```python
# Trong step2_svm_filtering.py, giảm batch_size:
predictions, scores = self.predict_relevance(
    comments,
    batch_size=50  # Thay vì 100
)
```

### Problem 4: Coze API timeout

```python
# Tăng timeout trong step4:
response = requests.post(
    self.coze_api_url,
    timeout=60  # Thay vì 30
)
```

---

## 📈 Performance

### Benchmark (MacBook Pro M1, 1000 comments):

| Step | Time | Memory |
|------|------|--------|
| Data Cleaning | ~5s | ~50MB |
| SVM Filtering | ~30s | ~500MB |
| Aspect & Sentiment | ~10s | ~100MB |
| Recommendations | ~20s | ~100MB |
| **Total** | **~65s** | **~750MB** |

### Tips để tăng tốc:

1. **Use SSD**: Đặt data/ trên SSD
2. **GPU**: Nếu có GPU, PhoBERT sẽ nhanh hơn 5-10x
3. **Batch processing**: Tăng batch_size nếu có RAM
4. **Parallel**: Process nhiều products parallel

---

## 🎓 Sử dụng cho Khóa luận

### Điểm mạnh:

- ✅ Pipeline hoàn chỉnh end-to-end
- ✅ Kết hợp ML (SVM) + DL (PhoBERT) + LLM (Coze)
- ✅ Production-ready với error handling
- ✅ Có giá trị thực tiễn cho e-commerce
- ✅ Extensible và maintainable

### Các phần có thể mở rộng:

1. **Fine-tune PhoBERT** cho ABSA
2. **Multi-modal**: Phân tích cả images
3. **Real-time**: Streaming processing
4. **A/B Testing**: So sánh recommendations
5. **Feedback loop**: Improve model based on actions taken

---

## 📚 Resources

- **PhoBERT**: https://github.com/VinAIResearch/PhoBERT
- **Coze Platform**: https://www.coze.com/
- **Documentation**: Xem các file trong `docs/`

---

## 🤝 Contributing

Pull requests welcome! For major changes, please open an issue first.

---

## 📄 License

MIT License

---

## 💬 Support

Nếu gặp vấn đề:
1. Check logs trong console
2. Check file `*_report.txt` trong output folders
3. Tạo issue trên GitHub với error message

---

Made with ❤️ for Vietnamese E-commerce
