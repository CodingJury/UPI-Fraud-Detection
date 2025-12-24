"""
Test Script for UPI Fraud Detection System
Validates all components are working correctly
"""

import os
import sys
import json
import requests
from pathlib import Path

# Colors for output
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
RESET = '\033[0m'

def test_data_files():
    """Test if required data files exist"""
    print(f"\n{YELLOW}Testing Data Files...{RESET}")
    
    files_to_check = [
        'upi_transactions_2024.csv',
        'backend/data/processed_transactions.csv',
        'backend/data/feature_columns.txt',
        'backend/models/fraud_detection_model.xgb',
        'backend/models/scaler.pkl',
        'backend/models/metrics.json'
    ]
    
    all_exist = True
    for file in files_to_check:
        if Path(file).exists():
            print(f"{GREEN}✓{RESET} {file}")
        else:
            print(f"{RED}✗{RESET} {file} (not found)")
            all_exist = False
    
    return all_exist

def test_backend_api():
    """Test backend API endpoints"""
    print(f"\n{YELLOW}Testing Backend API...{RESET}")
    
    base_url = 'http://localhost:5000/api'
    
    # Test health endpoint
    try:
        response = requests.get(f'{base_url}/health')
        if response.status_code == 200:
            print(f"{GREEN}✓{RESET} Health check passed")
        else:
            print(f"{RED}✗{RESET} Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"{RED}✗{RESET} Cannot connect to backend: {e}")
        return False
    
    # Test statistics endpoint
    try:
        response = requests.get(f'{base_url}/statistics')
        if response.status_code == 200:
            print(f"{GREEN}✓{RESET} Statistics endpoint working")
        else:
            print(f"{RED}✗{RESET} Statistics endpoint failed")
            return False
    except Exception as e:
        print(f"{RED}✗{RESET} Statistics endpoint error: {e}")
        return False
    
    # Test dashboard endpoint
    try:
        response = requests.get(f'{base_url}/dashboard')
        if response.status_code == 200:
            print(f"{GREEN}✓{RESET} Dashboard endpoint working")
        else:
            print(f"{RED}✗{RESET} Dashboard endpoint failed")
            return False
    except Exception as e:
        print(f"{RED}✗{RESET} Dashboard endpoint error: {e}")
        return False
    
    # Test predict endpoint
    try:
        test_data = {
            'amount (INR)': 1000,
            'transaction type': 'P2P',
            'merchant_category': 'Grocery',
            'hour_of_day': 15,
            'device_type': 'Android',
            'network_type': '4G',
            'sender_bank': 'SBI',
            'receiver_bank': 'HDFC',
            'sender_age_group': '26-35',
            'is_weekend': 0
        }
        response = requests.post(f'{base_url}/predict', json=test_data)
        if response.status_code == 200:
            result = response.json()
            print(f"{GREEN}✓{RESET} Prediction endpoint working")
            print(f"   - Fraud Probability: {result.get('fraud_probability', 'N/A')}")
            print(f"   - Risk Level: {result.get('risk_level', 'N/A')}")
        else:
            print(f"{RED}✗{RESET} Prediction endpoint failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"{RED}✗{RESET} Prediction endpoint error: {e}")
        return False
    
    return True

def test_feature_importance():
    """Test feature importance endpoint"""
    print(f"\n{YELLOW}Testing Feature Importance...{RESET}")
    
    try:
        response = requests.get('http://localhost:5000/api/feature-importance')
        if response.status_code == 200:
            data = response.json()
            features = data.get('features', [])
            print(f"{GREEN}✓{RESET} Feature importance loaded ({len(features)} features)")
            print(f"   Top 3 features:")
            for i, feature in enumerate(features[:3], 1):
                print(f"   {i}. {feature['feature']}: {feature['importance']}")
        else:
            print(f"{RED}✗{RESET} Feature importance failed")
            return False
    except Exception as e:
        print(f"{RED}✗{RESET} Feature importance error: {e}")
        return False
    
    return True

def test_model_metrics():
    """Test model metrics endpoint"""
    print(f"\n{YELLOW}Testing Model Metrics...{RESET}")
    
    try:
        response = requests.get('http://localhost:5000/api/model-metrics')
        if response.status_code == 200:
            metrics = response.json()
            print(f"{GREEN}✓{RESET} Model metrics loaded")
            if 'accuracy' in metrics:
                print(f"   - Accuracy: {metrics['accuracy']:.4f}")
            if 'roc_auc' in metrics:
                print(f"   - ROC-AUC: {metrics['roc_auc']:.4f}")
            if 'f1_score' in metrics:
                print(f"   - F1-Score: {metrics['f1_score']:.4f}")
        else:
            print(f"{RED}✗{RESET} Model metrics failed")
            return False
    except Exception as e:
        print(f"{RED}✗{RESET} Model metrics error: {e}")
        return False
    
    return True

def main():
    print("\n" + "="*50)
    print("🧪 UPI Fraud Detection - System Tests")
    print("="*50)
    
    # Check data files
    files_ok = test_data_files()
    
    if not files_ok:
        print(f"\n{RED}Missing data files. Run preprocessing scripts first:{RESET}")
        print("  python scripts/01_preprocess_data.py")
        print("  python scripts/02_fraud_detection_rules.py")
        print("  python scripts/03_train_ml_model.py")
        return False
    
    # Check if backend is running
    print(f"\n{YELLOW}Checking if backend API is running...{RESET}")
    try:
        requests.get('http://localhost:5000/api/health', timeout=2)
        print(f"{GREEN}✓{RESET} Backend is running")
        
        # Run API tests
        api_ok = test_backend_api()
        features_ok = test_feature_importance()
        metrics_ok = test_model_metrics()
        
        if api_ok and features_ok and metrics_ok:
            print(f"\n{GREEN}✅ All tests passed!{RESET}")
            return True
        else:
            print(f"\n{RED}❌ Some tests failed{RESET}")
            return False
    
    except Exception as e:
        print(f"{RED}✗{RESET} Backend is not running")
        print(f"\nStart the backend with: python app.py")
        return False

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
