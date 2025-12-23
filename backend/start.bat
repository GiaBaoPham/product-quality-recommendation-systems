REM Install dependencies
echo 📥 Installing dependencies...
pip install --quiet --upgrade pip
pip install --quiet -r requirements.txt

REM Check if models exist
if not exist "models\linear_SVM_sampling_model.joblib" (
    echo ❌ Error: SVM model not found!
    echo Please place your model at: models\linear_SVM_sampling_model.joblib
    pause
    exit /b 1
)

if not exist "models\phobert_sentiment_model\" (
    echo ❌ Error: PhoBERT model not found!
    echo Please place your model at: models\phobert_sentiment_model\
    pause
    exit /b 1
)

REM Create directories
if not exist "uploads\" mkdir uploads
if not exist "results\" mkdir results

REM Start server
echo ✅ All checks passed!
echo 🌐 Starting server on http://localhost:8000
echo 📚 API docs available at http://localhost:8000/docs
echo.
echo Press Ctrl+C to stop the server

uvicorn main:app --reload --host 0.0.0.0 --port 8000
