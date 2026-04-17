import React from 'react';
import { AlertTriangle, Shield, Activity, Brain, BarChart3, Monitor } from 'lucide-react';

function App() {
  // Mock data for demo
  const mockAlerts = [
    {
      id: 'ACC0001',
      score: 94.0,
      level: 'HIGH',
      ai_summary: 'Account ACC0001 engaged in sophisticated round-trip money laundering, transferring Rs.47L through 4 shell accounts within 72 hours.',
    },
    {
      id: 'ACC0005',
      score: 76.3,
      level: 'HIGH',
      ai_summary: 'Account ACC0005 shows classic transaction structuring with 24 small transfers under Rs.50K threshold.',
    }
  ];

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900">
      {/* Header */}
      <header className="bg-slate-900/80 backdrop-blur-lg border-b border-slate-700/50">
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
              <button className="flex items-center space-x-2 px-3 py-2 rounded-lg text-sm font-medium bg-purple-600 text-white">
                <Monitor className="h-4 w-4" />
                <span>Advanced Analytics</span>
              </button>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="relative z-10">
        {/* Advanced Analytics Dashboard */}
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
                <div className="absolute -top-1 -right-1 w-3 h-3 bg-red-500 rounded-full animate-pulse"></div>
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
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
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
