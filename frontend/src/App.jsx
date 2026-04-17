import React, { useState, useEffect, useCallback } from 'react';
import { Shield, Activity, AlertTriangle, Brain } from 'lucide-react';
import AlertList from './components/AlertList';
import GraphView from './components/GraphView';
import NodePanel from './components/NodePanel';
import { graphshieldAPI } from './api/graphshield';

function App() {
  const [alerts, setAlerts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [selectedAlert, setSelectedAlert] = useState(null);
  const [graphData, setGraphData] = useState({ nodes: [], edges: [] });
  const [graphLoading, setGraphLoading] = useState(false);
  const [stats, setStats] = useState({ total: 0, high: 0, transactions: 0, patterns: 0 });

  const fetchAlerts = useCallback(async () => {
    setLoading(true);
    try {
      const data = await graphshieldAPI.getAlerts(0, 50);
      const sorted = Array.isArray(data) ? data.sort((a, b) => (b.score || 0) - (a.score || 0)) : [];
      setAlerts(sorted);
      setStats({
        total: sorted.length,
        high: sorted.filter(a => a.level === 'HIGH').length,
        transactions: 10058,
        patterns: sorted.reduce((acc, a) => acc + (a.detectors_fired?.length || 0), 0),
      });
    } catch (e) {
      console.error('Failed to fetch alerts:', e);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => { fetchAlerts(); }, [fetchAlerts]);

  const handleSelectAlert = async (alert) => {
    // Get full detail (with ai_summary, detectors_fired) if not already present
    let fullAlert = alert;
    if (!alert.detectors_fired) {
      try {
        const detail = await graphshieldAPI.getAccountAlert(alert.id);
        if (detail && !detail.error) fullAlert = { ...alert, ...detail };
      } catch (e) { /* use what we have */ }
    }
    setSelectedAlert(fullAlert);

    setGraphLoading(true);
    try {
      const data = await graphshieldAPI.getGraph(fullAlert.id, 3);
      setGraphData(data || { nodes: [], edges: [] });
    } catch (e) {
      setGraphData({ nodes: [], edges: [] });
    } finally {
      setGraphLoading(false);
    }
  };

  const handleGenerateSTR = async () => {
    if (!selectedAlert) return;
    await graphshieldAPI.generateSTR(selectedAlert.id);
  };

  return (
    <div className="h-screen flex flex-col bg-[#0A1628] text-white overflow-hidden">
      {/* Top Nav */}
      <header className="flex items-center justify-between px-6 py-3 bg-[#0D1F3C] border-b border-gray-700 shrink-0">
        <div className="flex items-center space-x-3">
          <Shield className="h-6 w-6 text-cyan-400" />
          <span className="text-xl font-black tracking-tight text-white">GraphShield</span>
          <span className="text-xs text-gray-400 hidden md:block">AI-Powered Fund Flow Intelligence</span>
        </div>
        <div className="flex items-center space-x-6 text-sm text-gray-400">
          <span className="flex items-center space-x-1">
            <div className="w-2 h-2 bg-green-400 rounded-full animate-pulse"></div>
            <span>LIVE</span>
          </span>
          <span>{stats.total} Accounts</span>
          <span>{stats.high} HIGH Risk</span>
          <span>{stats.transactions.toLocaleString()} Transactions</span>
        </div>
      </header>

      {/* Stats Bar */}
      <div className="grid grid-cols-4 gap-px bg-gray-700 shrink-0">
        {[
          { icon: Shield,        label: 'Accounts Monitored', value: stats.total,        color: 'text-blue-400' },
          { icon: AlertTriangle, label: 'High Risk Alerts',   value: stats.high,         color: 'text-red-400' },
          { icon: Activity,      label: 'Transactions',       value: stats.transactions.toLocaleString(), color: 'text-green-400' },
          { icon: Brain,         label: 'Patterns Detected',  value: stats.patterns,     color: 'text-purple-400' },
        ].map(({ icon: Icon, label, value, color }) => (
          <div key={label} className="bg-[#0D1F3C] px-4 py-2 flex items-center space-x-3">
            <Icon className={`h-5 w-5 ${color}`} />
            <div>
              <div className={`text-lg font-bold ${color}`}>{value}</div>
              <div className="text-xs text-gray-400">{label}</div>
            </div>
          </div>
        ))}
      </div>

      {/* 3-Column Layout */}
      <div className="flex flex-1 overflow-hidden">
        {/* Left: Alert List */}
        <div className="w-72 flex flex-col border-r border-gray-700 bg-[#0D1F3C]">
          <div className="px-4 py-2 border-b border-gray-700 text-xs font-semibold text-gray-400 uppercase tracking-wider">
            High-Risk Accounts
          </div>
          <AlertList
            alerts={alerts}
            loading={loading}
            selectedId={selectedAlert?.id}
            onSelect={handleSelectAlert}
            onRefresh={fetchAlerts}
          />
        </div>

        {/* Center: Graph View */}
        <div className="flex-1 flex flex-col bg-[#0A1628]">
          <div className="px-4 py-2 border-b border-gray-700 text-xs font-semibold text-gray-400 uppercase tracking-wider">
            Transaction Network — Graph View
          </div>
          {graphLoading ? (
            <div className="flex-1 flex items-center justify-center">
              <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-cyan-400"></div>
            </div>
          ) : (
            <GraphView data={graphData} selectedAccount={selectedAlert?.id} />
          )}
        </div>

        {/* Right: Node Panel */}
        <div className="w-80 flex flex-col border-l border-gray-700 bg-[#0D1F3C]">
          <div className="px-4 py-2 border-b border-gray-700 text-xs font-semibold text-gray-400 uppercase tracking-wider">
            Account Detail
          </div>
          <NodePanel alert={selectedAlert} onGenerateSTR={handleGenerateSTR} />
        </div>
      </div>
    </div>
  );
}

export default App;
