import { useParams, useNavigate } from 'react-router-dom'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { modelsApi, metricsApi, autoFixApi } from '../api/client'
import MetricsChart from '../components/MetricsChart'
import { 
  ArrowLeft, RefreshCw, AlertTriangle, Activity, 
  Zap, TrendingUp, Clock, CheckCircle 
} from 'lucide-react'
import { useState } from 'react'

const ModelDetails = () => {
  const { id } = useParams()
  const navigate = useNavigate()
  const queryClient = useQueryClient()
  const [actionMessage, setActionMessage] = useState(null)
  
  const { data: model, isLoading: modelLoading } = useQuery({
    queryKey: ['model', id],
    queryFn: async () => {
      const response = await modelsApi.getById(id)
      return response.data
    },
  })
  
  const { data: metrics, isLoading: metricsLoading } = useQuery({
    queryKey: ['metrics', id],
    queryFn: async () => {
      const response = await metricsApi.getByModelId(id, 50)
      return response.data.reverse()
    },
  })
  
  const { data: summary } = useQuery({
    queryKey: ['summary', id],
    queryFn: async () => {
      const response = await metricsApi.getSummary(id)
      return response.data
    },
  })
  
  const retrainMutation = useMutation({
    mutationFn: () => autoFixApi.triggerRetrain(id, 'Manual retrain from UI'),
    onSuccess: () => {
      setActionMessage({ type: 'success', text: 'Retraining started successfully!' })
      setTimeout(() => {
        queryClient.invalidateQueries(['model', id])
        queryClient.invalidateQueries(['metrics', id])
        setActionMessage(null)
      }, 3000)
    },
    onError: (error) => {
      setActionMessage({ type: 'error', text: `Retrain failed: ${error.message}` })
    }
  })
  
  const driftCheckMutation = useMutation({
    mutationFn: (simulate) => autoFixApi.checkDrift(id, simulate),
    onSuccess: (response) => {
      const { data } = response
      setActionMessage({
        type: data.drift_detected ? 'warning' : 'success',
        text: `Drift check complete: ${data.drift_detected ? 'Drift detected' : 'No drift'} (${data.drift_score.toFixed(2)}%)`
      })
      setTimeout(() => setActionMessage(null), 5000)
      queryClient.invalidateQueries(['model', id])
    }
  })
  
  const failureMutation = useMutation({
    mutationFn: () => autoFixApi.simulateFailure(id),
    onSuccess: () => {
      setActionMessage({ type: 'warning', text: 'Failure simulated - auto-healing initiated!' })
      setTimeout(() => {
        queryClient.invalidateQueries(['model', id])
        setActionMessage(null)
      }, 3000)
    }
  })
  
  if (modelLoading || metricsLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <RefreshCw className="h-8 w-8 text-primary-600 animate-spin" />
      </div>
    )
  }
  
  if (!model) {
    return (
      <div className="card">
        <p className="text-gray-500">Model not found</p>
      </div>
    )
  }
  
  const statusColors = {
    healthy: 'text-green-600',
    warning: 'text-yellow-600',
    broken: 'text-red-600',
    deprecated: 'text-gray-600'
  }
  
  return (
    <div className="space-y-6">
      <div className="flex items-center gap-4">
        <button
          onClick={() => navigate('/')}
          className="btn btn-secondary flex items-center gap-2"
        >
          <ArrowLeft className="h-4 w-4" />
          Back
        </button>
        <div className="flex-1">
          <h1 className="text-3xl font-bold text-gray-900">{model.name}</h1>
          <p className="text-gray-600 mt-1">Version {model.version}</p>
        </div>
      </div>
      
      {actionMessage && (
        <div className={`card border-2 ${
          actionMessage.type === 'success' ? 'bg-green-50 border-green-200' :
          actionMessage.type === 'warning' ? 'bg-yellow-50 border-yellow-200' :
          'bg-red-50 border-red-200'
        }`}>
          <p className={`font-medium ${
            actionMessage.type === 'success' ? 'text-green-800' :
            actionMessage.type === 'warning' ? 'text-yellow-800' :
            'text-red-800'
          }`}>
            {actionMessage.text}
          </p>
        </div>
      )}
      
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <div className="card">
          <div className="flex items-center gap-3 mb-2">
            <Activity className="h-5 w-5 text-primary-600" />
            <p className="text-sm font-medium text-gray-600">Status</p>
          </div>
          <p className={`text-2xl font-bold ${statusColors[model.status]}`}>
            {model.status.toUpperCase()}
          </p>
        </div>
        
        <div className="card">
          <div className="flex items-center gap-3 mb-2">
            <TrendingUp className="h-5 w-5 text-green-600" />
            <p className="text-sm font-medium text-gray-600">Accuracy</p>
          </div>
          <p className="text-2xl font-bold text-gray-900">
            {(model.accuracy * 100).toFixed(2)}%
          </p>
        </div>
        
        {summary && (
          <>
            <div className="card">
              <div className="flex items-center gap-3 mb-2">
                <Clock className="h-5 w-5 text-blue-600" />
                <p className="text-sm font-medium text-gray-600">Avg Latency</p>
              </div>
              <p className="text-2xl font-bold text-gray-900">
                {summary.avg_latency.toFixed(2)}ms
              </p>
            </div>
            
            <div className="card">
              <div className="flex items-center gap-3 mb-2">
                <AlertTriangle className="h-5 w-5 text-yellow-600" />
                <p className="text-sm font-medium text-gray-600">Avg Drift</p>
              </div>
              <p className="text-2xl font-bold text-gray-900">
                {summary.avg_drift.toFixed(2)}%
              </p>
            </div>
          </>
        )}
      </div>
      
      <div className="card">
        <h2 className="text-xl font-semibold text-gray-900 mb-4">Actions</h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <button
            onClick={() => retrainMutation.mutate()}
            disabled={retrainMutation.isPending}
            className="btn btn-primary flex items-center justify-center gap-2"
          >
            <RefreshCw className={`h-4 w-4 ${retrainMutation.isPending ? 'animate-spin' : ''}`} />
            Trigger Retrain
          </button>
          
          <button
            onClick={() => driftCheckMutation.mutate(true)}
            disabled={driftCheckMutation.isPending}
            className="btn btn-secondary flex items-center justify-center gap-2"
          >
            <Zap className="h-4 w-4" />
            Simulate Drift
          </button>
          
          <button
            onClick={() => failureMutation.mutate()}
            disabled={failureMutation.isPending}
            className="btn btn-danger flex items-center justify-center gap-2"
          >
            <AlertTriangle className="h-4 w-4" />
            Simulate Failure
          </button>
        </div>
      </div>
      
      {metrics && metrics.length > 0 && (
        <>
          <MetricsChart
            data={metrics}
            dataKeys={['accuracy']}
            title="Accuracy Over Time"
          />
          
          <MetricsChart
            data={metrics}
            dataKeys={['latency']}
            title="Latency Over Time"
          />
          
          <MetricsChart
            data={metrics}
            dataKeys={['drift_score']}
            title="Drift Score Over Time"
          />
        </>
      )}
      
      {summary && (
        <div className="card">
          <h2 className="text-xl font-semibold text-gray-900 mb-4">Performance Summary</h2>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-6">
            <div>
              <p className="text-sm text-gray-600">Total Evaluations</p>
              <p className="text-xl font-bold text-gray-900 mt-1">
                {summary.total_evaluations}
              </p>
            </div>
            <div>
              <p className="text-sm text-gray-600">Min Accuracy</p>
              <p className="text-xl font-bold text-gray-900 mt-1">
                {(summary.min_accuracy * 100).toFixed(2)}%
              </p>
            </div>
            <div>
              <p className="text-sm text-gray-600">Max Accuracy</p>
              <p className="text-xl font-bold text-gray-900 mt-1">
                {(summary.max_accuracy * 100).toFixed(2)}%
              </p>
            </div>
            <div>
              <p className="text-sm text-gray-600">Current Status</p>
              <p className={`text-xl font-bold mt-1 ${statusColors[summary.current_status]}`}>
                {summary.current_status.toUpperCase()}
              </p>
            </div>
          </div>
        </div>
      )}
      
      <div className="card bg-gray-50">
        <h2 className="text-xl font-semibold text-gray-900 mb-4">Model Information</h2>
        <dl className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <dt className="text-sm font-medium text-gray-600">Model ID</dt>
            <dd className="text-sm text-gray-900 mt-1">{model.id}</dd>
          </div>
          <div>
            <dt className="text-sm font-medium text-gray-600">Version</dt>
            <dd className="text-sm text-gray-900 mt-1">{model.version}</dd>
          </div>
          <div>
            <dt className="text-sm font-medium text-gray-600">Created At</dt>
            <dd className="text-sm text-gray-900 mt-1">
              {new Date(model.created_at).toLocaleString()}
            </dd>
          </div>
          <div>
            <dt className="text-sm font-medium text-gray-600">Last Updated</dt>
            <dd className="text-sm text-gray-900 mt-1">
              {new Date(model.updated_at).toLocaleString()}
            </dd>
          </div>
          {model.model_metadata && (
            <div className="md:col-span-2">
              <dt className="text-sm font-medium text-gray-600">Metadata</dt>
              <dd className="text-sm text-gray-900 mt-1">{model.model_metadata}</dd>
            </div>
          )}
        </dl>
      </div>
    </div>
  )
}

export default ModelDetails
