/**
 * Statistics Page Component
 */

import React, { useState, useEffect } from 'react';
import { Spin, Alert, Empty, Table, Card, Row, Col, Statistic } from 'antd';
import API from '../services/api';

const Statistics = ({ isApiConnected }) => {
  const [statistics, setStatistics] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    if (isApiConnected) {
      fetchStatistics();
    }
  }, [isApiConnected]);

  const fetchStatistics = async () => {
    try {
      setLoading(true);
      const data = await API.getStatistics();
      setStatistics(data);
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
    return <Spin tip="Loading statistics..." />;
  }

  if (error) {
    return <Alert message="Error" description={error} type="error" showIcon />;
  }

  if (!statistics) {
    return <Empty />;
  }

  // Prepare data for tables - updated to match new backend format
  const fraudByTypeData = Object.entries(statistics.fraud_by_type || {}).map(([type, metrics]) => ({
    type,
    fraudCount: metrics.fraud_count || 0,
    totalCount: metrics.total_count || 0,
    fraudRate: ((metrics.fraud_rate || 0) * 100).toFixed(2) + '%'
  }));

  const fraudByMerchantData = Object.entries(statistics.fraud_by_merchant || {}).map(([merchant, metrics]) => ({
    merchant,
    fraudCount: metrics.fraud_count || 0,
    totalCount: metrics.total_count || 0,
    fraudRate: ((metrics.fraud_rate || 0) * 100).toFixed(2) + '%'
  }));

  const fraudByBankData = Object.entries(statistics.fraud_by_bank || {}).map(([bank, metrics]) => ({
    bank,
    fraudCount: metrics.fraud_count || 0,
    totalCount: metrics.total_count || 0,
    fraudRate: ((metrics.fraud_rate || 0) * 100).toFixed(2) + '%'
  }));

  const fraudByHourData = Object.entries(statistics.fraud_by_hour || {}).map(([hour, metrics]) => ({
    hour: parseInt(hour),
    fraudCount: metrics.fraud_count || 0,
    totalCount: metrics.total_count || 0,
    fraudRate: ((metrics.fraud_rate || 0) * 100).toFixed(2) + '%'
  })).sort((a, b) => a.hour - b.hour);

  const typeColumns = [
    { title: 'Transaction Type', dataIndex: 'type', key: 'type' },
    { title: 'Fraud Count', dataIndex: 'fraudCount', key: 'fraudCount' },
    { title: 'Total Count', dataIndex: 'totalCount', key: 'totalCount' },
    { title: 'Fraud Rate', dataIndex: 'fraudRate', key: 'fraudRate' }
  ];

  const merchantColumns = [
    { title: 'Merchant Category', dataIndex: 'merchant', key: 'merchant' },
    { title: 'Fraud Count', dataIndex: 'fraudCount', key: 'fraudCount' },
    { title: 'Total Count', dataIndex: 'totalCount', key: 'totalCount' },
    { title: 'Fraud Rate', dataIndex: 'fraudRate', key: 'fraudRate' }
  ];

  const bankColumns = [
    { title: 'Bank', dataIndex: 'bank', key: 'bank' },
    { title: 'Fraud Count', dataIndex: 'fraudCount', key: 'fraudCount' },
    { title: 'Total Count', dataIndex: 'totalCount', key: 'totalCount' },
    { title: 'Fraud Rate', dataIndex: 'fraudRate', key: 'fraudRate' }
  ];

  const hourColumns = [
    { title: 'Hour of Day', dataIndex: 'hour', key: 'hour' },
    { title: 'Fraud Count', dataIndex: 'fraudCount', key: 'fraudCount' },
    { title: 'Total Count', dataIndex: 'totalCount', key: 'totalCount' },
    { title: 'Fraud Rate', dataIndex: 'fraudRate', key: 'fraudRate' }
  ];

  return (
    <div className="statistics-container">
      <h2>📈 Transaction Statistics</h2>

      {/* Key Metrics */}
      <Row gutter={16} style={{ marginBottom: '30px' }}>
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic
              title="Total Transactions"
              value={statistics.total_transactions}
              valueStyle={{ color: '#667eea' }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic
              title="Fraud Rate"
              value={(statistics.fraud_rate * 100).toFixed(2)}
              suffix="%"
              valueStyle={{ color: '#f5222d' }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic
              title="Total Amount (₹)"
              value={statistics.total_amount.toFixed(0)}
              valueStyle={{ color: '#667eea', fontSize: '16px' }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic
              title="Average Amount (₹)"
              value={statistics.avg_amount.toFixed(0)}
              valueStyle={{ color: '#667eea', fontSize: '16px' }}
            />
          </Card>
        </Col>
      </Row>

      {/* Fraud by Transaction Type */}
      <h3 className="section-title">Fraud by Transaction Type</h3>
      <div className="table-container">
        <Table
          columns={typeColumns}
          dataSource={fraudByTypeData}
          pagination={false}
          rowKey="type"
        />
      </div>

      {/* Fraud by Merchant Category */}
      <h3 className="section-title">Fraud by Merchant Category</h3>
      <div className="table-container">
        <Table
          columns={merchantColumns}
          dataSource={fraudByMerchantData}
          pagination={false}
          rowKey="merchant"
        />
      </div>

      {/* Fraud by Bank */}
      <h3 className="section-title">Fraud by Bank</h3>
      <div className="table-container">
        <Table
          columns={bankColumns}
          dataSource={fraudByBankData}
          pagination={false}
          rowKey="bank"
        />
      </div>

      {/* Fraud by Hour */}
      <h3 className="section-title">Fraud by Hour of Day</h3>
      <div className="table-container">
        <Table
          columns={hourColumns}
          dataSource={fraudByHourData}
          pagination={false}
          rowKey="hour"
          scroll={{ x: true }}
        />
      </div>

      <button onClick={fetchStatistics} style={{ marginTop: '20px', padding: '10px 20px' }}>
        🔄 Refresh Data
      </button>
    </div>
  );
};

export default Statistics;
