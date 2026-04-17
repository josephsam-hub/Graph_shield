import React, { useState, useEffect } from 'react';
import { AlertTriangle, Shield, Activity, Brain, BarChart3, Monitor, Zap, Download, RefreshCw } from 'lucide-react';

function App() {
  const [currentView, setCurrentView] = useState('basic');
  const [loading, setLoading] = useState(true);

  // Mock data for demo
  const mockAlerts = [
    {
      id: 'ACC0001',
      score: 94.0,
      level: 'HIGH',
      ai_summary: 'Account ACC0001 engaged in sophisticated round-trip money laundering, transferring Rs.47L through 4 shell accounts within 72 hours.',
      detectors_fired: [
        { detector_name: 'cycle_detection', confidence: 0.95, evidence: 'Round-trip detected: Rs.47.0L cycled through 4 accounts in 72hrs' },
        { detector_name: 'rapid_layering', confidence: 0.88, evidence: 'Rapid layering: funds sent to 5 unique accounts in 60 mins' }
      ]
    },
    {
      id: 'ACC0005',
      score: 76.3,
      level: 'HIGH',
      ai_summary: 'Account ACC0005 shows classic transaction structuring with 24 small transfers under Rs.50K threshold.',
      detectors_fired: [
        { detector_name: 'structuring', confidence: 0.85, evidence: 'Structuring: 24 transfers under Rs.50K totalling Rs.11.2L in 24hrs' }
      ]
    }
  ];

  useEffect(() => {
    // Simulate loading
    setTimeout(() => setLoading(false), 1500);
  }, []);

  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900 flex items-center justify-center">
        <div className="text-center">
          <div className="relative">
            <div className="absolute inset-0 bg-gradient-to-r from-blue-600 to-purple-600 rounded-full p-0.5 animate-pulse">
              <Shield className="h-16 w-16 text-white" />
            </div>
          </div>
          <h1 className="text-4xl font-bold bg-gradient-to-r from-blue-400 to-purple-400 bg-clip-text text-transparent mt-8">
            GraphShield
          </h1>
          <p className="text-slate-400 mt-2">Loading AI Fraud Detection System...</p>
          <div className="mt-6 flex justify-center">
            <div className="w-8 h-8 border-2 border-blue-500 border-t-transparent rounded-full animate-spin"></div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900">
      {/* Animated Background */}
      <div className="fixed inset-0 overflow-hidden pointer-events-none">
        <div className="absolute -top-40 -left-1/4 w-1/3 h-1/2 bg-gradient-to-r from-blue-600/20 to-purple-600/30 rounded-full blur-3xl animate-pulse"></div>
        <div className="absolute top-1/3 left-1/4 w-1/3 h-1/2 bg-gradient-to-r from-green-500/20 to-teal-600/30 rounded-full blur-2xl animate-pulse delay-1000"></div>
      </div>

      {/* Header */}
      <header className="relative z-50 bg-slate-900/80 backdrop-blur-lg border-b border-slate-700/50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-16">
            <div className="flex items-center space-x-4">
              <div className="relative">
                <div className="absolute inset-0 bg-gradient-to-r from-blue-600 to-purple-600 rounded-lg p-0.5">
                  <Shield className="h-6 w-6 text-white relative z-10" />
                </div>
                <h1 className="text-3xl font-black bg-gradient-to-r from-blue-400 to-purple-400 bg-clip-text text-transparent">
                  GraphShield
                </h1>
              </div>
              <div className="hidden md:flex items-center space-x-2 text-sm text-slate-400">
                <Activity className="h-5 w-5" />
                <span>AI-Powered Fraud Detection</span>
              </div>
            </div>

            <div className="flex items-center space-x-4">
              <button
                onClick={() => setCurrentView(currentView === 'basic' ? 'advanced' : 'basic')}
                className={`flex items-center space-x-2 px-3 py-2 rounded-lg text-sm font-medium transition-all ${
                  currentView === 'advanced' 
                    ? 'bg-purple-600 text-white' 
                    : 'bg-slate-700 text-slate-300 hover:bg-slate-600'
                }`}
              >
                {currentView === 'advanced' ? (
                  <>
                    <BarChart3 className="h-4 w-4" />
                    <span>Basic View</span>
                  </>
                ) : (
                  <>
                    <Monitor className="h-4 w-4" />
                    <span>Advanced Analytics</span>
                  </>
                )}
              </button>

              <button className="p-2 bg-green-600 hover:bg-green-700 text-white rounded-lg transition-colors">
                <Zap className="h-4 w-4" />
              </button>
              <button className="p-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg transition-colors">
                <Download className="h-4 w-4" />
              </button>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="relative z-10">
        {currentView === 'advanced' ? (
          /* Advanced Analytics Dashboard */
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
              <div className="bg-slate-800/50 backdrop-blur-sm rounded-xl p-6 border border-slate-700">
                <div className="flex items-center">
                  <div className="p-3 bg-gradient-to-br from-blue-500 to-purple-600 rounded-full">
                    <Shield className="h-8 w-8 text-white" />
                  </div>
                  <div className="ml-4">
                    <h3 className="text-2xl font-bold text-white">501</h3>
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
                    <h3 className="text-2xl font-bold text-white">{mockAlerts.length}</h3>
                    <p className="text-slate-400">High Risk</p>
                    <div className="flex items-center mt-2">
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
                    <h3 className="text-2xl font-bold text-white">10,558</h3>
                    <p className="text-slate-400">Transactions</p>
                  </div>
                </div>
              </div>

              <div className="bg-slate-800/50 backdrop-blur-sm rounded-xl p-6 border border-slate-700">
                <div className="flex items-center">
                  <div className="p-3 bg-gradient-to-tr from-yellow-500 to-red-600 rounded-full">
                    <Brain className="h-8 w-8 text-white" />
                  </div>
                  <div className="ml-4">
                    <h3 className="text-2xl font-bold text-white">156</h3>
                    <p className="text-slate-400">Patterns Detected</p>
                  </div>
                </div>
              </div>
            </div>

            {/* Live Alert Stream */}
            <div className="bg-slate-800/50 backdrop-blur-sm rounded-xl p-6 border border-slate-700">
              <h3 className="text-lg font-semibold text-white mb-4 flex items-center">
                <div className="relative">
                  <div className="absolute -top-1 -right-1 w-3 h-3 bg-red-500 rounded-full animate-ping"></div>
                  <Activity className="h-6 w-6 mr-3" />
                </div>
                Live Alert Stream
              </h3>
              
              <div className="space-y-3 max-h-96 overflow-y-auto">
                {mockAlerts.map((alert, index) => (
                  <div key={alert.id} className="bg-slate-900/50 rounded-lg p-4 border-l-4 border-red-500">
                    <div className="flex items-start justify-between">
                      <div>
                        <div className="flex items-center mb-2">
                          <AlertTriangle className="h-5 w-5 text-red-400 mr-2" />
                          <span className="font-semibold text-white">HIGH RISK DETECTED</span>
                        </div>
                        <p className="text-sm text-slate-300">{alert.ai_summary}</p>
                        <p className="text-xs text-slate-500 mt-1">Risk Score: {alert.score}/100</p>
                      </div>
                      <button className="text-blue-400 hover:text-blue-300 text-sm">
                        <Eye className="h-4 w-4" />
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        ) : (
          /* Basic View - Three Column Layout */
          <div className="flex h-[calc(100vh-80px)]">
            {/* Left Column - Alert List */}
            <div className="w-1/3 border-r border-slate-700/50 overflow-hidden flex flex-col">
              <div className="p-4 border-b border-slate-700/50 bg-gradient-to-r from-slate-800/50 to-slate-900/50">
                <div className="flex items-center justify-between">
                  <h2 className="text-lg font-semibold text-white flex items-center">
                    <AlertTriangle className="h-5 w-5 mr-2 text-red-400" />
                    High-Risk Accounts
                  </h2>
                  <div className="flex items-center space-x-2">
                    <span className="bg-red-500/20 text-white px-2 py-1 rounded-full text-xs font-bold animate-pulse">
                      {mockAlerts.filter(a => a.level === 'HIGH').length} CRITICAL
                    </span>
                    <span className="text-slate-400 text-sm">
                      {mockAlerts.length} total flagged
                    </span>
                  </div>
                </div>
              </div>
              
              <div className="flex-1 overflow-y-auto p-4 space-y-3">
                {mockAlerts.map(alert => (
                  <div key={alert.id} className="bg-slate-800/50 rounded-lg p-4 border border-slate-700 cursor-pointer hover:bg-slate-700/50 transition-colors">
                    <div className="flex items-center justify-between mb-2">
                      <span className="font-semibold text-white">{alert.id}</span>
                      <span className="bg-red-500 text-white px-2 py-1 rounded-full text-xs font-bold">
                        {alert.level}
                      </span>
                    </div>
                    <div className="mb-2">
                      <div className="flex items-center justify-between text-sm mb-1">
                        <span className="text-slate-400">Risk Score</span>
                        <span className="text-white font-bold">{alert.score}/100</span>
                      </div>
                      <div className="w-full bg-slate-700 rounded-full h-2">
                        <div 
                          className="bg-gradient-to-r from-red-500 to-orange-500 h-2 rounded-full transition-all"
                          style={{ width: `${alert.score}%` }}
                        ></div>
                      </div>
                    </div>
                    <p className="text-sm text-slate-300 line-clamp-2">{alert.ai_summary}</p>
                  </div>
                ))}
              </div>
            </div>

            {/* Center Column - Graph Visualization */}
            <div className="flex-1 border-r border-slate-700/50 overflow-hidden flex flex-col">
              <div className="p-4 border-b border-slate-700/50">
                <h2 className="text-lg font-semibold text-white flex items-center">
                  <Shield className="h-5 w-5 mr-2 text-blue-400" />
                  Transaction Network Analysis
                  <div className="ml-2 flex items-center space-x-2">
                    <span className="bg-blue-500/20 text-white px-2 py-1 rounded-full text-xs font-bold animate-pulse">
                      LIVE
                    </span>
                  </div>
                </h2>
              </div>
              
              <div className="flex-1 flex items-center justify-center">
                <div className="text-center">
                  <div className="w-32 h-32 bg-gradient-to-br from-blue-500/20 to-purple-600/30 rounded-full flex items-center justify-center mb-4">
                    <Shield className="h-16 w-16 text-blue-400" />
                  </div>
                  <h3 className="text-xl font-semibold text-white mb-2">Network Visualization</h3>
                  <p className="text-slate-400">Select an account to view transaction network</p>
                  <div className="mt-6 grid grid-cols-3 gap-4 text-sm">
                    <div className="bg-slate-800/50 rounded-lg p-3">
                      <div className="text-red-400 font-bold">3</div>
                      <div className="text-slate-400">High Risk</div>
                    </div>
                    <div className="bg-slate-800/50 rounded-lg p-3">
                      <div className="text-yellow-400 font-bold">7</div>
                      <div className="text-slate-400">Medium Risk</div>
                    </div>
                    <div className="bg-slate-800/50 rounded-lg p-3">
                      <div className="text-green-400 font-bold">491</div>
                      <div className="text-slate-400">Low Risk</div>
                    </div>
                  </div>
                </div>
              </div>
            </div>

            {/* Right Column - Account Intelligence */}
            <div className="w-1/3 overflow-hidden flex flex-col">
              <div className="p-4 border-b border-slate-700/50">
                <h2 className="text-lg font-semibold text-white flex items-center">
                  <Brain className="h-5 w-5 mr-2 text-purple-400" />
                  Account Intelligence
                </h2>
              </div>
              
              <div className="flex-1 overflow-y-auto p-4">
                <div className="bg-slate-800/50 rounded-lg p-6 border border-slate-700">
                  <div className="text-center py-8">
                    <Brain className="h-16 w-16 text-purple-400 mx-auto mb-4" />
                    <h3 className="text-xl font-semibold text-white mb-2">AI Analysis</h3>
                    <p className="text-slate-400">Select an account to view detailed analysis</p>
                  </div>
                </div>
              </div>
            </div>
          </div>
        )}
      </main>

      {/* Status Bar */}
      <div className="fixed bottom-0 left-0 right-0 bg-slate-900/90 backdrop-blur-lg border-t border-slate-700/50 px-4 py-2 z-50">
        <div className="max-w-7xl mx-auto flex items-center justify-between">
          <div className="flex items-center space-x-4 text-sm text-slate-400">
            <span>System Status: </span>
            <span className="bg-green-500/20 text-white px-2 py-1 rounded-full text-xs font-bold">OPERATIONAL</span>
            <span>501 Accounts Monitored</span>
            <span>10,558 Transactions Analyzed</span>
            <span>5 AI Detectors Active</span>
          </div>
          <div className="text-sm text-slate-500">
            Last Update: {new Date().toLocaleString()}
          </div>
        </div>
      </div>
    </div>
  );
}

export default App;
