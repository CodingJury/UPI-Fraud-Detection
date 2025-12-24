"""
Sample transaction data for testing the prediction API
Use these as templates for testing predictions
"""

# Sample Test Cases
test_transactions = [
    # Low Risk Transaction
    {
        "amount (INR)": 500,
        "transaction type": "P2P",
        "merchant_category": "Grocery",
        "hour_of_day": 14,
        "device_type": "Android",
        "network_type": "4G",
        "sender_bank": "SBI",
        "receiver_bank": "HDFC",
        "sender_age_group": "26-35",
        "is_weekend": 0,
        "expected_risk": "LOW",
        "description": "Regular grocery transaction during business hours"
    },
    
    # Medium Risk Transaction
    {
        "amount (INR)": 3500,
        "transaction type": "P2M",
        "merchant_category": "Shopping",
        "hour_of_day": 23,
        "device_type": "Web",
        "network_type": "WiFi",
        "sender_bank": "ICICI",
        "receiver_bank": "Axis",
        "sender_age_group": "18-25",
        "is_weekend": 1,
        "expected_risk": "MEDIUM",
        "description": "High amount late-night purchase via web"
    },
    
    # High Risk Transaction
    {
        "amount (INR)": 8500,
        "transaction type": "P2M",
        "merchant_category": "Entertainment",
        "hour_of_day": 3,
        "device_type": "Web",
        "network_type": "WiFi",
        "sender_bank": "Yes Bank",
        "receiver_bank": "Kotak",
        "sender_age_group": "56+",
        "is_weekend": 0,
        "expected_risk": "HIGH",
        "description": "Very high amount, unusual time, uncommon merchant, elderly user"
    },
    
    # Critical Risk Transaction
    {
        "amount (INR)": 15000,
        "transaction type": "P2P",
        "merchant_category": "Fuel",
        "hour_of_day": 2,
        "device_type": "Web",
        "network_type": "3G",
        "sender_bank": "PNB",
        "receiver_bank": "IndusInd",
        "sender_age_group": "18-25",
        "is_weekend": 1,
        "expected_risk": "CRITICAL",
        "description": "Extreme: highest amount, late night, poor network, young user"
    },
    
    # Suspicious Fast Transaction
    {
        "amount (INR)": 2000,
        "transaction type": "P2P",
        "merchant_category": "Shopping",
        "hour_of_day": 15,
        "device_type": "Android",
        "network_type": "4G",
        "sender_bank": "SBI",
        "receiver_bank": "SBI",
        "sender_age_group": "26-35",
        "is_weekend": 0,
        "expected_risk": "LOW",
        "description": "Same bank transfer (low risk)"
    }
]

# Batch test
batch_test = {
    "transactions": test_transactions[:3]
}

# API Test Examples
api_test_cases = {
    "health": {
        "endpoint": "GET /api/health",
        "expected": "Status: healthy"
    },
    "single_prediction": {
        "endpoint": "POST /api/predict",
        "body": test_transactions[0]
    },
    "batch_prediction": {
        "endpoint": "POST /api/predict-batch",
        "body": batch_test
    },
    "statistics": {
        "endpoint": "GET /api/statistics",
        "expected": "Transaction statistics with fraud breakdown"
    },
    "dashboard": {
        "endpoint": "GET /api/dashboard",
        "expected": "Dashboard data with metrics and charts"
    },
    "feature_importance": {
        "endpoint": "GET /api/feature-importance",
        "expected": "Top 20 important features"
    },
    "model_metrics": {
        "endpoint": "GET /api/model-metrics",
        "expected": "Accuracy, ROC-AUC, F1-Score"
    }
}

if __name__ == "__main__":
    print("UPI Fraud Detection - Test Cases")
    print("=" * 50)
    
    for i, txn in enumerate(test_transactions, 1):
        print(f"\nTest Case {i}: {txn['description']}")
        print(f"Expected Risk Level: {txn['expected_risk']}")
        print(f"Amount: ₹{txn['amount (INR)']}")
        print(f"Time: {txn['hour_of_day']}:00, Weekend: {bool(txn['is_weekend'])}")
        print(f"Device: {txn['device_type']}, Network: {txn['network_type']}")
    
    print("\n" + "=" * 50)
    print("Use these transactions in the prediction interface")
    print("or POST to /api/predict endpoint")
