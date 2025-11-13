import axios from 'axios'

const API_BASE_URL = 'http://localhost:8000'

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

export const modelsApi = {
  getAll: () => apiClient.get('/api/models/'),
  getById: (id) => apiClient.get(`/api/models/${id}`),
  updateStatus: (id, status) => apiClient.patch(`/api/models/${id}/status`, null, { params: { status } }),
  delete: (id) => apiClient.delete(`/api/models/${id}`),
}

export const metricsApi = {
  getByModelId: (modelId, limit = 50) => apiClient.get(`/api/metrics/${modelId}`, { params: { limit } }),
  getLatest: (modelId) => apiClient.get(`/api/metrics/latest/${modelId}`),
  getSummary: (modelId) => apiClient.get(`/api/metrics/summary/${modelId}`),
}

export const autoFixApi = {
  triggerRetrain: (modelId, reason = 'Manual trigger') => 
    apiClient.post('/api/auto-fix/retrain', { model_id: modelId, trigger_reason: reason }),
  checkDrift: (modelId, simulateDrift = false) => 
    apiClient.post('/api/auto-fix/check-drift', { model_id: modelId, simulate_drift: simulateDrift }),
  getRetrainHistory: (limit = 20) => apiClient.get('/api/auto-fix/retrain-history', { params: { limit } }),
  simulateFailure: (modelId) => apiClient.post(`/api/auto-fix/simulate-failure/${modelId}`),
}

export default apiClient
