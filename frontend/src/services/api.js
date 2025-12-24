/**
 * API Service for UPI Fraud Detection Backend
 * Handles all communication with the Flask backend
 */

import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000/api';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json'
  }
});

// Add error handling
apiClient.interceptors.response.use(
  response => response,
  error => {
    console.error('API Error:', error);
    return Promise.reject(error);
  }
);

const API = {
  // Health check
  health: async () => {
    try {
      const response = await apiClient.get('/health');
      return response.data;
    } catch (error) {
      throw new Error('Failed to connect to backend');
    }
  },

  // Predict fraud for single transaction
  predictFraud: async (transaction) => {
    try {
      const response = await apiClient.post('/predict', transaction);
      return response.data;
    } catch (error) {
      throw new Error(`Prediction failed: ${error.message}`);
    }
  },

  // Batch predictions
  predictBatch: async (transactions) => {
    try {
      const response = await apiClient.post('/predict-batch', { transactions });
      return response.data;
    } catch (error) {
      throw new Error(`Batch prediction failed: ${error.message}`);
    }
  },

  // Get statistics
  getStatistics: async () => {
    try {
      const response = await apiClient.get('/statistics');
      return response.data;
    } catch (error) {
      throw new Error('Failed to fetch statistics');
    }
  },

  // Get dashboard data
  getDashboard: async () => {
    try {
      const response = await apiClient.get('/dashboard');
      return response.data;
    } catch (error) {
      throw new Error('Failed to fetch dashboard data');
    }
  },

  // Get feature importance
  getFeatureImportance: async () => {
    try {
      const response = await apiClient.get('/feature-importance');
      return response.data;
    } catch (error) {
      throw new Error('Failed to fetch feature importance');
    }
  },

  // Get model metrics
  getModelMetrics: async () => {
    try {
      const response = await apiClient.get('/model-metrics');
      return response.data;
    } catch (error) {
      throw new Error('Failed to fetch model metrics');
    }
  },

  // Get supported features
  getSupportedFeatures: async () => {
    try {
      const response = await apiClient.get('/supported-features');
      return response.data;
    } catch (error) {
      throw new Error('Failed to fetch supported features');
    }
  }
};

export default API;
