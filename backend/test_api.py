"""
Quick test script for the API
Run: python test_api.py
"""

import requests
import time
import json
from pathlib import Path

API_BASE = "http://localhost:8000/api"

def test_upload():
    """Test file upload"""
    print("🧪 Testing file upload...")
    
    # Create sample CSV
    sample_csv = Path("test_sample.csv")
    with open(sample_csv, 'w', encoding='utf-8') as f:
        f.write("comment,rating,product_id,product_name\n")
        f.write('"Sản phẩm tốt nhưng pin yếu",4,P001,"Điện thoại ABC"\n')
        f.write('"Rất hài lòng",5,P001,"Điện thoại ABC"\n')
        f.write('"Camera kém",2,P001,"Điện thoại ABC"\n')
        f.write('"Màn hình đẹp",5,P002,"Laptop XYZ"\n')
        f.write('"Giá hơi cao",3,P002,"Laptop XYZ"\n')
    
    # Upload
    with open(sample_csv, 'rb') as f:
        response = requests.post(
            f"{API_BASE}/upload",
            files={'file': f}
        )
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Upload successful! Job ID: {data['job_id']}")
        return data['job_id']
    else:
        print(f"❌ Upload failed: {response.text}")
        return None


def test_status(job_id):
    """Test status polling"""
    print(f"\n🔄 Polling status for job {job_id}...")
    
    max_attempts = 60  # 2 minutes max
    for i in range(max_attempts):
        response = requests.get(f"{API_BASE}/status/{job_id}")
        
        if response.status_code == 200:
            data = response.json()
            status = data['status']
            step = data['current_step']
            
            print(f"  [{i+1}] Status: {status} | {step}")
            
            if status == 'completed':
                print("✅ Processing completed!")
                return True
            elif status == 'failed':
                print(f"❌ Processing failed: {data.get('error')}")
                return False
        
        time.sleep(2)
    
    print("⏰ Timeout waiting for completion")
    return False


def test_results(job_id):
    """Test results retrieval"""
    print(f"\n📊 Fetching results for job {job_id}...")
    
    response = requests.get(f"{API_BASE}/results/{job_id}")
    
    if response.status_code == 200:
        data = response.json()
        print("✅ Results retrieved!")
        print(f"\n📈 Summary:")
        print(f"  - Total products: {data['summary']['total_products']}")
        print(f"  - Total reviews: {data['summary']['total_reviews_processed']}")
        print(f"  - Sentiment: {data['summary']['sentiment_distribution']}")
        
        print(f"\n🎯 Products:")
        for product_id, product_data in data['products'].items():
            print(f"\n  {product_data['product_name']} ({product_id}):")
            print(f"    - Reviews: {product_data['total_reviews']}")
            print(f"    - Avg rating: {product_data['avg_rating']}/5")
            print(f"    - Recommendations:")
            for i, rec in enumerate(product_data['recommendations'][:3], 1):
                print(f"      {i}. {rec}")
        
        return True
    else:
        print(f"❌ Failed to get results: {response.text}")
        return False


def main():
    print("=" * 60)
    print("🧪 API Test Suite")
    print("=" * 60)
    
    # Test 1: Upload
    job_id = test_upload()
    if not job_id:
        return
    
    # Test 2: Status polling
    completed = test_status(job_id)
    if not completed:
        return
    
    # Test 3: Get results
    test_results(job_id)
    
    print("\n" + "=" * 60)
    print("✅ All tests passed!")
    print("=" * 60)


if __name__ == "__main__":
    main()
