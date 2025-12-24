"""
Step 1: Data Preprocessing and Feature Engineering
This script loads the raw UPI transaction data and performs:
- Data cleaning
- Feature engineering
- Transformation of categorical and numerical features
- Train-test split
"""

import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
import os
import sys

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

class DataPreprocessor:
    def __init__(self, data_path):
        self.data_path = data_path
        self.df = None
        self.encoders = {}
        
    def load_data(self):
        """Load raw transaction data"""
        print("Loading data...")
        self.df = pd.read_csv(self.data_path)
        print(f"Loaded {len(self.df)} transactions")
        print(f"Columns: {self.df.columns.tolist()}")
        return self.df
    
    def clean_data(self):
        """Clean and validate data"""
        print("\nCleaning data...")
        
        # Check for missing values
        missing = self.df.isnull().sum()
        if missing.any():
            print(f"Missing values:\n{missing}")
            self.df = self.df.dropna()
        
        # Remove duplicates
        initial_len = len(self.df)
        self.df = self.df.drop_duplicates(subset=['transaction id'])
        print(f"Removed {initial_len - len(self.df)} duplicates")
        
        # Convert timestamp to datetime
        self.df['timestamp'] = pd.to_datetime(self.df['timestamp'])
        
        # Filter valid transaction statuses
        valid_statuses = ['SUCCESS', 'FAILED', 'PENDING']
        self.df = self.df[self.df['transaction_status'].isin(valid_statuses)]
        
        print(f"Data shape after cleaning: {self.df.shape}")
        return self.df
    
    def engineer_features(self):
        """Create new features for fraud detection"""
        print("\nEngineering features...")
        
        # Temporal features - convert day_of_week to numeric if it's a string
        if self.df['day_of_week'].dtype == 'object':
            day_mapping = {'Monday': 1, 'Tuesday': 2, 'Wednesday': 3, 'Thursday': 4, 'Friday': 5, 'Saturday': 6, 'Sunday': 7}
            self.df['day_of_week'] = self.df['day_of_week'].map(day_mapping)
        
        # Amount-based features
        self.df['amount_log'] = np.log1p(self.df['amount (INR)'])
        self.df['amount_zscore'] = (self.df['amount (INR)'] - self.df['amount (INR)'].mean()) / self.df['amount (INR)'].std()
        
        # Transaction velocity features (per merchant category)
        self.df['merchant_txn_count'] = self.df.groupby('merchant_category')['transaction id'].transform('count')
        self.df['merchant_fraud_rate'] = self.df.groupby('merchant_category')['fraud_flag'].transform('mean')
        
        # Bank pair features
        self.df['same_bank'] = (self.df['sender_bank'] == self.df['receiver_bank']).astype(int)
        self.df['bank_pair'] = self.df['sender_bank'] + '_' + self.df['receiver_bank']
        self.df['bank_pair_fraud_rate'] = self.df.groupby('bank_pair')['fraud_flag'].transform('mean')
        self.df['bank_pair_txn_count'] = self.df.groupby('bank_pair')['transaction id'].transform('count')
        
        # Age group features
        age_risk = {'18-25': 1, '26-35': 2, '36-45': 3, '46-55': 4, '56+': 5}
        self.df['sender_age_risk'] = self.df['sender_age_group'].map(age_risk)
        self.df['receiver_age_risk'] = self.df['receiver_age_group'].map(age_risk)
        self.df['age_diff'] = abs(self.df['sender_age_risk'] - self.df['receiver_age_risk'])
        
        # Network quality feature
        network_quality = {'5G': 1, '4G': 2, 'WiFi': 3, '3G': 4}
        self.df['network_quality'] = self.df['network_type'].map(network_quality)
        
        # Device type feature
        device_risk = {'Android': 1, 'iOS': 2, 'Web': 3}
        self.df['device_risk'] = self.df['device_type'].map(device_risk)
        
        # Transaction type risk
        txn_type_risk = {'P2P': 1, 'P2M': 2, 'Bill Payment': 3, 'Recharge': 4}
        self.df['txn_type_risk'] = self.df['transaction type'].map(txn_type_risk)
        
        # Success flag
        self.df['is_successful'] = (self.df['transaction_status'] == 'SUCCESS').astype(int)
        
        # High-value transaction flag
        amount_75th = self.df['amount (INR)'].quantile(0.75)
        self.df['is_high_value'] = (self.df['amount (INR)'] > amount_75th).astype(int)
        
        # Night time transaction flag
        self.df['is_night_time'] = ((self.df['hour_of_day'] >= 22) | (self.df['hour_of_day'] <= 5)).astype(int)
        
        print(f"Created {len(self.df.columns) - 17} new features")
        print(f"Total features: {len(self.df.columns)}")
        
        return self.df
    
    def encode_categorical_features(self):
        """Encode categorical features"""
        print("\nEncoding categorical features...")
        
        categorical_cols = [
            'transaction type', 'merchant_category', 'transaction_status',
            'sender_age_group', 'receiver_age_group', 'sender_state',
            'sender_bank', 'receiver_bank', 'device_type', 'network_type'
        ]
        
        for col in categorical_cols:
            le = LabelEncoder()
            self.df[f'{col}_encoded'] = le.fit_transform(self.df[col])
            self.encoders[col] = le
        
        print(f"Encoded {len(categorical_cols)} categorical features")
        return self.df
    
    def select_features(self):
        """Select features for model training"""
        print("\nSelecting features for modeling...")
        
        # Features to use for model training
        feature_cols = [
            'amount (INR)', 'amount_log', 'amount_zscore',
            'hour_of_day', 'day_of_week', 'is_weekend',
            'merchant_txn_count', 'merchant_fraud_rate',
            'same_bank', 'bank_pair_fraud_rate', 'bank_pair_txn_count',
            'sender_age_risk', 'receiver_age_risk', 'age_diff',
            'network_quality', 'device_risk', 'txn_type_risk',
            'is_successful', 'is_high_value', 'is_night_time',
            'transaction type_encoded', 'merchant_category_encoded',
            'transaction_status_encoded', 'sender_age_group_encoded',
            'receiver_age_group_encoded', 'sender_state_encoded',
            'sender_bank_encoded', 'receiver_bank_encoded',
            'device_type_encoded', 'network_type_encoded'
        ]
        
        self.feature_cols = feature_cols
        return feature_cols
    
    def get_train_test_split(self, test_size=0.2, random_state=42):
        """Split data into train and test sets"""
        print("\nSplitting data into train and test sets...")
        
        X = self.df[self.feature_cols]
        y = self.df['fraud_flag']
        
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=random_state, stratify=y
        )
        
        print(f"Training set: {len(X_train)} samples ({y_train.sum()} frauds)")
        print(f"Test set: {len(X_test)} samples ({y_test.sum()} frauds)")
        print(f"Fraud rate in training: {y_train.mean():.4f}")
        print(f"Fraud rate in test: {y_test.mean():.4f}")
        
        return X_train, X_test, y_train, y_test
    
    def save_processed_data(self, output_dir):
        """Save processed data"""
        print(f"\nSaving processed data to {output_dir}...")
        os.makedirs(output_dir, exist_ok=True)
        
        # Save full processed dataframe
        self.df.to_csv(os.path.join(output_dir, 'processed_transactions.csv'), index=False)
        
        # Save feature columns list
        with open(os.path.join(output_dir, 'feature_columns.txt'), 'w') as f:
            f.write('\n'.join(self.feature_cols))
        
        print("Data saved successfully")
    
    def get_statistics(self):
        """Get data statistics for dashboard"""
        stats = {
            'total_transactions': len(self.df),
            'fraud_count': int(self.df['fraud_flag'].sum()),
            'fraud_rate': float(self.df['fraud_flag'].mean()),
            'total_amount': float(self.df['amount (INR)'].sum()),
            'avg_amount': float(self.df['amount (INR)'].mean()),
            'max_amount': float(self.df['amount (INR)'].max()),
            'min_amount': float(self.df['amount (INR)'].min()),
            'fraud_by_merchant': self.df.groupby('merchant_category')['fraud_flag'].agg(['sum', 'count']).to_dict(),
            'fraud_by_txn_type': self.df.groupby('transaction type')['fraud_flag'].agg(['sum', 'count']).to_dict(),
            'fraud_by_bank': self.df.groupby('sender_bank')['fraud_flag'].agg(['sum', 'count']).to_dict(),
        }
        return stats


def main():
    # File paths
    current_dir = os.path.dirname(os.path.abspath(__file__))
    parent_dir = os.path.dirname(current_dir)
    data_file = os.path.join(parent_dir, '../upi_transactions_2024.csv')
    output_dir = os.path.join(parent_dir, 'data')
    
    if not os.path.exists(data_file):
        print(f"Error: Data file not found at {data_file}")
        return
    
    # Initialize preprocessor
    preprocessor = DataPreprocessor(data_file)
    
    # Run preprocessing pipeline
    preprocessor.load_data()
    preprocessor.clean_data()
    preprocessor.engineer_features()
    preprocessor.encode_categorical_features()
    preprocessor.select_features()
    X_train, X_test, y_train, y_test = preprocessor.get_train_test_split()
    preprocessor.save_processed_data(output_dir)
    
    stats = preprocessor.get_statistics()
    print("\n=== Dataset Statistics ===")
    print(f"Total Transactions: {stats['total_transactions']}")
    print(f"Fraud Count: {stats['fraud_count']}")
    print(f"Fraud Rate: {stats['fraud_rate']:.2%}")
    print(f"Total Transaction Amount: ₹{stats['total_amount']:,.0f}")
    print(f"Average Transaction: ₹{stats['avg_amount']:,.0f}")
    
    return preprocessor, X_train, X_test, y_train, y_test


if __name__ == "__main__":
    main()
