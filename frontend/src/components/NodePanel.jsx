import React from 'react';
import { FileText, AlertTriangle, TrendingUp, Clock, Brain } from 'lucide-react';

// Simple Callout component since we don't have Tremor installed
const Callout = ({ title, color, children, className }) => {
  const colorClasses = {
    red: 'bg-red-900 border-red-700 text-red-100',
    amber: 'bg-amber-900 border-amber-700 text-amber-100',
    green: 'bg-green-900 border-green-700 text-green-100',
  };

  return (
    <div className={`p-4 rounded-lg border ${colorClasses[color] || colorClasses.red} ${className}`}>
      <div className="font-semibold mb-2 flex items-center space-x-2">
        {title}
      </div>
      <div className="text-sm">
        {children}
      </div>
    </div>
  );
};

const NodePanel = ({ alert, onGenerateSTR }) => {
  if (!alert) {
    return (
      <div className="flex-1 flex items-center justify-center text-gray-400">
        <div className="text-center">
          <FileText className="h-12 w-12 mx-auto mb-4" />
          <p>Select an account to view details</p>
        </div>
      </div>
    );
  }

  const getRiskColor = (level) => {
    switch (level) {
      case 'HIGH': return 'text-red-400';
      case 'MEDIUM': return 'text-amber-400';
      case 'LOW': return 'text-green-400';
      default: return 'text-gray-400';
    }
  };

  const getRiskBadgeClass = (level) => {
    switch (level) {
      case 'HIGH': return 'bg-red-500 text-white';
      case 'MEDIUM': return 'bg-amber-500 text-white';
      case 'LOW': return 'bg-green-500 text-white';
      default: return 'bg-gray-500 text-white';
    }
  };

  return (
    <div className="flex-1 overflow-y-auto p-4 space-y-4">
      {/* Account Header */}
      <div className="bg-gray-800 rounded-lg p-4">
        <div className="flex items-center justify-between mb-3">
          <h3 className="font-mono text-lg font-bold">{alert.id}</h3>
          <span className={`px-2 py-1 rounded-full text-xs font-bold ${getRiskBadgeClass(alert.level)}`}>
            {alert.level}
          </span>
        </div>
        
        {/* Risk Score */}
        <div className="mb-4">
          <div className="flex items-center justify-between text-sm mb-2">
            <span className="text-gray-400">Risk Score</span>
            <span className={`font-bold text-lg ${getRiskColor(alert.level)}`}>
              {alert.score || 0}/100
            </span>
          </div>
          <div className="w-full bg-gray-700 rounded-full h-3">
            <div
              className={`h-3 rounded-full transition-all duration-300 ${
                alert.score > 70 ? 'bg-red-500' : 
                alert.score >= 40 ? 'bg-amber-500' : 'bg-green-500'
              }`}
              style={{ width: `${alert.score || 0}%` }}
            ></div>
          </div>
        </div>

        {/* Account Status */}
        <div className="flex items-center space-x-2 text-sm text-gray-400">
          <Clock className="h-4 w-4" />
          <span>Last active: {alert.last_seen ? new Date(alert.last_seen).toLocaleDateString() : 'Unknown'}</span>
        </div>
      </div>

      {/* AI Analysis */}
      {alert.ai_summary && (
        <Callout
          title={
            <div className="flex items-center space-x-2">
              <Brain className="h-4 w-4" />
              <span>AI Analysis</span>
            </div>
          }
          color="red"
          className="mt-4"
        >
          {alert.ai_summary}
        </Callout>
      )}

      {/* Fraud Patterns Detected */}
      {alert.detectors_fired && alert.detectors_fired.length > 0 && (
        <div className="bg-gray-800 rounded-lg p-4">
          <h4 className="font-semibold mb-3 flex items-center space-x-2">
            <AlertTriangle className="h-4 w-4 text-red-400" />
            <span>Fraud Patterns Detected</span>
          </h4>
          <div className="space-y-3">
            {alert.detectors_fired.map((detector, index) => (
              <div key={index} className="border-l-4 border-red-500 pl-3 py-2">
                <div className="flex items-center justify-between mb-1">
                  <span className="font-medium text-sm capitalize">
                    {detector.detector_name?.replace('_', ' ')}
                  </span>
                  <span className="text-xs text-gray-400">
                    {Math.round((detector.confidence || 0) * 100)}% confidence
                  </span>
                </div>
                <p className="text-xs text-gray-300">
                  {detector.evidence}
                </p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Risk Metrics */}
      <div className="bg-gray-800 rounded-lg p-4">
        <h4 className="font-semibold mb-3 flex items-center space-x-2">
          <TrendingUp className="h-4 w-4 text-amber-400" />
          <span>Risk Metrics</span>
        </h4>
        <div className="space-y-2 text-sm">
          <div className="flex justify-between">
            <span className="text-gray-400">Alert Level</span>
            <span className={getRiskColor(alert.level)}>{alert.level}</span>
          </div>
          <div className="flex justify-between">
            <span className="text-gray-400">Detectors Fired</span>
            <span>{alert.detectors_fired?.length || 0}</span>
          </div>
          <div className="flex justify-between">
            <span className="text-gray-400">Last Analysis</span>
            <span>{alert.timestamp ? new Date(alert.timestamp).toLocaleString() : 'Unknown'}</span>
          </div>
        </div>
      </div>

      {/* Generate STR Button */}
      {alert.level === 'HIGH' && (
        <div className="pt-4">
          <button
            onClick={onGenerateSTR}
            className="w-full bg-red-600 hover:bg-red-700 text-white font-bold py-3 px-4 rounded-lg transition-colors flex items-center justify-center space-x-2"
          >
            <FileText className="h-5 w-5" />
            <span>Generate STR PDF</span>
          </button>
          <p className="text-xs text-gray-400 text-center mt-2">
            Generate Suspicious Transaction Report for FIU-IND submission
          </p>
        </div>
      )}

      {/* Related Accounts (if available from LangGraph) */}
      {alert.related_accounts && alert.related_accounts.length > 0 && (
        <div className="bg-gray-800 rounded-lg p-4">
          <h4 className="font-semibold mb-3">Related Accounts</h4>
          <div className="space-y-1">
            {alert.related_accounts.map((accountId, index) => (
              <div key={index} className="text-sm font-mono text-gray-300">
                {accountId}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Cascade Scores (if available from LangGraph) */}
      {alert.cascade_scores && alert.cascade_scores.length > 0 && (
        <div className="bg-gray-800 rounded-lg p-4">
          <h4 className="font-semibold mb-3">Ring Member Analysis</h4>
          <div className="space-y-2">
            {alert.cascade_scores.map((score, index) => (
              <div key={index} className="flex items-center justify-between text-sm">
                <span className="font-mono">{score.account_id}</span>
                <div className="flex items-center space-x-2">
                  <span className={getRiskColor(score.alert_level)}>
                    {score.score}/100
                  </span>
                  <span className={`px-1 py-0.5 rounded text-xs ${getRiskBadgeClass(score.alert_level)}`}>
                    {score.alert_level}
                  </span>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

export default NodePanel;