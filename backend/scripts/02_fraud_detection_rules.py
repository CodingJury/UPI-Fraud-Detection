"""
Step 2: Rule-Based Fraud Detection Engine
This script applies domain-specific rules to detect fraudulent patterns
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from collections import defaultdict

class FraudDetectionRules:
    def __init__(self, df):
        self.df = df.copy()
        self.fraud_scores = pd.DataFrame(index=df.index)
        self.fraud_scores['rule_triggered'] = [[] for _ in range(len(df))]
        self.fraud_scores['fraud_score'] = 0.0
        self.rule_weights = {
            'high_amount': 0.15,
            'velocity_check': 0.20,
            'unusual_time': 0.10,
            'network_anomaly': 0.10,
            'geographic_anomaly': 0.15,
            'merchant_anomaly': 0.15,
            'device_anomaly': 0.10,
            'failed_transaction': 0.05
        }
    
    def rule_high_amount(self, threshold_percentile=95):
        """
        Rule 1: Flag transactions with unusually high amounts
        High-value transactions have higher fraud risk
        """
        threshold = self.df['amount (INR)'].quantile(threshold_percentile / 100)
        rule_triggered = self.df['amount (INR)'] > threshold
        
        fraud_score = np.where(
            rule_triggered,
            0.5 + (self.df['amount (INR)'] - threshold) / (self.df['amount (INR)'].max() - threshold) * 0.5,
            0
        )
        
        self._update_score('high_amount', rule_triggered, fraud_score)
        print(f"✓ High Amount Rule: {rule_triggered.sum()} transactions flagged (threshold: ₹{threshold:,.0f})")
    
    def rule_velocity_check(self, time_window_hours=24, max_transactions=10):
        """
        Rule 2: Velocity checking - detect multiple transactions in short time
        """
        self.df['datetime'] = pd.to_datetime(self.df['timestamp'])
        
        rule_triggered = pd.Series(False, index=self.df.index)
        fraud_score = pd.Series(0.0, index=self.df.index)
        
        # Group by sender
        for sender, group in self.df.groupby('sender_bank'):
            for idx, row in group.iterrows():
                time_window_start = row['datetime'] - timedelta(hours=time_window_hours)
                time_window_end = row['datetime']
                
                # Count transactions in time window
                txns_in_window = group[
                    (group['datetime'] >= time_window_start) & 
                    (group['datetime'] <= time_window_end)
                ]
                
                if len(txns_in_window) > max_transactions:
                    rule_triggered.loc[idx] = True
                    # Score based on how much exceeds threshold
                    excess = (len(txns_in_window) - max_transactions) / max_transactions
                    fraud_score.loc[idx] = min(excess * 0.5, 1.0)
        
        self._update_score('velocity_check', rule_triggered, fraud_score)
        print(f"✓ Velocity Check Rule: {rule_triggered.sum()} transactions flagged")
    
    def rule_unusual_time(self, high_risk_hours=[0, 1, 2, 3, 4, 5]):
        """
        Rule 3: Flag transactions at unusual times (late night/early morning)
        """
        rule_triggered = self.df['hour_of_day'].isin(high_risk_hours)
        fraud_score = np.where(rule_triggered, 0.3, 0)
        
        self._update_score('unusual_time', rule_triggered, fraud_score)
        print(f"✓ Unusual Time Rule: {rule_triggered.sum()} transactions flagged")
    
    def rule_network_anomaly(self):
        """
        Rule 4: Flag transactions with low network quality
        WiFi and 3G have higher fraud risk compared to 4G/5G
        """
        risky_networks = ['WiFi', '3G']
        rule_triggered = self.df['network_type'].isin(risky_networks)
        fraud_score = np.where(rule_triggered, 0.25, 0)
        
        self._update_score('network_anomaly', rule_triggered, fraud_score)
        print(f"✓ Network Anomaly Rule: {rule_triggered.sum()} transactions flagged")
    
    def rule_geographic_anomaly(self):
        """
        Rule 5: Flag cross-state transfers (geographic anomaly)
        """
        rule_triggered = self.df['sender_state'] != self.df['sender_state']  # Modified for logic
        
        # Get all unique sender states for comparison
        rule_triggered = ~self.df['sender_state'].isin(self.df['sender_state'].value_counts().head(3).index)
        fraud_score = np.where(rule_triggered, 0.2, 0)
        
        self._update_score('geographic_anomaly', rule_triggered, fraud_score)
        print(f"✓ Geographic Anomaly Rule: {rule_triggered.sum()} transactions flagged")
    
    def rule_merchant_anomaly(self):
        """
        Rule 6: Flag transactions with merchants that have high fraud rate
        """
        merchant_fraud_rates = self.df.groupby('merchant_category')['fraud_flag'].mean()
        high_fraud_merchants = merchant_fraud_rates[merchant_fraud_rates > merchant_fraud_rates.median()].index
        
        rule_triggered = self.df['merchant_category'].isin(high_fraud_merchants)
        fraud_score = np.where(
            rule_triggered,
            self.df['merchant_category'].map(merchant_fraud_rates),
            0
        )
        
        self._update_score('merchant_anomaly', rule_triggered, fraud_score)
        print(f"✓ Merchant Anomaly Rule: {rule_triggered.sum()} transactions flagged")
    
    def rule_device_anomaly(self):
        """
        Rule 7: Flag transactions with Web-based devices (higher fraud risk)
        """
        rule_triggered = self.df['device_type'] == 'Web'
        fraud_score = np.where(rule_triggered, 0.3, 0)
        
        self._update_score('device_anomaly', rule_triggered, fraud_score)
        print(f"✓ Device Anomaly Rule: {rule_triggered.sum()} transactions flagged")
    
    def rule_failed_transaction(self):
        """
        Rule 8: Flag failed transactions (potential fraud attempts)
        """
        rule_triggered = self.df['transaction_status'] != 'SUCCESS'
        fraud_score = np.where(rule_triggered, 0.15, 0)
        
        self._update_score('failed_transaction', rule_triggered, fraud_score)
        print(f"✓ Failed Transaction Rule: {rule_triggered.sum()} transactions flagged")
    
    def _update_score(self, rule_name, rule_triggered, fraud_score):
        """Update fraud score based on rule"""
        weight = self.rule_weights.get(rule_name, 0.1)
        
        # Update triggered rules list
        for idx in self.df.index:
            if rule_triggered.iloc[idx]:
                if not isinstance(self.fraud_scores.loc[idx, 'rule_triggered'], list):
                    self.fraud_scores.loc[idx, 'rule_triggered'] = []
                self.fraud_scores.loc[idx, 'rule_triggered'].append(rule_name)
        
        # Update fraud score
        self.fraud_scores['fraud_score'] += fraud_score * weight
    
    def get_risk_level(self, score):
        """Convert fraud score to risk level"""
        if score < 0.3:
            return 'LOW'
        elif score < 0.6:
            return 'MEDIUM'
        elif score < 0.8:
            return 'HIGH'
        else:
            return 'CRITICAL'
    
    def apply_all_rules(self):
        """Apply all fraud detection rules"""
        print("\n=== Applying Fraud Detection Rules ===\n")
        
        self.rule_high_amount()
        self.rule_velocity_check()
        self.rule_unusual_time()
        self.rule_network_anomaly()
        self.rule_geographic_anomaly()
        self.rule_merchant_anomaly()
        self.rule_device_anomaly()
        self.rule_failed_transaction()
        
        # Normalize fraud score to [0, 1]
        max_score = self.fraud_scores['fraud_score'].max()
        if max_score > 0:
            self.fraud_scores['fraud_score'] = self.fraud_scores['fraud_score'] / max_score
        
        # Add risk level
        self.fraud_scores['risk_level'] = self.fraud_scores['fraud_score'].apply(self.get_risk_level)
        
        return self.fraud_scores
    
    def get_summary(self):
        """Get summary of fraud detection results"""
        summary = {
            'total_transactions': len(self.fraud_scores),
            'low_risk': (self.fraud_scores['risk_level'] == 'LOW').sum(),
            'medium_risk': (self.fraud_scores['risk_level'] == 'MEDIUM').sum(),
            'high_risk': (self.fraud_scores['risk_level'] == 'HIGH').sum(),
            'critical_risk': (self.fraud_scores['risk_level'] == 'CRITICAL').sum(),
            'avg_fraud_score': float(self.fraud_scores['fraud_score'].mean()),
            'rule_frequency': {}
        }
        
        # Count rule frequency
        for rules_list in self.fraud_scores['rule_triggered']:
            if isinstance(rules_list, list):
                for rule in rules_list:
                    summary['rule_frequency'][rule] = summary['rule_frequency'].get(rule, 0) + 1
        
        return summary


def main():
    import os
    import sys
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    
    # Load processed data
    current_dir = os.path.dirname(os.path.abspath(__file__))
    parent_dir = os.path.dirname(current_dir)
    data_file = os.path.join(parent_dir, 'data/processed_transactions.csv')
    
    if not os.path.exists(data_file):
        print(f"Error: Processed data not found. Run 01_preprocess_data.py first")
        return
    
    df = pd.read_csv(data_file)
    
    # Apply fraud detection rules
    rules_engine = FraudDetectionRules(df)
    fraud_scores = rules_engine.apply_all_rules()
    
    # Save results
    output_df = pd.concat([df, fraud_scores], axis=1)
    output_df.to_csv(os.path.join(parent_dir, 'data/transactions_with_rules.csv'), index=False)
    
    # Print summary
    summary = rules_engine.get_summary()
    print("\n=== Rule-Based Detection Summary ===")
    print(f"Total Transactions: {summary['total_transactions']}")
    print(f"Low Risk: {summary['low_risk']}")
    print(f"Medium Risk: {summary['medium_risk']}")
    print(f"High Risk: {summary['high_risk']}")
    print(f"Critical Risk: {summary['critical_risk']}")
    print(f"Average Fraud Score: {summary['avg_fraud_score']:.4f}")
    print("\nRule Frequency:")
    for rule, count in sorted(summary['rule_frequency'].items(), key=lambda x: x[1], reverse=True):
        print(f"  {rule}: {count}")


if __name__ == "__main__":
    main()
