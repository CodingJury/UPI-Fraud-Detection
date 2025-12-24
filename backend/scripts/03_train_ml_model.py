"""
Step 3: Machine Learning Model Training and Validation
This script trains an ML model for fraud detection using XGBoost
"""

import pandas as pd
import numpy as np
from sklearn.metrics import (
    classification_report, confusion_matrix, roc_auc_score, 
    roc_curve, precision_recall_curve, f1_score, accuracy_score
)
from sklearn.preprocessing import StandardScaler
from imblearn.over_sampling import SMOTE
import xgboost as xgb
import joblib
import os
import sys
import matplotlib.pyplot as plt

class FraudDetectionModel:
    def __init__(self):
        self.model = None
        self.scaler = None
        self.feature_cols = None
        self.metrics = {}
        
    def load_training_data(self, data_path, feature_cols_path):
        """Load preprocessed training data"""
        print("Loading training data...")
        
        df = pd.read_csv(data_path)
        
        with open(feature_cols_path, 'r') as f:
            self.feature_cols = [line.strip() for line in f.readlines()]
        
        X = df[self.feature_cols].fillna(0)
        # Ensure all columns are numeric
        X = X.astype(float)
        y = df['fraud_flag']
        
        print(f"Features: {len(self.feature_cols)}")
        print(f"Samples: {len(X)}")
        print(f"Fraud rate: {y.mean():.2%}")
        
        return X, y
    
    def scale_features(self, X_train, X_test):
        """Scale features using StandardScaler"""
        print("Scaling features...")
        
        self.scaler = StandardScaler()
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        return X_train_scaled, X_test_scaled
    
    def train_xgboost(self, X_train, y_train, X_test, y_test):
        """Train XGBoost model with scale_pos_weight for class imbalance"""
        print("\nApplying class weight adjustment for imbalance...")
        
        # Scale features first
        X_train_scaled, X_test_scaled = self.scale_features(X_train, X_test)
        
        print(f"Training set size: {len(X_train)}")
        print(f"Original fraud rate: {y_train.mean():.2%}")
        
        # Calculate scale_pos_weight for class imbalance
        fraud_count = y_train.sum()
        non_fraud_count = len(y_train) - fraud_count
        scale_pos_weight = non_fraud_count / fraud_count
        
        print(f"Scale pos weight: {scale_pos_weight:.2f}")
        
        print("\nTraining XGBoost model...")
        
        # XGBoost parameters optimized for fraud detection
        params = {
            'objective': 'binary:logistic',
            'max_depth': 5,
            'learning_rate': 0.1,
            'subsample': 0.9,
            'colsample_bytree': 0.9,
            'min_child_weight': 2,
            'reg_lambda': 0.5,
            'reg_alpha': 0.1,
            'scale_pos_weight': scale_pos_weight,  # Handle class imbalance without SMOTE
            'random_state': 42,
            'n_jobs': -1,
            'eval_metric': 'logloss'
        }
        
        # Create DMatrix
        dtrain = xgb.DMatrix(X_train_scaled, label=y_train)
        dtest = xgb.DMatrix(X_test_scaled, label=y_test)
        
        # Train with early stopping
        evals_result = {}
        self.model = xgb.train(
            params,
            dtrain,
            num_boost_round=1000,
            evals=[(dtrain, 'train'), (dtest, 'test')],
            evals_result=evals_result,
            early_stopping_rounds=100,
            verbose_eval=50
        )
        
        print(f"✓ Model trained with {self.model.best_iteration + 1} rounds")
        
        return self.model
    
    def evaluate_model(self, X_test, y_test):
        """Evaluate model performance"""
        print("\nEvaluating model...")
        
        # Get predictions
        X_test_scaled = self.scaler.transform(X_test)
        dtest = xgb.DMatrix(X_test_scaled)
        y_pred_proba = self.model.predict(dtest)
        
        # Find optimal threshold using ROC curve (Youden's J statistic)
        fpr, tpr, thresholds = roc_curve(y_test, y_pred_proba)
        
        # Calculate Youden's J statistic: TPR - FPR
        j_scores = tpr - fpr
        optimal_idx = np.argmax(j_scores)
        optimal_threshold = thresholds[optimal_idx]
        
        # If optimal threshold is too low (model predicting too many frauds), adjust it
        # Use a more conservative approach: find threshold where precision is good
        precisions, recalls, thresholds_pr = precision_recall_curve(y_test, y_pred_proba)
        
        # Find threshold where we have good balance between precision and recall
        f1_scores = []
        for p, r in zip(precisions, recalls):
            if p + r == 0:
                f1_scores.append(0)
            else:
                f1_scores.append(2 * (p * r) / (p + r))
        
        best_f1_idx = np.argmax(f1_scores)
        best_f1_threshold = thresholds_pr[best_f1_idx] if best_f1_idx < len(thresholds_pr) else 0.5
        
        # Use the threshold that maximizes F1-score on precision-recall curve
        optimal_threshold = max(best_f1_threshold, 0.3)  # Ensure minimum threshold of 0.3
        
        print(f"Optimal threshold (Youden): {thresholds[optimal_idx]:.6f}")
        print(f"Best F1 threshold: {best_f1_threshold:.6f}")
        print(f"Final threshold used: {optimal_threshold:.6f}")
        
        y_pred = (y_pred_proba > optimal_threshold).astype(int)
        
        # Calculate metrics
        accuracy = accuracy_score(y_test, y_pred)
        roc_auc = roc_auc_score(y_test, y_pred_proba)
        f1 = f1_score(y_test, y_pred)
        
        self.metrics = {
            'accuracy': accuracy,
            'roc_auc': roc_auc,
            'f1_score': f1,
            'optimal_threshold': optimal_threshold,
            'confusion_matrix': confusion_matrix(y_test, y_pred).tolist(),
            'classification_report': classification_report(y_test, y_pred, output_dict=True)
        }
        
        print(f"\n=== Model Performance ===")
        print(f"Accuracy: {accuracy:.4f}")
        print(f"ROC-AUC: {roc_auc:.4f}")
        print(f"F1-Score: {f1:.4f}")
        print("\nClassification Report:")
        print(classification_report(y_test, y_pred, target_names=['Non-Fraud', 'Fraud']))
        print("\nConfusion Matrix:")
        print(confusion_matrix(y_test, y_pred))
        
        return y_pred, y_pred_proba
    
    def get_feature_importance(self, top_n=20):
        """Get feature importance from model"""
        print(f"\nTop {top_n} Important Features:")
        
        importance = self.model.get_score(importance_type='weight')
        importance_df = pd.DataFrame({
            'feature': [self.feature_cols[int(f.split('f')[1])] for f in importance.keys()],
            'importance': importance.values()
        }).sort_values('importance', ascending=False)
        
        print(importance_df.head(top_n).to_string(index=False))
        
        return importance_df
    
    def save_model(self, model_dir):
        """Save model and related artifacts"""
        print(f"\nSaving model to {model_dir}...")
        
        os.makedirs(model_dir, exist_ok=True)
        
        # Save XGBoost model
        self.model.save_model(os.path.join(model_dir, 'fraud_detection_model.xgb'))
        
        # Save scaler
        joblib.dump(self.scaler, os.path.join(model_dir, 'scaler.pkl'))
        
        # Save feature columns
        with open(os.path.join(model_dir, 'feature_columns.txt'), 'w') as f:
            f.write('\n'.join(self.feature_cols))
        
        # Save metrics with proper type conversion
        import json
        metrics_to_save = {
            'accuracy': float(self.metrics['accuracy']),
            'roc_auc': float(self.metrics['roc_auc']),
            'f1_score': float(self.metrics['f1_score']),
            'optimal_threshold': float(self.metrics.get('optimal_threshold', 0.5)),
            'confusion_matrix': self.metrics['confusion_matrix'],
            'classification_report': {k: {k2: float(v2) for k2, v2 in v.items() if not isinstance(v2, str)} if isinstance(v, dict) else v for k, v in self.metrics['classification_report'].items()}
        }
        
        with open(os.path.join(model_dir, 'metrics.json'), 'w') as f:
            json.dump(metrics_to_save, f, indent=2)
        
        print("✓ Model saved successfully")
    
    def predict(self, X):
        """Make predictions on new data"""
        X_scaled = self.scaler.transform(X)
        dtest = xgb.DMatrix(X_scaled)
        y_pred_proba = self.model.predict(dtest)
        
        # Use optimal threshold from metrics if available
        threshold = self.metrics.get('optimal_threshold', 0.5)
        y_pred = (y_pred_proba > threshold).astype(int)
        
        return y_pred, y_pred_proba


def main():
    # Paths
    current_dir = os.path.dirname(os.path.abspath(__file__))
    parent_dir = os.path.dirname(current_dir)
    data_dir = os.path.join(parent_dir, 'data')
    model_dir = os.path.join(parent_dir, 'models')
    
    processed_data_path = os.path.join(data_dir, 'processed_transactions.csv')
    feature_cols_path = os.path.join(data_dir, 'feature_columns.txt')
    
    if not os.path.exists(processed_data_path):
        print("Error: Processed data not found. Run 01_preprocess_data.py first")
        return
    
    # Load data
    model = FraudDetectionModel()
    X, y = model.load_training_data(processed_data_path, feature_cols_path)
    
    # Split data
    from sklearn.model_selection import train_test_split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    # Train model
    model.train_xgboost(X_train, y_train, X_test, y_test)
    
    # Evaluate
    y_pred, y_pred_proba = model.evaluate_model(X_test, y_test)
    
    # Feature importance
    model.get_feature_importance()
    
    # Save model
    model.save_model(model_dir)


if __name__ == "__main__":
    main()
