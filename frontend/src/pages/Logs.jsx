import { useQuery } from '@tanstack/react-query'
import { autoFixApi } from '../api/client'
import { FileText, RefreshCw, CheckCircle, XCircle, TrendingUp, TrendingDown } from 'lucide-react'

const Logs = () => {
  const { data: retrainHistory, isLoading, refetch } = useQuery({
    queryKey: ['retrain-history'],
    queryFn: async () => {
      const response = await autoFixApi.getRetrainHistory(50)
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
  
  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleString('en-US', {
      month: 'short',
      day: 'numeric',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
      second: '2-digit'
    })
  }
  
  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Retraining Logs</h1>
          <p className="text-gray-600 mt-1">View auto-healing and retraining events</p>
        </div>
        <button
          onClick={() => refetch()}
          className="btn btn-secondary flex items-center gap-2"
        >
          <RefreshCw className="h-4 w-4" />
          Refresh
        </button>
      </div>
      
      {retrainHistory && retrainHistory.length > 0 ? (
        <div className="space-y-4">
          {retrainHistory.map((log) => {
            const isSuccess = log.status === 'success'
            const hasImprovement = log.new_accuracy > log.old_accuracy
            
            return (
              <div
                key={log.id}
                className={`card border-2 ${
                  isSuccess
                    ? 'border-green-200 bg-green-50'
                    : 'border-red-200 bg-red-50'
                }`}
              >
                <div className="flex items-start gap-4">
                  <div className={`p-2 rounded-lg ${
                    isSuccess ? 'bg-green-100' : 'bg-red-100'
                  }`}>
                    {isSuccess ? (
                      <CheckCircle className="h-6 w-6 text-green-600" />
                    ) : (
                      <XCircle className="h-6 w-6 text-red-600" />
                    )}
                  </div>
                  
                  <div className="flex-1">
                    <div className="flex items-start justify-between">
                      <div>
                        <h3 className="text-lg font-semibold text-gray-900">
                          Model Retrain {isSuccess ? 'Successful' : 'Failed'}
                        </h3>
                        <p className="text-sm text-gray-600 mt-1">
                          {formatDate(log.timestamp)}
                        </p>
                      </div>
                      <span className={`badge ${
                        isSuccess ? 'badge-healthy' : 'badge-broken'
                      }`}>
                        {log.status.toUpperCase()}
                      </span>
                    </div>
                    
                    <div className="mt-4 grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
                      <div>
                        <p className="text-xs text-gray-600">Model ID</p>
                        <p className="text-sm font-medium text-gray-900 mt-1">
                          #{log.model_id}
                        </p>
                      </div>
                      <div>
                        <p className="text-xs text-gray-600">Version Change</p>
                        <p className="text-sm font-medium text-gray-900 mt-1">
                          {log.old_version} → {log.new_version}
                        </p>
                      </div>
                      <div>
                        <p className="text-xs text-gray-600">Old Accuracy</p>
                        <p className="text-sm font-medium text-gray-900 mt-1">
                          {(log.old_accuracy * 100).toFixed(2)}%
                        </p>
                      </div>
                      <div>
                        <p className="text-xs text-gray-600">New Accuracy</p>
                        <div className="flex items-center gap-2 mt-1">
                          <p className="text-sm font-medium text-gray-900">
                            {(log.new_accuracy * 100).toFixed(2)}%
                          </p>
                          {isSuccess && hasImprovement && (
                            <TrendingUp className="h-4 w-4 text-green-600" />
                          )}
                          {isSuccess && !hasImprovement && (
                            <TrendingDown className="h-4 w-4 text-red-600" />
                          )}
                        </div>
                      </div>
                    </div>
                    
                    <div className="mt-4 p-3 bg-white rounded-lg border border-gray-200">
                      <p className="text-xs font-medium text-gray-600 mb-1">
                        Trigger Reason
                      </p>
                      <p className="text-sm text-gray-900">{log.trigger_reason}</p>
                    </div>
                    
                    {log.details && (
                      <div className="mt-3 p-3 bg-white rounded-lg border border-gray-200">
                        <p className="text-xs font-medium text-gray-600 mb-1">
                          Details
                        </p>
                        <p className="text-sm text-gray-900">{log.details}</p>
                      </div>
                    )}
                  </div>
                </div>
              </div>
            )
          })}
        </div>
      ) : (
        <div className="card text-center py-12">
          <FileText className="h-12 w-12 text-gray-400 mx-auto mb-4" />
          <p className="text-gray-500">No retraining events yet</p>
          <p className="text-sm text-gray-400 mt-2">
            Trigger a retrain or simulate a failure to see logs here
          </p>
        </div>
      )}
    </div>
  )
}

export default Logs
