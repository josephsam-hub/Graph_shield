import React, { useEffect, useRef, useState } from 'react';
import CytoscapeComponent from 'react-cytoscapejs';
import COSEBilkent from 'cytoscape-cose-bilkent';
import cytoscape from 'cytoscape';
import { Network, Loader2 } from 'lucide-react';

// Register the layout
cytoscape.use(COSEBilkent);

const GraphView = ({ data, selectedAccount }) => {
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const layout = {
    name: 'cose-bilkent',
    animate: true,
    animationDuration: 1000,
    idealEdgeLength: 120,
    nodeRepulsion: 10000,
    fit: true,
    padding: 40,
    randomize: false,
  };

  const stylesheet = [
    {
      selector: 'node',
      style: {
        'background-color': (node) => {
          const risk = node.data('risk') || 0;
          if (risk > 70) return '#EF4444';      // Red for HIGH
          if (risk >= 40) return '#F59E0B';     // Amber for MEDIUM
          return '#10B981';                     // Green for LOW
        },
        'border-width': (node) => node.data('id') === selectedAccount ? 3 : 1,
        'border-color': (node) => node.data('id') === selectedAccount ? '#00D4FF' : '#374151',
        'color': '#FFFFFF',
        'text-valign': 'center',
        'text-halign': 'center',
        'width': 60,
        'height': 60,
        'font-size': '12px',
        'label': (node) => node.data('id').substring(0, 8),
        'text-outline-color': '#000000',
        'text-outline-width': 2,
        'text-wrap': 'ellipsis',
        'text-max-width': 80,
      }
    },
    {
      selector: 'edge',
      style: {
        'width': (edge) => Math.max(2, Math.min(8, (edge.data('amount') || 0) / 1000000)),
        'line-color': '#6B7280',
        'target-arrow-color': '#6B7280',
        'target-arrow-shape': 'triangle',
        'curve-style': 'bezier',
        'opacity': 0.8,
        'label': (edge) => {
          const amount = edge.data('amount') || 0;
          if (amount >= 1000000) {
            return `Rs.${(amount / 1000000).toFixed(1)}L`;
          }
          return `Rs.${(amount / 100000).toFixed(0)}K`;
        },
        'font-size': '10px',
        'color': '#FFFFFF',
        'text-rotation': 'autorotate',
        'text-margin-y': -10,
      }
    },
    {
      selector: 'node:selected',
      style: {
        'background-color': '#00D4FF',
        'border-width': 4,
        'border-color': '#FFFFFF',
      }
    },
    {
      selector: 'edge:selected',
      style: {
        'line-color': '#00D4FF',
        'target-arrow-color': '#00D4FF',
        'width': 4,
      }
    }
  ];

  useEffect(() => {
    if (data && (data.nodes.length > 0 || data.edges.length > 0)) {
      setLoading(false);
      setError(null);
    } else if (data) {
      setLoading(false);
      setError('No graph data available');
    }
  }, [data]);

  const handleCyReady = (cy) => {
    // Highlight the selected account with pulsing animation
    if (selectedAccount && cy.$id(selectedAccount).length > 0) {
      const selectedNode = cy.$id(selectedAccount);
      
      // Add pulsing animation
      selectedNode.style({
        'animation': 'pulse-slow 2s infinite',
        'box-shadow': '0 0 20px rgba(0, 212, 255, 0.8)',
      });

      // Center on selected node
      cy.center(selectedNode);
      cy.zoom(1.2);
    }
  };

  if (loading) {
    return (
      <div className="flex-1 flex items-center justify-center">
        <div className="flex flex-col items-center space-y-4 text-gray-400">
          <Loader2 className="h-8 w-8 animate-spin" />
          <span>Loading transaction network...</span>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="flex-1 flex items-center justify-center">
        <div className="flex flex-col items-center space-y-4 text-gray-400">
          <Network className="h-12 w-12" />
          <span>{error}</span>
        </div>
      </div>
    );
  }

  if (!data || data.nodes.length === 0) {
    return (
      <div className="flex-1 flex items-center justify-center">
        <div className="flex flex-col items-center space-y-4 text-gray-400">
          <Network className="h-12 w-12" />
          <span>No transaction data available</span>
          <p className="text-sm">Select an account to view its transaction network</p>
        </div>
      </div>
    );
  }

  return (
    <div className="flex-1 relative">
      <CytoscapeComponent
        elements={CytoscapeComponent.normalizeElements({
          nodes: data.nodes.map(node => ({
            data: {
              id: node.data.id,
              risk: node.data.risk,
              label: node.data.label,
              status: node.data.status,
              total_amount: node.data.total_amount,
              ...node.data
            }
          })),
          edges: data.edges.map(edge => ({
            data: {
              id: `${edge.data.source}-${edge.data.target}`,
              source: edge.data.source,
              target: edge.data.target,
              amount: edge.data.amount,
              timestamp: edge.data.timestamp,
              ...edge.data
            }
          }))
        })}
        layout={layout}
        style={{ width: '100%', height: '100%' }}
        stylesheet={stylesheet}
        cy={handleCyReady}
      />
      
      {/* Graph Legend */}
      <div className="absolute bottom-4 left-4 bg-gray-900 bg-opacity-90 p-3 rounded-lg text-xs">
        <div className="font-semibold mb-2">Risk Levels</div>
        <div className="flex items-center space-x-2 mb-1">
          <div className="w-3 h-3 bg-red-500 rounded-full"></div>
          <span>High (&gt;70)</span>
        </div>
        <div className="flex items-center space-x-2 mb-1">
          <div className="w-3 h-3 bg-amber-500 rounded-full"></div>
          <span>Medium (40-70)</span>
        </div>
        <div className="flex items-center space-x-2">
          <div className="w-3 h-3 bg-green-500 rounded-full"></div>
          <span>Low (&lt;40)</span>
        </div>
      </div>
    </div>
  );
};

export default GraphView;