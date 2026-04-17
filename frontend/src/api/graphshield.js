// frontend/src/api/graphshield.js
// API client for GraphShield backend

const API_BASE_URL = import.meta.env.VITE_API_BASE || 'http://localhost:8000';

export const graphshieldAPI = {
  // Health check
  async health() {
    try {
      const response = await fetch(`${API_BASE_URL}/health`);
      return await response.json();
    } catch (error) {
      console.error('Health check failed:', error);
      return { status: 'error', service: 'graphshield' };
    }
  },

  // Get alerts with optional filtering
  async getAlerts(minScore = 70, limit = 50) {
    try {
      const response = await fetch(`${API_BASE_URL}/alerts?min_score=${minScore}&limit=${limit}`);
      return await response.json();
    } catch (error) {
      console.error('Failed to fetch alerts:', error);
      return [];
    }
  },

  // Get specific account alert
  async getAccountAlert(accountId) {
    try {
      const response = await fetch(`${API_BASE_URL}/alerts/${accountId}`);
      return await response.json();
    } catch (error) {
      console.error('Failed to fetch account alert:', error);
      return null;
    }
  },

  // Get transaction graph for account
  async getGraph(accountId, hops = 3) {
    try {
      const response = await fetch(`${API_BASE_URL}/graph/${accountId}?hops=${hops}`);
      return await response.json();
    } catch (error) {
      console.error('Failed to fetch graph data:', error);
      return { nodes: [], edges: [] };
    }
  },

  // Ingest single transaction
  async ingestTransaction(transaction) {
    try {
      const response = await fetch(`${API_BASE_URL}/ingest/`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(transaction),
      });
      return await response.json();
    } catch (error) {
      console.error('Failed to ingest transaction:', error);
      return { error: 'Failed to ingest transaction' };
    }
  },

  // Ingest batch transactions
  async ingestBatchTransactions(transactions) {
    try {
      const response = await fetch(`${API_BASE_URL}/ingest/batch`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(transactions),
      });
      return await response.json();
    } catch (error) {
      console.error('Failed to ingest batch transactions:', error);
      return { results: [] };
    }
  },

  // Generate STR report
  async generateSTR(accountId) {
    try {
      const response = await fetch(`${API_BASE_URL}/report/str`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ account_id: accountId }),
      });
      
      if (response.ok) {
        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `STR_${accountId}_${new Date().toISOString().split('T')[0]}.pdf`;
        document.body.appendChild(a);
        a.click();
        window.URL.revokeObjectURL(url);
        document.body.removeChild(a);
        return { success: true };
      }
      return { success: false, error: 'Failed to generate PDF' };
    } catch (error) {
      console.error('Failed to generate STR:', error);
      return { success: false, error: error.message };
    }
  },

  // Rescore account
  async rescoreAccount(accountId) {
    try {
      const response = await fetch(`${API_BASE_URL}/alerts/${accountId}/rescore`);
      return await response.json();
    } catch (error) {
      console.error('Failed to rescore account:', error);
      return { error: 'Failed to rescore account' };
    }
  }
};