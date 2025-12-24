/**
 * Dashboard Page Component
 */

import React, { useState, useEffect } from 'react';
import { Spin, Alert, Empty, Card, Row, Col, Statistic } from 'antd';
import {
  LineChart, Line, BarChart, Bar, PieChart, Pie, Cell,
  XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer
} from 'recharts';
import API from '../services/api';

const Dashboard = ({ isApiConnected }) => {
  const [dashboardData, setDashboardData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    if (isApiConnected) {
      fetchDashboardData();
    }
  }, [isApiConnected]);

  const fetchDashboardData = async () => {
    try {
      setLoading(true);
      const data = await API.getDashboard();
      setDashboardData(data);
      setError(null);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  if (!isApiConnected) {
    return <Alert message="API not connected" type="error" showIcon />;
  }

  if (loading) {
    return <Spin tip="Loading dashboard..." />;
  }

  if (error) {
    return <Alert message="Error" description={error} type="error" showIcon />;
  }

  if (!dashboardData) {
    return <Empty />;
  }

  const { summary, amount_statistics, hourly_fraud_pattern, top_fraud_merchants, device_type_fraud, network_type_fraud } = dashboardData;

  // Prepare data for charts
  const hourlyData = Object.entries(hourly_fraud_pattern || {}).map(([hour, rate]) => ({
    hour: parseInt(hour),
    fraudRate: (rate * 100).toFixed(2)
  })).sort((a, b) => a.hour - b.hour);

  const merchantData = Object.entries(top_fraud_merchants || {}).map(([name, rate]) => ({
    name,
    value: (rate * 100).toFixed(2)
  }));

  const deviceData = Object.entries(device_type_fraud || {}).map(([name, rate]) => ({
    name,
    value: parseFloat((rate * 100).toFixed(2))
  }));

  const networkData = Object.entries(network_type_fraud || {}).map(([name, rate]) => ({
    name,
    value: parseFloat((rate * 100).toFixed(2))
  }));

  console.log('Device Type Fraud Data:', device_type_fraud);
  console.log('Processed deviceData for chart:', deviceData);
  console.log('deviceData length:', deviceData.length);

  const COLORS = ['#667eea', '#764ba2', '#f093fb', '#4facfe', '#43e97b'];

  return (
    <div className="dashboard-container">
      <h2>📊 Fraud Detection Dashboard</h2>

      {/* Key Metrics */}
      <Row gutter={16} style={{ marginBottom: '20px' }}>
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic
              title="Total Transactions"
              value={summary.total_transactions}
              valueStyle={{ color: '#667eea' }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic
              title="Fraudulent Transactions"
              value={summary.fraud_transactions}
              valueStyle={{ color: '#f5222d' }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic
              title="Fraud Rate"
              value={(summary.fraud_rate * 100).toFixed(2)}
              suffix="%"
              valueStyle={{ color: '#faad14' }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic
              title="Legitimate Transactions"
              value={summary.legitimate_transactions}
              valueStyle={{ color: '#52c41a' }}
            />
          </Card>
        </Col>
      </Row>

      {/* Amount Statistics */}
      <Row gutter={16} style={{ marginBottom: '20px' }}>
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic
              title="Total Amount (₹)"
              value={amount_statistics.total.toFixed(0)}
              valueStyle={{ color: '#667eea', fontSize: '16px' }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic
              title="Avg Amount (₹)"
              value={amount_statistics.average.toFixed(0)}
              valueStyle={{ color: '#667eea', fontSize: '16px' }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic
              title="Max Amount (₹)"
              value={amount_statistics.max.toFixed(0)}
              valueStyle={{ color: '#667eea', fontSize: '16px' }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic
              title="Min Amount (₹)"
              value={amount_statistics.min.toFixed(0)}
              valueStyle={{ color: '#667eea', fontSize: '16px' }}
            />
          </Card>
        </Col>
      </Row>

      {/* Hourly Fraud Pattern */}
      <div className="chart-container">
        <h3>Hourly Fraud Pattern</h3>
        <ResponsiveContainer width="100%" height={300}>
          <LineChart data={hourlyData}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="hour" label={{ value: 'Hour of Day', position: 'insideBottomRight', offset: -5 }} />
            <YAxis label={{ value: 'Fraud Rate (%)', angle: -90, position: 'insideLeft' }} />
            <Tooltip />
            <Legend />
            <Line type="monotone" dataKey="fraudRate" stroke="#667eea" strokeWidth={2} name="Fraud Rate %" />
          </LineChart>
        </ResponsiveContainer>
      </div>

      {/* Top Fraud Merchants & Device Types */}
      <Row gutter={16}>
        <Col xs={24} md={12}>
          <div className="chart-container">
            <h3>Top Fraud Categories (Merchants)</h3>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={merchantData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="name" angle={-45} textAnchor="end" height={80} />
                <YAxis label={{ value: 'Fraud Rate (%)', angle: -90, position: 'insideLeft' }} />
                <Tooltip />
                <Bar dataKey="value" fill="#667eea" name="Fraud Rate %" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </Col>
        <Col xs={24} md={12}>
          <div className="chart-container">
            <h3>Device Type Fraud Rate</h3>
            {deviceData && deviceData.length > 0 ? (
              <ResponsiveContainer width="100%" height={300}>
                <PieChart>
                  <Pie
                    data={deviceData}
                    cx="50%"
                    cy="50%"
                    labelLine={false}
                    label={({ name, value }) => `${name}: ${value}%`}
                    outerRadius={80}
                    fill="#8884d8"
                    dataKey="value"
                  >
                    {deviceData.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                    ))}
                  </Pie>
                  <Tooltip formatter={(value) => `${value}%`} />
                </PieChart>
              </ResponsiveContainer>
            ) : (
              <Empty description="No device data available" />
            )}
          </div>
        </Col>
      </Row>

      {/* Network Type Fraud Rate */}
      <div className="chart-container">
        <h3>Network Type Fraud Rate</h3>
        <ResponsiveContainer width="100%" height={300}>
          <BarChart data={networkData}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="name" />
            <YAxis label={{ value: 'Fraud Rate (%)', angle: -90, position: 'insideLeft' }} />
            <Tooltip />
            <Bar dataKey="value" fill="#764ba2" name="Fraud Rate %" />
          </BarChart>
        </ResponsiveContainer>
      </div>

      <button onClick={fetchDashboardData} style={{ marginTop: '20px', padding: '10px 20px' }}>
        🔄 Refresh Data
      </button>
    </div>
  );
};

export default Dashboard;
