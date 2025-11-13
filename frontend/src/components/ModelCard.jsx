import { useNavigate } from 'react-router-dom'
import { CheckCircle, AlertTriangle, XCircle, Clock } from 'lucide-react'

const ModelCard = ({ model }) => {
  const navigate = useNavigate()
  
  const statusConfig = {
    healthy: {
      icon: CheckCircle,
      color: 'text-green-600',
      bgColor: 'bg-green-50',
      borderColor: 'border-green-200',
      badge: 'badge-healthy'
    },
    warning: {
      icon: AlertTriangle,
      color: 'text-yellow-600',
      bgColor: 'bg-yellow-50',
      borderColor: 'border-yellow-200',
      badge: 'badge-warning'
    },
    broken: {
      icon: XCircle,
      color: 'text-red-600',
      bgColor: 'bg-red-50',
      borderColor: 'border-red-200',
      badge: 'badge-broken'
    },
    deprecated: {
      icon: Clock,
      color: 'text-gray-600',
      bgColor: 'bg-gray-50',
      borderColor: 'border-gray-200',
      badge: 'badge-deprecated'
    }
  }
  
  const config = statusConfig[model.status] || statusConfig.healthy
  const StatusIcon = config.icon
  
  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      month: 'short',
      day: 'numeric',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    })
  }
  
  return (
    <div
      onClick={() => navigate(`/model/${model.id}`)}
      className={`card border-2 ${config.borderColor} ${config.bgColor} cursor-pointer hover:shadow-lg transition-shadow duration-200`}
    >
      <div className="flex items-start justify-between">
        <div className="flex-1">
          <div className="flex items-center gap-3 mb-2">
            <StatusIcon className={`h-6 w-6 ${config.color}`} />
            <h3 className="text-lg font-semibold text-gray-900">
              {model.name}
            </h3>
          </div>
          
          <div className="space-y-2">
            <div className="flex items-center gap-2">
              <span className={`badge ${config.badge}`}>
                {model.status.toUpperCase()}
              </span>
              <span className="text-sm text-gray-600">
                Version: {model.version}
              </span>
            </div>
            
            <div className="grid grid-cols-2 gap-4 mt-3">
              <div>
                <p className="text-xs text-gray-500">Accuracy</p>
                <p className="text-lg font-semibold text-gray-900">
                  {(model.accuracy * 100).toFixed(2)}%
                </p>
              </div>
              <div>
                <p className="text-xs text-gray-500">Status</p>
                <p className={`text-lg font-semibold ${config.color}`}>
                  {model.is_active ? 'Active' : 'Inactive'}
                </p>
              </div>
            </div>
            
            <div className="pt-3 border-t border-gray-200">
              <p className="text-xs text-gray-500">
                Updated: {formatDate(model.updated_at)}
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

export default ModelCard
