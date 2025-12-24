/**
 * Main App Component
 */

import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, Link } from 'react-router-dom';
import { Layout, Menu, Alert, Spin } from 'antd';
import {
  DashboardOutlined,
  FileTextOutlined,
  BarChartOutlined,
  HomeOutlined
} from '@ant-design/icons';
import Dashboard from './pages/Dashboard';
import PredictionPage from './pages/PredictionPage';
import Statistics from './pages/Statistics';
import API from './services/api';
import './App.css';

const { Header, Content, Footer } = Layout;

function App() {
  const [isApiConnected, setIsApiConnected] = useState(false);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    // Check API connection on app load
    const checkConnection = async () => {
      try {
        await API.health();
        setIsApiConnected(true);
        setError(null);
      } catch (err) {
        setIsApiConnected(false);
        setError('Unable to connect to backend server. Please ensure the Flask server is running.');
      } finally {
        setIsLoading(false);
      }
    };

    checkConnection();
  }, []);

  if (isLoading) {
    return (
      <div className="loading-container">
        <Spin size="large" tip="Connecting to backend..." />
      </div>
    );
  }

  return (
    <Router>
      <Layout style={{ minHeight: '100vh' }}>
        <Header className="header" style={{ boxShadow: '5px 5px 15px #888888' }}>
          <div className="logo">
            <h1>🛡️ UPI Fraud Detection System</h1>
          </div>
          <Menu
            theme="light"
            mode="horizontal"
            defaultSelectedKeys={['home']}
            style={{ flex: 1, minWidth: 0, marginInline: 10 }}
          >
            <Menu.Item key="home" icon={<HomeOutlined />}>
              <Link to="/">Home</Link>
            </Menu.Item>
            <Menu.Item key="dashboard" icon={<DashboardOutlined />}>
              <Link to="/dashboard">Dashboard</Link>
            </Menu.Item>
            <Menu.Item key="predict" icon={<FileTextOutlined />}>
              <Link to="/predict">Predict Fraud</Link>
            </Menu.Item>
            <Menu.Item key="statistics" icon={<BarChartOutlined />}>
              <Link to="/statistics">Statistics</Link>
            </Menu.Item>
          </Menu>
          <div className="status-indicator">
            {isApiConnected ? (
              <span style={{ color: '#52c41a' }}>● Connected</span>
            ) : (
              <span style={{ color: '#ff4d4f' }}>● Disconnected</span>
            )}
          </div>
        </Header>

        <Content style={{ padding: '20px 50px' }}>
          {error && (
            <Alert
              message="Connection Error"
              description={error}
              type="error"
              showIcon
              closable
              style={{ marginBottom: '20px' }}
            />
          )}

          <Spin spinning={isLoading}>
            <Routes>
              <Route path="/" element={<HomePage isApiConnected={isApiConnected} />} />
              <Route
                path="/dashboard"
                element={<Dashboard isApiConnected={isApiConnected} />}
              />
              <Route
                path="/predict"
                element={<PredictionPage isApiConnected={isApiConnected} />}
              />
              <Route
                path="/statistics"
                element={<Statistics isApiConnected={isApiConnected} />}
              />
            </Routes>
          </Spin>
        </Content>

        <Footer style={{ textAlign: 'center' }}>
          UPI Fraud Detection © 2024 - Powered by Machine Learning & Rule-Based Detection
        </Footer>
      </Layout>
    </Router>
  );
}

function HomePage({ isApiConnected }) {
  return (
    <div className="home-page">
      <h2>Welcome to UPI Fraud Detection System</h2>
      <p>
        This system uses advanced machine learning algorithms and rule-based detection to identify
        fraudulent UPI transactions in real-time.
      </p>
      
      <div className="features-grid">
        <div className="feature-card">
          <h3>📊 Dashboard</h3>
          <p>View comprehensive statistics and patterns of fraud in UPI transactions.</p>
        </div>
        <div className="feature-card">
          <h3>🔍 Predict Fraud</h3>
          <p>Analyze individual transactions and predict fraud probability with risk levels.</p>
        </div>
        <div className="feature-card">
          <h3>📈 Analytics</h3>
          <p>Explore detailed statistics about fraud patterns across categories and banks.</p>
        </div>
        <div className="feature-card">
          <h3>🤖 ML Model</h3>
          <p>Powered by XGBoost machine learning with rule-based anomaly detection.</p>
        </div>
      </div>

      {isApiConnected ? (
        <Alert
          message="System Status"
          description="✓ Backend API is connected and ready to use"
          type="success"
          showIcon
        />
      ) : (
        <Alert
          message="System Status"
          description="✗ Backend API is not available. Please start the Flask server."
          type="error"
          showIcon
        />
      )}
    </div>
  );
}

export default App;
