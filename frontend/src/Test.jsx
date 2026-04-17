import React from 'react';

const Test = () => {
  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900 flex items-center justify-center">
      <div className="text-center">
        <h1 className="text-4xl font-bold text-white mb-4">GraphShield Test</h1>
        <p className="text-xl text-slate-300">UI Components Working!</p>
        <div className="mt-8 bg-slate-800 rounded-lg p-6 border border-slate-700">
          <h2 className="text-2xl font-semibold text-blue-400 mb-2">System Status</h2>
          <p className="text-green-400">All components loaded successfully</p>
        </div>
      </div>
    </div>
  );
};

export default Test;
