"""
Flask Backend API for UPI Fraud Detection
Endpoints for predictions, statistics, and dashboard data
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import pandas as pd
import numpy as np
import xgboost as xgb
import joblib
import os
import json
from datetime import datetime
from functools import wraps

app = Flask(__name__)
CORS(app)

# Global variables for loaded models
model = None
scaler = None
feature_cols = None
processed_data = None
rule_fraud_scores = None
optimal_threshold = 0.5  # Default threshold

def load_models():
    """Load trained model and related artifacts"""
    global model, scaler, feature_cols, processed_data, optimal_threshold
    
    current_dir = os.path.dirname(os.path.abspath(__file__))
    model_dir = os.path.join(current_dir, 'models')
    data_dir = os.path.join(current_dir, 'data')
    
    print("Loading models...")
    
    # Load XGBoost model
    model_path = os.path.join(model_dir, 'fraud_detection_model.xgb')
    if os.path.exists(model_path):
        model = xgb.Booster()
        model.load_model(model_path)
        print("✓ XGBoost model loaded")
    
    # Load scaler
    scaler_path = os.path.join(model_dir, 'scaler.pkl')
    if os.path.exists(scaler_path):
        scaler = joblib.load(scaler_path)
        print("✓ Scaler loaded")
    
    # Load feature columns
    feature_cols_path = os.path.join(model_dir, 'feature_columns.txt')
    if os.path.exists(feature_cols_path):
        with open(feature_cols_path, 'r') as f:
            feature_cols = [line.strip() for line in f.readlines()]
        print(f"✓ Feature columns loaded ({len(feature_cols)} features)")
    
    # Load optimal threshold from metrics
    metrics_path = os.path.join(model_dir, 'metrics.json')
    if os.path.exists(metrics_path):
        try:
            with open(metrics_path, 'r') as f:
                metrics = json.load(f)
                optimal_threshold = metrics.get('optimal_threshold', 0.5)
                print(f"✓ Optimal threshold loaded: {optimal_threshold:.4f}")
        except Exception as e:
            print(f"Warning: Could not load optimal threshold: {e}")
            optimal_threshold = 0.5
    
    # Load processed data for statistics
    data_path = os.path.join(data_dir, 'processed_transactions.csv')
    if os.path.exists(data_path):
        processed_data = pd.read_csv(data_path)
        print(f"✓ Processed data loaded ({len(processed_data)} transactions)")
    
    # Load rule-based fraud scores if available
    rules_data_path = os.path.join(data_dir, 'transactions_with_rules.csv')
    if os.path.exists(rules_data_path):
        global rule_fraud_scores
        rule_fraud_scores = pd.read_csv(rules_data_path)
        print(f"✓ Rule-based fraud scores loaded")


def require_model(f):
    """Decorator to check if model is loaded"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if model is None or scaler is None or feature_cols is None:
            return jsonify({'error': 'Model not loaded. Please train the model first.'}), 503
        return f(*args, **kwargs)
    return decorated_function


@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'model_loaded': model is not None
    })


@app.route('/api/predict', methods=['POST'])
@require_model
def predict():
    """
    Predict fraud probability for a single transaction
    Expected JSON format:
    {
        "amount (INR)": 1000,
        "transaction type": "P2P",
        "merchant_category": "Grocery",
        ...
    }
    """
    try:
        data = request.json
        
        # Create dataframe with single transaction
        transaction = {col: [data.get(col, 0)] for col in feature_cols}
        X = pd.DataFrame(transaction)
        
        # Fill missing values
        X = X.fillna(0)
        
        # Preprocess (scale)
        X_scaled = scaler.transform(X)
        dtest = xgb.DMatrix(X_scaled)
        
        # Get prediction
        fraud_probability = float(model.predict(dtest)[0])
        prediction = 1 if fraud_probability > optimal_threshold else 0
        
        # Determine risk level
        if fraud_probability < 0.3:
            risk_level = 'LOW'
        elif fraud_probability < 0.6:
            risk_level = 'MEDIUM'
        elif fraud_probability < 0.8:
            risk_level = 'HIGH'
        else:
            risk_level = 'CRITICAL'
        
        return jsonify({
            'fraud_probability': fraud_probability,
            'prediction': prediction,
            'risk_level': risk_level,
            'threshold': optimal_threshold,
            'timestamp': datetime.now().isoformat()
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@app.route('/api/predict-batch', methods=['POST'])
@require_model
def predict_batch():
    """
    Predict fraud for multiple transactions
    Expected JSON: { "transactions": [transaction1, transaction2, ...] }
    """
    try:
        data = request.json
        transactions = data.get('transactions', [])
        
        if not transactions:
            return jsonify({'error': 'No transactions provided'}), 400
        
        results = []
        for transaction in transactions:
            # Create dataframe
            X = pd.DataFrame([{col: transaction.get(col, 0) for col in feature_cols}])
            X = X.fillna(0)
            
            # Predict
            X_scaled = scaler.transform(X)
            dtest = xgb.DMatrix(X_scaled)
            fraud_probability = float(model.predict(dtest)[0])
            prediction = 1 if fraud_probability > optimal_threshold else 0
            
            # Risk level
            if fraud_probability < 0.3:
                risk_level = 'LOW'
            elif fraud_probability < 0.6:
                risk_level = 'MEDIUM'
            elif fraud_probability < 0.8:
                risk_level = 'HIGH'
            else:
                risk_level = 'CRITICAL'
            
            results.append({
                'fraud_probability': fraud_probability,
                'prediction': prediction,
                'risk_level': risk_level
            })
        
        return jsonify({
            'total_transactions': len(results),
            'predictions': results,
            'threshold': optimal_threshold,
            'timestamp': datetime.now().isoformat()
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@app.route('/api/statistics', methods=['GET'])
def get_statistics():
    """Get overall transaction statistics"""
    try:
        if processed_data is None:
            return jsonify({'error': 'Statistics data not available'}), 503
        
        # Basic statistics
        total_transactions = len(processed_data)
        fraud_count = int(processed_data['fraud_flag'].sum())
        fraud_rate = float(processed_data['fraud_flag'].mean())
        total_amount = float(processed_data['amount (INR)'].sum())
        avg_amount = float(processed_data['amount (INR)'].mean())
        
        # Statistics by transaction type - format properly for JSON
        fraud_by_type_df = processed_data.groupby('transaction type')['fraud_flag'].agg(['sum', 'count', 'mean']).reset_index()
        fraud_by_type = {}
        for _, row in fraud_by_type_df.iterrows():
            txn_type = str(row['transaction type'])
            fraud_by_type[txn_type] = {
                'fraud_count': int(row['sum']),
                'total_count': int(row['count']),
                'fraud_rate': float(row['mean'])
            }
        
        # Statistics by merchant category
        fraud_by_merchant_df = processed_data.groupby('merchant_category')['fraud_flag'].agg(['sum', 'count', 'mean']).reset_index()
        fraud_by_merchant = {}
        for _, row in fraud_by_merchant_df.iterrows():
            merchant = str(row['merchant_category'])
            fraud_by_merchant[merchant] = {
                'fraud_count': int(row['sum']),
                'total_count': int(row['count']),
                'fraud_rate': float(row['mean'])
            }
        
        # Statistics by bank
        fraud_by_bank_df = processed_data.groupby('sender_bank')['fraud_flag'].agg(['sum', 'count', 'mean']).reset_index()
        fraud_by_bank = {}
        for _, row in fraud_by_bank_df.iterrows():
            bank = str(row['sender_bank'])
            fraud_by_bank[bank] = {
                'fraud_count': int(row['sum']),
                'total_count': int(row['count']),
                'fraud_rate': float(row['mean'])
            }
        
        # Time-based statistics (hourly)
        fraud_by_hour_df = processed_data.groupby('hour_of_day')['fraud_flag'].agg(['sum', 'count', 'mean']).reset_index()
        fraud_by_hour = {}
        for _, row in fraud_by_hour_df.iterrows():
            hour = int(row['hour_of_day'])
            fraud_by_hour[str(hour)] = {
                'fraud_count': int(row['sum']),
                'total_count': int(row['count']),
                'fraud_rate': float(row['mean'])
            }
        
        return jsonify({
            'total_transactions': total_transactions,
            'fraud_count': fraud_count,
            'fraud_rate': fraud_rate,
            'total_amount': total_amount,
            'avg_amount': avg_amount,
            'max_amount': float(processed_data['amount (INR)'].max()),
            'min_amount': float(processed_data['amount (INR)'].min()),
            'fraud_by_type': fraud_by_type,
            'fraud_by_merchant': fraud_by_merchant,
            'fraud_by_bank': fraud_by_bank,
            'fraud_by_hour': fraud_by_hour,
            'timestamp': datetime.now().isoformat()
        })
    
    except Exception as e:
        print(f"Error in statistics endpoint: {str(e)}")
        print(f"Available columns: {list(processed_data.columns) if processed_data is not None else 'No data'}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': f'Error processing statistics: {str(e)}'}), 500


@app.route('/api/dashboard', methods=['GET'])
def get_dashboard_data():
    """Get comprehensive dashboard data"""
    try:
        if processed_data is None:
            return jsonify({'error': 'Dashboard data not available'}), 503
        
        # Overall metrics
        total_txns = len(processed_data)
        fraud_txns = int(processed_data['fraud_flag'].sum())
        
        # Amount statistics
        amount_stats = {
            'total': float(processed_data['amount (INR)'].sum()),
            'average': float(processed_data['amount (INR)'].mean()),
            'median': float(processed_data['amount (INR)'].median()),
            'max': float(processed_data['amount (INR)'].max()),
            'min': float(processed_data['amount (INR)'].min())
        }
        
        # Top fraud categories
        top_fraud_merchants = processed_data.groupby('merchant_category')['fraud_flag'].mean().nlargest(5)
        
        # Top fraud transaction types
        top_fraud_types = processed_data.groupby('transaction type')['fraud_flag'].mean().nlargest(5)
        
        # Hourly fraud pattern
        hourly_fraud = processed_data.groupby('hour_of_day').agg({
            'fraud_flag': ['sum', 'count', 'mean']
        })
        
        # Device type fraud rate
        device_fraud = processed_data.groupby('device_type').agg({
            'fraud_flag': ['sum', 'count', 'mean']
        })
        
        # Network type fraud rate
        network_fraud = processed_data.groupby('network_type').agg({
            'fraud_flag': ['sum', 'count', 'mean']
        })
        
        # Bank fraud rates
        bank_fraud = processed_data.groupby('sender_bank')['fraud_flag'].mean().nlargest(10)
        
        return jsonify({
            'summary': {
                'total_transactions': total_txns,
                'fraud_transactions': fraud_txns,
                'fraud_rate': float(processed_data['fraud_flag'].mean()),
                'legitimate_transactions': total_txns - fraud_txns
            },
            'amount_statistics': amount_stats,
            'top_fraud_merchants': top_fraud_merchants.to_dict(),
            'top_fraud_types': top_fraud_types.to_dict(),
            'hourly_fraud_pattern': hourly_fraud[('fraud_flag', 'mean')].to_dict(),
            'device_type_fraud': device_fraud[('fraud_flag', 'mean')].to_dict(),
            'network_type_fraud': network_fraud[('fraud_flag', 'mean')].to_dict(),
            'bank_fraud_rates': bank_fraud.to_dict(),
            'timestamp': datetime.now().isoformat()
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@app.route('/api/feature-importance', methods=['GET'])
def get_feature_importance():
    """Get feature importance from trained model"""
    try:
        if model is None:
            return jsonify({'error': 'Model not loaded'}), 503
        
        importance = model.get_score(importance_type='weight')
        
        # Map feature indices to feature names
        features_imp = []
        for f_idx, score in importance.items():
            f_num = int(f_idx.split('f')[1])
            if f_num < len(feature_cols):
                features_imp.append({
                    'feature': feature_cols[f_num],
                    'importance': float(score)
                })
        
        # Sort by importance
        features_imp.sort(key=lambda x: x['importance'], reverse=True)
        
        return jsonify({
            'features': features_imp[:20],  # Top 20 features
            'total_features': len(feature_cols),
            'timestamp': datetime.now().isoformat()
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@app.route('/api/model-metrics', methods=['GET'])
def get_model_metrics():
    """Get model performance metrics"""
    try:
        current_dir = os.path.dirname(os.path.abspath(__file__))
        model_dir = os.path.join(current_dir, 'models')
        metrics_path = os.path.join(model_dir, 'metrics.json')
        
        if os.path.exists(metrics_path):
            with open(metrics_path, 'r') as f:
                metrics = json.load(f)
            return jsonify(metrics)
        else:
            return jsonify({'error': 'Metrics not available'}), 503
    
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@app.route('/api/supported-features', methods=['GET'])
def get_supported_features():
    """Get list of supported features for prediction"""
    return jsonify({
        'features': feature_cols if feature_cols else [],
        'count': len(feature_cols) if feature_cols else 0
    })


@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404


@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500


if __name__ == '__main__':
    # Load models on startup
    load_models()
    
    # Run Flask app
    print("\n" + "="*50)
    print("UPI Fraud Detection API Server")
    print("="*50)
    print("Starting server on http://localhost:5000")
    print("="*50 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
