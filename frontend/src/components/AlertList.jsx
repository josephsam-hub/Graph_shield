import React from 'react';
import { RefreshCw, AlertTriangle } from 'lucide-react';

const AlertList = ({ alerts, loading, selectedId, onSelect, onRefresh }) => {
  const getRiskBadgeClass = (level) => {
    switch (level) {
      case 'HIGH':
        return 'risk-badge-high';
      case 'MEDIUM':
        return 'risk-badge-medium';
      case 'LOW':
        return 'risk-badge-low';
      default:
        return 'risk-badge-low';
    }
  };

  const getProgressBarClass = (score) => {
    if (score > 70) return 'progress-bar-high';
    if (score >= 40) return 'progress-bar-medium';
    return 'progress-bar-low';
  };

  if (loading) {
    return (
      <div className="flex-1 flex items-center justify-center">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-graphshield-accent"></div>
      </div>
    );
  }

  return (
    <div className="flex-1 flex flex-col">
      {/* Refresh Button */}
      <div className="p-2 border-b border-gray-700">
        <button
          onClick={onRefresh}
          className="flex items-center space-x-2 px-3 py-1 text-sm bg-gray-700 hover:bg-gray-600 rounded transition-colors"
        >
          <RefreshCw className="h-4 w-4" />
          <span>Refresh</span>
        </button>
      </div>

      {/* Alert List */}
      <div className="flex-1 overflow-y-auto">
        {alerts.length === 0 ? (
          <div className="flex flex-col items-center justify-center h-full text-gray-400">
            <AlertTriangle className="h-12 w-12 mb-4" />
            <p>No high-risk alerts found</p>
          </div>
        ) : (
          <div className="p-2 space-y-2">
            {alerts.map((alert) => (
              <div
                key={alert.id}
                onClick={() => onSelect(alert)}
                className={`p-3 rounded-lg cursor-pointer transition-all ${
                  selectedId === alert.id
                    ? 'bg-gray-700 border-l-4 border-graphshield-accent'
                    : 'bg-gray-800 hover:bg-gray-700 border-l-4 border-transparent'
                }`}
              >
                {/* Account ID and Risk Badge */}
                <div className="flex items-center justify-between mb-2">
                  <span className="font-mono text-sm font-medium">
                    {alert.id}
                  </span>
                  <span className={getRiskBadgeClass(alert.level || 'LOW')}>
                    {alert.level || 'LOW'}
                  </span>
                </div>

                {/* Risk Score Progress Bar */}
                <div className="mb-2">
                  <div className="flex items-center justify-between text-xs text-gray-400 mb-1">
                    <span>Risk Score</span>
                    <span>{alert.score || 0}/100</span>
                  </div>
                  <div className="w-full bg-gray-700 rounded-full h-2">
                    <div
                      className={`h-2 rounded-full transition-all duration-300 ${getProgressBarClass(alert.score || 0)}`}
                      style={{ width: `${alert.score || 0}%` }}
                    ></div>
                  </div>
                </div>

                {/* Evidence Summary */}
                {alert.reasons && alert.reasons.length > 0 && (
                  <div className="text-xs text-gray-400 line-clamp-2">
                    {alert.reasons[0]}
                  </div>
                )}

                {/* Last Seen */}
                {alert.last_seen && (
                  <div className="text-xs text-gray-500 mt-1">
                    Last active: {new Date(alert.last_seen).toLocaleDateString()}
                  </div>
                )}
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default AlertList;