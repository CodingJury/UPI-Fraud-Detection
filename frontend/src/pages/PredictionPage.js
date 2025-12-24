/**
 * Prediction Page Component
 */

import React, { useState, useEffect } from 'react';
import { Form, Button, Input, Select, InputNumber, Card, Alert, Spin, Row, Col } from 'antd';
import { SendOutlined } from '@ant-design/icons';
import API from '../services/api';

const PredictionPage = ({ isApiConnected }) => {
  const [form] = Form.useForm();
  const [loading, setLoading] = useState(false);
  const [prediction, setPrediction] = useState(null);
  const [error, setError] = useState(null);
  const [supportedFeatures, setSupportedFeatures] = useState(null);

  useEffect(() => {
    if (isApiConnected) {
      fetchSupportedFeatures();
    }
  }, [isApiConnected]);

  const fetchSupportedFeatures = async () => {
    try {
      const features = await API.getSupportedFeatures();
      setSupportedFeatures(features);
    } catch (err) {
      console.error('Failed to fetch features:', err);
    }
  };

  const handlePredict = async (values) => {
    try {
      setLoading(true);
      setError(null);

      const result = await API.predictFraud(values);
      setPrediction(result);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const getRiskColor = (riskLevel) => {
    switch (riskLevel) {
      case 'LOW':
        return '#52c41a';
      case 'MEDIUM':
        return '#faad14';
      case 'HIGH':
        return '#ff7a45';
      case 'CRITICAL':
        return '#f5222d';
      default:
        return '#667eea';
    }
  };

  if (!isApiConnected) {
    return <Alert message="API not connected" type="error" showIcon />;
  }

  return (
    <div className="prediction-container">
      <h2>🔍 Fraud Detection Prediction</h2>
      <p>Enter transaction details to predict fraud probability and risk level.</p>

      <Row gutter={16}>
        {/* Input Form */}
        <Col xs={24} md={12}>
          <div className="form-card">
            <h3>Transaction Details</h3>
            <Form
              form={form}
              layout="vertical"
              onFinish={handlePredict}
              autoComplete="off"
            >
              <Form.Item
                name="amount (INR)"
                label="Transaction Amount (₹)"
                rules={[{ required: true, message: 'Please enter amount' }]}
              >
                <InputNumber min={0} placeholder="e.g., 1000" style={{ width: '100%' }} />
              </Form.Item>

              <Form.Item
                name="transaction type"
                label="Transaction Type"
                rules={[{ required: true }]}
              >
                <Select placeholder="Select transaction type">
                  <Select.Option value="P2P">P2P</Select.Option>
                  <Select.Option value="P2M">P2M</Select.Option>
                  <Select.Option value="Bill Payment">Bill Payment</Select.Option>
                  <Select.Option value="Recharge">Recharge</Select.Option>
                </Select>
              </Form.Item>

              <Form.Item
                name="merchant_category"
                label="Merchant Category"
                rules={[{ required: true }]}
              >
                <Select placeholder="Select category">
                  <Select.Option value="Grocery">Grocery</Select.Option>
                  <Select.Option value="Food">Food</Select.Option>
                  <Select.Option value="Entertainment">Entertainment</Select.Option>
                  <Select.Option value="Fuel">Fuel</Select.Option>
                  <Select.Option value="Transport">Transport</Select.Option>
                  <Select.Option value="Shopping">Shopping</Select.Option>
                  <Select.Option value="Healthcare">Healthcare</Select.Option>
                  <Select.Option value="Utilities">Utilities</Select.Option>
                  <Select.Option value="Other">Other</Select.Option>
                </Select>
              </Form.Item>

              <Form.Item
                name="hour_of_day"
                label="Hour of Day"
                rules={[{ required: true }]}
              >
                <InputNumber min={0} max={23} placeholder="0-23" />
              </Form.Item>

              <Form.Item
                name="device_type"
                label="Device Type"
                rules={[{ required: true }]}
              >
                <Select placeholder="Select device">
                  <Select.Option value="Android">Android</Select.Option>
                  <Select.Option value="iOS">iOS</Select.Option>
                  <Select.Option value="Web">Web</Select.Option>
                </Select>
              </Form.Item>

              <Form.Item
                name="network_type"
                label="Network Type"
                rules={[{ required: true }]}
              >
                <Select placeholder="Select network">
                  <Select.Option value="5G">5G</Select.Option>
                  <Select.Option value="4G">4G</Select.Option>
                  <Select.Option value="3G">3G</Select.Option>
                  <Select.Option value="WiFi">WiFi</Select.Option>
                </Select>
              </Form.Item>

              <Form.Item
                name="sender_bank"
                label="Sender Bank"
                rules={[{ required: true }]}
              >
                <Select placeholder="Select bank">
                  <Select.Option value="SBI">SBI</Select.Option>
                  <Select.Option value="HDFC">HDFC</Select.Option>
                  <Select.Option value="ICICI">ICICI</Select.Option>
                  <Select.Option value="Axis">Axis</Select.Option>
                  <Select.Option value="Kotak">Kotak</Select.Option>
                  <Select.Option value="Yes Bank">Yes Bank</Select.Option>
                  <Select.Option value="IndusInd">IndusInd</Select.Option>
                  <Select.Option value="PNB">PNB</Select.Option>
                </Select>
              </Form.Item>

              <Form.Item
                name="receiver_bank"
                label="Receiver Bank"
                rules={[{ required: true }]}
              >
                <Select placeholder="Select bank">
                  <Select.Option value="SBI">SBI</Select.Option>
                  <Select.Option value="HDFC">HDFC</Select.Option>
                  <Select.Option value="ICICI">ICICI</Select.Option>
                  <Select.Option value="Axis">Axis</Select.Option>
                  <Select.Option value="Kotak">Kotak</Select.Option>
                  <Select.Option value="Yes Bank">Yes Bank</Select.Option>
                  <Select.Option value="IndusInd">IndusInd</Select.Option>
                  <Select.Option value="PNB">PNB</Select.Option>
                </Select>
              </Form.Item>

              <Form.Item
                name="sender_age_group"
                label="Sender Age Group"
                rules={[{ required: true }]}
              >
                <Select placeholder="Select age group">
                  <Select.Option value="18-25">18-25</Select.Option>
                  <Select.Option value="26-35">26-35</Select.Option>
                  <Select.Option value="36-45">36-45</Select.Option>
                  <Select.Option value="46-55">46-55</Select.Option>
                  <Select.Option value="56+">56+</Select.Option>
                </Select>
              </Form.Item>

              <Form.Item
                name="is_weekend"
                label="Is Weekend"
                rules={[{ required: true }]}
              >
                <Select placeholder="Select">
                  <Select.Option value={0}>No</Select.Option>
                  <Select.Option value={1}>Yes</Select.Option>
                </Select>
              </Form.Item>

              <Form.Item>
                <Button
                  type="primary"
                  htmlType="submit"
                  loading={loading}
                  icon={<SendOutlined />}
                  block
                  style={{ backgroundColor: '#667eea' }}
                >
                  Predict Fraud
                </Button>
              </Form.Item>
            </Form>
          </div>
        </Col>

        {/* Results */}
        <Col xs={24} md={12}>
          {error && <Alert message="Error" description={error} type="error" showIcon style={{ marginBottom: '20px' }} />}

          {loading && <Spin tip="Analyzing transaction..." />}

          {prediction && !loading && (
            <div className="result-card">
              <h3>Prediction Result</h3>

              <div className="result-row">
                <span className="result-label">Fraud Probability:</span>
                <span className="result-value">
                  {(prediction.fraud_probability * 100).toFixed(2)}%
                </span>
              </div>

              <div className="result-row">
                <span className="result-label">Risk Level:</span>
                <span
                  style={{
                    padding: '8px 16px',
                    borderRadius: '4px',
                    backgroundColor: getRiskColor(prediction.risk_level),
                    color: 'white',
                    fontWeight: 'bold'
                  }}
                >
                  {prediction.risk_level}
                </span>
              </div>

              <div className="result-row">
                <span className="result-label">Prediction:</span>
                <span className="result-value">
                  {prediction.prediction === 1 ? '⚠️ FRAUD' : '✅ LEGITIMATE'}
                </span>
              </div>

              <div className="result-row">
                <span className="result-label">Timestamp:</span>
                <span>{new Date(prediction.timestamp).toLocaleString()}</span>
              </div>

              {/* Prediction Explanation */}
              <div style={{ marginTop: '20px', padding: '15px', backgroundColor: '#f5f5f5', borderRadius: '4px' }}>
                <h4>📊 Interpretation:</h4>
                {prediction.risk_level === 'CRITICAL' && (
                  <p>This transaction has a very high fraud probability. It is recommended to block or verify this transaction immediately.</p>
                )}
                {prediction.risk_level === 'HIGH' && (
                  <p>This transaction has a high fraud probability. Review this transaction carefully before processing.</p>
                )}
                {prediction.risk_level === 'MEDIUM' && (
                  <p>This transaction has moderate fraud risk. Monitor this transaction for suspicious patterns.</p>
                )}
                {prediction.risk_level === 'LOW' && (
                  <p>This transaction has low fraud probability and appears to be legitimate.</p>
                )}
              </div>
            </div>
          )}

          {!prediction && !loading && !error && (
            <Card style={{ textAlign: 'center', padding: '40px' }}>
              <p style={{ color: '#999' }}>
                Fill in the transaction details and click "Predict Fraud" to analyze the transaction.
              </p>
            </Card>
          )}
        </Col>
      </Row>
    </div>
  );
};

export default PredictionPage;
