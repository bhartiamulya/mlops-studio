import { useQuery } from '@tanstack/react-query'
import { modelsApi } from '../api/client'
import ModelCard from '../components/ModelCard'
import { RefreshCw, TrendingUp, AlertCircle } from 'lucide-react'

const Dashboard = () => {
  const { data: models, isLoading, error, refetch } = useQuery({
    queryKey: ['models'],
    queryFn: async () => {
      const response = await modelsApi.getAll()
      return response.data
    },
  })
  
  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <RefreshCw className="h-8 w-8 text-primary-600 animate-spin" />
      </div>
    )
  }
  
  if (error) {
    return (
      <div className="card bg-red-50 border-2 border-red-200">
        <div className="flex items-center gap-3">
          <AlertCircle className="h-6 w-6 text-red-600" />
          <div>
            <h3 className="text-lg font-semibold text-red-900">Error Loading Models</h3>
            <p className="text-sm text-red-700">{error.message}</p>
          </div>
        </div>
      </div>
    )
  }
  
  const activeModels = models?.filter(m => m.is_active) || []
  const healthyModels = activeModels.filter(m => m.status === 'healthy').length
  const warningModels = activeModels.filter(m => m.status === 'warning').length
  const brokenModels = activeModels.filter(m => m.status === 'broken').length
  
  const avgAccuracy = activeModels.length > 0
    ? (activeModels.reduce((sum, m) => sum + m.accuracy, 0) / activeModels.length * 100).toFixed(2)
    : 0
  
  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Dashboard</h1>
          <p className="text-gray-600 mt-1">Monitor and manage your ML models</p>
        </div>
        <button
          onClick={() => refetch()}
          className="btn btn-secondary flex items-center gap-2"
        >
          <RefreshCw className="h-4 w-4" />
          Refresh
        </button>
      </div>
      
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        <div className="card bg-gradient-to-br from-primary-50 to-primary-100 border-2 border-primary-200">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-primary-600">Total Models</p>
              <p className="text-3xl font-bold text-primary-900 mt-2">
                {activeModels.length}
              </p>
            </div>
            <TrendingUp className="h-10 w-10 text-primary-600 opacity-50" />
          </div>
        </div>
        
        <div className="card bg-gradient-to-br from-green-50 to-green-100 border-2 border-green-200">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-green-600">Healthy</p>
              <p className="text-3xl font-bold text-green-900 mt-2">
                {healthyModels}
              </p>
            </div>
            <div className="h-10 w-10 bg-green-500 rounded-full flex items-center justify-center">
              <span className="text-white font-bold text-lg">✓</span>
            </div>
          </div>
        </div>
        
        <div className="card bg-gradient-to-br from-yellow-50 to-yellow-100 border-2 border-yellow-200">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-yellow-600">Warning</p>
              <p className="text-3xl font-bold text-yellow-900 mt-2">
                {warningModels}
              </p>
            </div>
            <AlertCircle className="h-10 w-10 text-yellow-600 opacity-50" />
          </div>
        </div>
        
        <div className="card bg-gradient-to-br from-red-50 to-red-100 border-2 border-red-200">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-red-600">Broken</p>
              <p className="text-3xl font-bold text-red-900 mt-2">
                {brokenModels}
              </p>
            </div>
            <div className="h-10 w-10 bg-red-500 rounded-full flex items-center justify-center">
              <span className="text-white font-bold text-lg">✕</span>
            </div>
          </div>
        </div>
      </div>
      
      <div className="card">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-xl font-semibold text-gray-900">System Overview</h2>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="text-center p-4 bg-gray-50 rounded-lg">
            <p className="text-sm text-gray-600">Average Accuracy</p>
            <p className="text-2xl font-bold text-gray-900 mt-2">{avgAccuracy}%</p>
          </div>
          <div className="text-center p-4 bg-gray-50 rounded-lg">
            <p className="text-sm text-gray-600">Auto-Healing</p>
            <p className="text-2xl font-bold text-green-600 mt-2">Enabled</p>
          </div>
          <div className="text-center p-4 bg-gray-50 rounded-lg">
            <p className="text-sm text-gray-600">Monitoring</p>
            <p className="text-2xl font-bold text-primary-600 mt-2">Active</p>
          </div>
        </div>
      </div>
      
      <div>
        <h2 className="text-xl font-semibold text-gray-900 mb-4">Registered Models</h2>
        {models && models.length > 0 ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {models.map((model) => (
              <ModelCard key={model.id} model={model} />
            ))}
          </div>
        ) : (
          <div className="card text-center py-12">
            <p className="text-gray-500">No models registered yet</p>
            <p className="text-sm text-gray-400 mt-2">
              Run the initialization script to create a demo model
            </p>
          </div>
        )}
      </div>
    </div>
  )
}

export default Dashboard
