import React, { useState, useEffect } from 'react';
import { TrendingUp, Activity, Shield, Brain, Zap, AlertTriangle, Eye, BarChart3, Network, Users, Clock, Filter, Download, RefreshCw, ChevronDown, ChevronUp, Search } from 'lucide-react';

const AdvancedDashboard = ({ alerts = [] }) => {
  const [selectedTimeRange, setSelectedTimeRange] = useState('24h');
  const [realTimeMode, setRealTimeMode] = useState(true);
  const [selectedPatterns, setSelectedPatterns] = useState([]);
  const [showAdvancedAnalytics, setShowAdvancedAnalytics] = useState(false);
  const [darkMode, setDarkMode] = useState(true);

  const timeRanges = [
    { value: '1h', label: 'Last Hour' },
    { value: '24h', label: 'Last 24 Hours' },
    { value: '7d', label: 'Last 7 Days' },
    { value: '30d', label: 'Last 30 Days' }
  ];

  const fraudPatterns = [
    { id: 'cycle', name: 'Cycle Laundering', icon: '🔄', color: 'bg-purple-500' },
    { id: 'structuring', name: 'Transaction Structuring', icon: '📊', color: 'bg-blue-500' },
    { id: 'layering', name: 'Rapid Layering', icon: '⚡', color: 'bg-yellow-500' },
    { id: 'dormant', name: 'Dormant Activation', icon: '👤', color: 'bg-gray-500' },
    { id: 'mule', name: 'Mule Network', icon: '🕸️', color: 'bg-red-600' }
  ];

  const mockStats = {
    totalAccounts: 501,
    highRiskAccounts: 8,
    totalTransactions: 10558,
    fraudPatternsDetected: 156,
    averageRiskScore: 42.3,
    systemUptime: '99.9%',
    falsePositives: 2,
    detectionAccuracy: '98.7%'
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900">
      {/* Animated Background */}
      <div className="fixed inset-0 overflow-hidden pointer-events-none">
        <div className="absolute -top-40 -left-1/4 w-1/2 h-1/2 bg-purple-500/20 rounded-full blur-3xl animate-pulse"></div>
        <div className="absolute -top-20 -right-1/4 w-1/3 h-1/3 bg-blue-500/20 rounded-full blur-2xl animate-pulse delay-1000"></div>
        <div className="absolute top-1/3 left-1/4 w-1/4 h-1/4 bg-green-500/20 rounded-full blur-xl animate-pulse delay-2000"></div>
      </div>

      {/* Header */}
      <header className="relative z-50 bg-slate-900/50 backdrop-blur-lg border-b border-slate-700">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-16">
            {/* Logo and Title */}
            <div className="flex items-center space-x-4">
              <div className="relative">
                <div className="absolute inset-0 bg-gradient-to-r from-blue-600 to-purple-600 rounded-lg p-0.5">
                  <Shield className="h-6 w-6 text-white" />
                </div>
                <h1 className="text-2xl font-bold bg-gradient-to-r from-blue-400 to-purple-400 bg-clip-text text-transparent">
                  GraphShield
                </h1>
              </div>
              <div className="hidden md:flex items-center space-x-2 text-sm text-slate-400">
                <Activity className="h-4 w-4" />
                <span className="hidden sm:inline">AI-Powered Fraud Detection</span>
                <span className="sm:hidden">AI Fraud Detection</span>
              </div>
            </div>

            {/* Right Side Controls */}
            <div className="flex items-center space-x-4">
              {/* Real-time Toggle */}
              <button
                onClick={() => setRealTimeMode(!realTimeMode)}
                className={`relative inline-flex items-center px-3 py-2 rounded-lg text-sm font-medium transition-all ${
                  realTimeMode 
                    ? 'bg-green-600 text-white' 
                    : 'bg-slate-700 text-slate-300 hover:bg-slate-600'
                }`}
              >
                <div className="relative">
                  {realTimeMode ? (
                    <>
                      <Eye className="h-4 w-4 mr-2" />
                      <span>Live</span>
                    </>
                  ) : (
                    <>
                      <Eye className="h-4 w-4 mr-2" />
                      <span>Historical</span>
                    </>
                  )}
                  {realTimeMode && (
                    <div className="absolute -top-1 -right-1 -bottom-1 w-2 h-2 bg-green-400 rounded-full animate-ping"></div>
                  )}
                </div>
              </button>

              {/* Time Range Selector */}
              <select
                value={selectedTimeRange}
                onChange={(e) => setSelectedTimeRange(e.target.value)}
                className="bg-slate-800 border-slate-600 text-white rounded-lg px-4 py-2 text-sm focus:ring-2 focus:ring-blue-500"
              >
                {timeRanges.map(range => (
                  <option key={range.value} value={range.value}>
                    {range.label}
                  </option>
                ))}
              </select>

              {/* Advanced Analytics Toggle */}
              <button
                onClick={() => setShowAdvancedAnalytics(!showAdvancedAnalytics)}
                className={`p-2 rounded-lg text-sm font-medium transition-all ${
                  showAdvancedAnalytics 
                    ? 'bg-purple-600 text-white' 
                    : 'bg-slate-700 text-slate-300 hover:bg-slate-600'
                }`}
              >
                <BarChart3 className="h-4 w-4 mr-2" />
                <span>Analytics</span>
              </button>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="relative z-10">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          {/* Stats Overview */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
            <div className="bg-slate-800/50 backdrop-blur-sm rounded-xl p-6 border border-slate-700">
              <div className="flex items-center">
                <div className="p-3 bg-gradient-to-br from-blue-500 to-purple-600 rounded-full">
                  <Users className="h-8 w-8 text-white" />
                </div>
                <div className="ml-4">
                  <h3 className="text-2xl font-bold text-white">{mockStats.totalAccounts.toLocaleString()}</h3>
                  <p className="text-slate-400">Total Accounts</p>
                </div>
              </div>
            </div>

            <div className="bg-slate-800/50 backdrop-blur-sm rounded-xl p-6 border border-slate-700">
              <div className="flex items-center">
                <div className="p-3 bg-gradient-to-br from-red-500 to-orange-600 rounded-full">
                  <AlertTriangle className="h-8 w-8 text-white" />
                </div>
                <div className="ml-4">
                  <h3 className="text-2xl font-bold text-white">{mockStats.highRiskAccounts}</h3>
                  <p className="text-slate-400">High Risk</p>
                  <div className="flex items-center mt-2">
                    <TrendingUp className="h-4 w-4 text-green-400 mr-1" />
                    <span className="text-green-400">+12%</span>
                  </div>
                </div>
              </div>
            </div>

            <div className="bg-slate-800/50 backdrop-blur-sm rounded-xl p-6 border border-slate-700">
              <div className="flex items-center">
                <div className="p-3 bg-gradient-to-br from-green-500 to-teal-600 rounded-full">
                  <Activity className="h-8 w-8 text-white" />
                </div>
                <div className="ml-4">
                  <h3 className="text-2xl font-bold text-white">{mockStats.totalTransactions.toLocaleString()}</h3>
                  <p className="text-slate-400">Transactions</p>
                </div>
              </div>
            </div>

            <div className="bg-slate-800/50 backdrop-blur-sm rounded-xl p-6 border border-slate-700">
              <div className="flex items-center">
                <div className="p-3 bg-gradient-to-tr from-yellow-500 to-red-600 rounded-full">
                  <Zap className="h-8 w-8 text-white" />
                </div>
                <div className="ml-4">
                  <h3 className="text-2xl font-bold text-white">{mockStats.fraudPatternsDetected}</h3>
                  <p className="text-slate-400">Patterns Detected</p>
                </div>
              </div>
            </div>

            <div className="bg-slate-800/50 backdrop-blur-sm rounded-xl p-6 border border-slate-700">
              <div className="flex items-center">
                <div className="p-3 bg-gradient-to-bl from-indigo-500 to-purple-600 rounded-full">
                  <Brain className="h-8 w-8 text-white" />
                </div>
                <div className="ml-4">
                  <h3 className="text-2xl font-bold text-white">{mockStats.averageRiskScore.toFixed(1)}</h3>
                  <p className="text-slate-400">Avg Risk Score</p>
                </div>
              </div>
            </div>
          </div>

          {/* Advanced Analytics Section */}
          {showAdvancedAnalytics && (
            <div className="mb-8 bg-slate-800/50 backdrop-blur-sm rounded-xl p-6 border border-slate-700">
              <h2 className="text-xl font-bold text-white mb-6 flex items-center">
                <BarChart3 className="h-6 w-6 mr-3" />
                Advanced Analytics Dashboard
              </h2>
              
              <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                {/* Pattern Distribution */}
                <div className="bg-slate-900/50 rounded-lg p-4">
                  <h3 className="text-lg font-semibold text-white mb-4">Pattern Distribution</h3>
                  <div className="space-y-2">
                    {fraudPatterns.map(pattern => (
                      <div key={pattern.id} className="flex items-center justify-between">
                        <span className="flex items-center">
                          <span className={`inline-block w-3 h-3 rounded-full ${pattern.color}`}></span>
                          <span className="ml-2 text-white">{pattern.icon} {pattern.name}</span>
                        </span>
                        <span className="text-slate-400">24%</span>
                      </div>
                    ))}
                  </div>
                </div>

                {/* Performance Metrics */}
                <div className="bg-slate-900/50 rounded-lg p-4">
                  <h3 className="text-lg font-semibold text-white mb-4">Performance Metrics</h3>
                  <div className="space-y-3">
                    <div className="flex justify-between items-center">
                      <span className="text-slate-400">System Uptime</span>
                      <span className="text-green-400 font-bold">{mockStats.systemUptime}</span>
                    </div>
                    <div className="flex justify-between items-center">
                      <span className="text-slate-400">Detection Accuracy</span>
                      <span className="text-green-400 font-bold">{mockStats.detectionAccuracy}</span>
                    </div>
                    <div className="flex justify-between items-center">
                      <span className="text-slate-400">False Positives</span>
                      <span className="text-yellow-400 font-bold">{mockStats.falsePositives}</span>
                    </div>
                    <div className="flex justify-between items-center">
                      <span className="text-slate-400">Avg Response Time</span>
                      <span className="text-blue-400 font-bold">127ms</span>
                    </div>
                  </div>
                </div>

                {/* Network Analysis */}
                <div className="bg-slate-900/50 rounded-lg p-4">
                  <h3 className="text-lg font-semibold text-white mb-4">Network Analysis</h3>
                  <div className="space-y-3">
                    <div className="flex items-center justify-between">
                      <span className="text-slate-400">Active Fraud Rings</span>
                      <span className="text-red-400 font-bold">3</span>
                    </div>
                    <div className="flex items-center justify-between">
                      <span className="text-slate-400">Connected Accounts</span>
                      <span className="text-blue-400 font-bold">47</span>
                    </div>
                    <div className="flex items-center justify-between">
                      <span className="text-slate-400">Total Network Value</span>
                      <span className="text-purple-400 font-bold">₹2.8Cr</span>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* Pattern Filter */}
          <div className="mb-6 bg-slate-800/50 backdrop-blur-sm rounded-xl p-6 border border-slate-700">
            <h3 className="text-lg font-semibold text-white mb-4">Pattern Analysis</h3>
            <div className="flex flex-wrap gap-2">
              {fraudPatterns.map(pattern => (
                <button
                  key={pattern.id}
                  onClick={() => {
                    setSelectedPatterns(
                      selectedPatterns.includes(pattern.id) 
                        ? selectedPatterns.filter(p => p !== pattern.id)
                        : [...selectedPatterns, pattern.id]
                    );
                  }}
                  className={`px-4 py-2 rounded-lg text-sm font-medium transition-all ${
                    selectedPatterns.includes(pattern.id)
                      ? 'bg-blue-600 text-white shadow-lg shadow-blue-600/50'
                      : 'bg-slate-700 text-slate-300 hover:bg-slate-600'
                  }`}
                >
                  <span className="flex items-center">
                    <span className={`inline-block w-3 h-3 rounded-full ${pattern.color} mr-2`}></span>
                    {pattern.icon} {pattern.name}
                  </span>
                </button>
              ))}
            </div>
          </div>

          {/* Real-time Alert Stream */}
          {realTimeMode && (
            <div className="bg-slate-800/50 backdrop-blur-sm rounded-xl p-6 border border-slate-700">
              <h3 className="text-lg font-semibold text-white mb-4 flex items-center">
                <div className="relative">
                  <div className="absolute -top-1 -right-1 w-3 h-3 bg-red-500 rounded-full animate-ping"></div>
                  <Activity className="h-6 w-6 mr-3" />
                </div>
                Live Alert Stream
              </h3>
              
              <div className="space-y-3 max-h-96 overflow-y-auto">
                {[1, 2, 3, 4, 5].map(alert => (
                  <div key={alert} className="bg-slate-900/50 rounded-lg p-4 border-l-4 border-red-500 animate-pulse">
                    <div className="flex items-start justify-between">
                      <div>
                        <div className="flex items-center mb-2">
                          <AlertTriangle className="h-5 w-5 text-red-400 mr-2" />
                          <span className="font-semibold text-white">HIGH RISK DETECTED</span>
                        </div>
                        <p className="text-sm text-slate-300">Account ACC{1000 + alert}: Suspicious round-trip activity detected</p>
                        <p className="text-xs text-slate-500 mt-1">Just now</p>
                      </div>
                      <button className="text-blue-400 hover:text-blue-300 text-sm">
                        <Eye className="h-4 w-4" />
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      </main>

      {/* Floating Action Buttons */}
      <div className="fixed bottom-6 right-6 flex flex-col space-y-2 z-50">
        <button className="bg-green-600 hover:bg-green-700 text-white p-3 rounded-full shadow-lg transition-all hover:scale-110">
          <Download className="h-5 w-5" />
        </button>
        <button className="bg-blue-600 hover:bg-blue-700 text-white p-3 rounded-full shadow-lg transition-all hover:scale-110">
          <RefreshCw className="h-5 w-5" />
        </button>
      </div>

      {/* Custom Styles */}
      <style jsx>{`
        @keyframes ping {
          0% {
            transform: scale(1);
            opacity: 1;
          }
          50%, 100% {
            transform: scale(1.1);
            opacity: 0.5;
          }
        }
        
        @keyframes pulse {
          0%, 100% {
            opacity: 1;
          }
          50% {
            opacity: 0.5;
          }
        }
        
        .animate-ping {
          animation: ping 1s cubic-bezier(0, 0, 0.2, 1) infinite;
        }
        
        .animate-pulse {
          animation: pulse 2s cubic-bezier(0.4, 0, 0.6, 1) infinite;
        }
      `}</style>
    </div>
  );
};

export default AdvancedDashboard;
