import React from 'react';

const RiskBadge = ({ level, score, className = '' }) => {
  const getBadgeStyles = (level) => {
    switch (level) {
      case 'HIGH':
        return 'bg-red-500 text-white border-red-600';
      case 'MEDIUM':
        return 'bg-amber-500 text-white border-amber-600';
      case 'LOW':
        return 'bg-green-500 text-white border-green-600';
      default:
        return 'bg-gray-500 text-white border-gray-600';
    }
  };

  const getScoreColor = (score) => {
    if (score > 70) return 'text-red-400';
    if (score >= 40) return 'text-amber-400';
    return 'text-green-400';
  };

  if (!level) return null;

  return (
    <div className={`inline-flex items-center px-2 py-1 rounded-full text-xs font-bold border ${getBadgeStyles(level)} ${className}`}>
      <span className="mr-1">{level}</span>
      {score && (
        <span className={`ml-1 text-xs ${getScoreColor(score)}`}>
          ({score}/100)
        </span>
      )}
    </div>
  );
};

export default RiskBadge;