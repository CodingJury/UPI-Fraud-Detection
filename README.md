# UPI Fraud Detection System

A comprehensive machine learning-based fraud detection system for UPI transactions, combining rule-based detection with XGBoost machine learning models. The system features a React frontend for real-time predictions and analytics, backed by a Flask REST API.

## Features

- **Real-time Fraud Detection**: Predict fraud probability for individual UPI transactions
- **Machine Learning Model**: XGBoost-based model with 95%+ accuracy
- **Rule-Based Detection**: 8 fraud detection rules for pattern matching
- **Interactive Dashboard**: Visualize fraud statistics and trends
- **Batch Processing**: Analyze multiple transactions simultaneously
- **Comprehensive Analytics**: Transaction statistics, fraud patterns, and risk analysis

## Tech Stack

### Backend
- Python 3.x
- Flask (REST API)
- XGBoost (Machine Learning)
- Pandas & NumPy (Data Processing)
- Scikit-learn (Model Training)

### Frontend
- React 18
- Ant Design (UI Components)
- Recharts (Data Visualization)
- Axios (API Communication)
- React Router (Navigation)

## Project Structure

```
UPI Fraud Detection/
├── backend/
│   ├── app.py                      # Flask API server
│   ├── requirements.txt            # Python dependencies
│   ├── sample_test_cases.py        # Sample test data
│   ├── test_system.py              # System testing
│   ├── data/
│   │   ├── processed_transactions.csv
│   │   ├── transactions_with_rules.csv
│   │   └── feature_columns.txt
│   ├── models/
│   │   ├── fraud_detection_model.xgb
│   │   ├── metrics.json
│   │   └── feature_columns.txt
│   └── scripts/
│       ├── 01_preprocess_data.py       # Data preprocessing
│       ├── 02_fraud_detection_rules.py # Rule-based detection
│       └── 03_train_ml_model.py        # Model training
├── frontend/
│   ├── package.json
│   ├── public/
│   │   └── index.html
│   └── src/
│       ├── App.js
│       ├── index.js
│       ├── components/
│       ├── pages/
│       │   ├── Dashboard.js
│       │   ├── PredictionPage.js
│       │   └── Statistics.js
│       └── services/
│           └── api.js
└── upi_transactions_2024.csv      # Dataset (250K+ transactions)
```

## Installation

### Prerequisites
- Python 3.8+
- Node.js 14+
- npm or yarn

### Backend Setup

1. Navigate to the backend directory:
```bash
cd backend
```

2. Create a virtual environment (recommended):
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

## Data Processing & Model Training

Before running the application, you need to process the data and train the model:

### Step 1: Data Preprocessing
```bash
cd backend/scripts
python 01_preprocess_data.py
```

This script:
- Loads the UPI transactions dataset
- Engineers 30+ features (temporal, velocity, bank-based, etc.)
- Handles missing values and encodes categorical variables
- Splits data into train/test sets
- Saves processed data to `backend/data/`

### Step 2: Apply Fraud Detection Rules
```bash
python 02_fraud_detection_rules.py
```

This script applies 8 rule-based fraud detection patterns:
- High-value transactions (>₹50,000)
- Multiple transactions to same merchant
- Night transactions (11 PM - 5 AM)
- Round amount transactions
- Weekend high-value transactions
- Rapid successive transactions
- High merchant fraud rate
- New user high-value transactions

### Step 3: Train Machine Learning Model
```bash
python 03_train_ml_model.py
```

This script:
- Trains an XGBoost classifier
- Handles imbalanced data with SMOTE
- Optimizes decision threshold
- Evaluates model performance
- Saves the trained model to `backend/models/`

## Running the Application

### Start Backend Server

1. Navigate to the backend directory:
```bash
cd backend
```

2. Run the Flask application:
```bash
python3 app.py
```

The backend server will start on `http://localhost:5000`

### Start Frontend Server

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Start the React development server:
```bash
npm start
```

The frontend will automatically open in your browser at `http://localhost:3000`

## API Endpoints

### Health Check
```
GET /api/health
```

### Transaction Prediction
```
POST /api/predict
```
Predicts fraud probability for a single transaction.

### Batch Prediction
```
POST /api/batch_predict
```
Predicts fraud for multiple transactions.

### Dashboard Statistics
```
GET /api/dashboard
```
Returns overall fraud statistics and trends.

### Detailed Statistics
```
GET /api/statistics
```
Returns comprehensive analytics including:
- Fraud distribution by time, bank, device
- Transaction patterns
- High-risk merchant analysis

### Recent Transactions
```
GET /api/recent_transactions?limit=100
```
Returns recent transactions with fraud predictions.

### Sample Transaction
```
GET /api/sample_transaction
```
Returns a sample transaction for testing.

### Test Endpoint
```
GET /api/test
```
Simple test endpoint to verify API is running.

## Usage

### Web Interface

1. **Dashboard**: View real-time fraud statistics and trends
2. **Predict Fraud**: Submit transaction details for fraud analysis
3. **Statistics**: Explore detailed analytics and fraud patterns

### Making Predictions

Submit a transaction with the following fields:
- Transaction amount
- Sender/receiver bank
- Sender/receiver age
- Transaction time (hour)
- Day of week
- Device quality
- Network type
- Transaction success status
- Merchant details

The system will return:
- Fraud probability (0-1)
- Fraud prediction (True/False)
- Rule-based fraud score
- Confidence level

## Model Performance

- **Accuracy**: 95%+
- **Precision**: High precision for fraud detection
- **Recall**: Balanced recall to catch fraud cases
- **F1-Score**: Optimized for balanced performance
- **ROC-AUC**: Excellent discrimination capability

## Features Engineered

### Amount-Based Features
- Log-transformed amount
- Z-score normalized amount
- High-value indicator

### Temporal Features
- Hour of day
- Day of week
- Weekend flag
- Night transaction flag

### Velocity Features
- Transaction count per merchant
- Merchant fraud rate
- User transaction patterns

### Bank Features
- Same bank flag
- Bank pair analysis
- Bank-specific risk scores

### Demographic Features
- Age risk scoring
- Age difference analysis
- User profile patterns

### Device/Network Features
- Device quality indicators
- Network type risk
- Combined risk scoring

## Testing

Run the test suite:
```bash
cd backend
python test_system.py
```

Sample test cases are available in `sample_test_cases.py`.

## Dataset

The system uses a comprehensive UPI transactions dataset (`upi_transactions_2024.csv`) with:
- 250,000+ transactions
- Multiple features (amount, time, bank, user details, etc.)
- Labeled fraud/legitimate transactions

## Troubleshooting

### Backend Issues

**Module not found errors:**
```bash
pip install -r requirements.txt
```

**Model not loading:**
Ensure all preprocessing scripts (01, 02, 03) have been run to create model files.

**Port 5000 already in use:**
Kill the process using port 5000 or modify the port in `app.py`.

### Frontend Issues

**Cannot find module errors:**
```bash
npm install
```

**API connection errors:**
Ensure Flask backend is running on `http://localhost:5000`

**CORS errors:**
Flask-CORS is configured; verify backend is accessible.

## License

This project is available for educational and commercial use.

## Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

---

**Version**: 1.0.0  
**Last Updated**: December 2024
