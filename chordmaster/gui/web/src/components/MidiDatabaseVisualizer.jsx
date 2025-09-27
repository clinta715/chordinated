import React, { useState, useMemo } from 'react';
import { Box, Typography, Paper, Tabs, Tab, Alert } from '@mui/material';
import NetworkGraphVisualization from './NetworkGraphVisualization.jsx';
import TimelineVisualization from './TimelineVisualization.jsx';
import VisualizationFilter from './VisualizationFilter.jsx';
import ExportVisualization from './ExportVisualization.jsx';

const MidiDatabaseVisualizer = ({ results, config }) => {
  const [activeTab, setActiveTab] = useState(0);
  const [filteredResults, setFilteredResults] = useState(results || []);
  const [filters, setFilters] = useState({});
  const [selectedItems, setSelectedItems] = useState([]);
  const [exportStatus, setExportStatus] = useState(null);

  const handleFilterChange = (filtered, filterObj) => {
    setFilteredResults(filtered);
    setFilters(filterObj);
  };

  const handleNodeClick = (nodeId) => {
    setSelectedItems(prev => 
      prev.includes(nodeId) 
        ? prev.filter(id => id !== nodeId)
        : [...prev, nodeId]
    );
  };

  const handleSelectionChange = (selectedIds) => {
    setSelectedItems(selectedIds);
  };

  const handleExportComplete = (format, result) => {
    setExportStatus({
      format,
      timestamp: new Date().toISOString(),
      success: true
    });
    setTimeout(() => setExportStatus(null), 3000);
  };

  const handleTabChange = (event, newValue) => {
    setActiveTab(newValue);
  };

  // Get SVG ref for export functionality
  const svgRefs = {
    network: React.useRef(null),
    timeline: React.useRef(null)
 };

  const visualizationComponents = {
    network: (
      <NetworkGraphVisualization
        ref={svgRefs.network}
        results={filteredResults}
        config={config}
        onNodeClick={handleNodeClick}
      />
    ),
    timeline: (
      <TimelineVisualization
        ref={svgRefs.timeline}
        results={filteredResults}
        config={config}
        onSelectionChange={handleSelectionChange}
      />
    )
  };

  return (
    <Paper sx={{ p: 3, minHeight: 600 }}>
      <Typography variant="h5" gutterBottom>
        MIDI Database Visualizer
      </Typography>
      
      <Typography variant="body2" color="text.secondary" sx={{ mb: 3 }}>
        Explore and analyze your MIDI chord progression database with interactive visualizations
      </Typography>

      {/* Export Status */}
      {exportStatus && (
        <Alert severity="success" sx={{ mb: 2 }}>
          Successfully exported as {exportStatus.format.toUpperCase()} at {new Date(exportStatus.timestamp).toLocaleTimeString()}
        </Alert>
      )}

      {/* Filter Section */}
      <VisualizationFilter
        results={results}
        onFilterChange={handleFilterChange}
      />

      {/* Export Section */}
      <ExportVisualization
        results={filteredResults}
        svgRef={activeTab === 0 ? svgRefs.network : svgRefs.timeline}
        title={activeTab === 0 ? "Network Graph" : "Timeline Visualization"}
        onExportComplete={handleExportComplete}
      />

      {/* Visualization Tabs */}
      <Box sx={{ borderBottom: 1, borderColor: 'divider', mb: 2 }}>
        <Tabs value={activeTab} onChange={handleTabChange} aria-label="visualization tabs">
          <Tab label={`Network Graph (${filteredResults.length})`} />
          <Tab label={`Timeline (${filteredResults.length})`} />
        </Tabs>
      </Box>

      <Box sx={{ height: 500, overflow: 'auto' }}>
        {activeTab === 0 && visualizationComponents.network}
        {activeTab === 1 && visualizationComponents.timeline}
      </Box>

      {/* Summary Statistics */}
      <Box sx={{ mt: 3, p: 2, backgroundColor: '#f5f5', borderRadius: 1 }}>
        <Typography variant="subtitle2" gutterBottom>
          Database Statistics
        </Typography>
        <Box sx={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: 2 }}>
          <Box>
            <Typography variant="caption" color="text.secondary">Total Items</Typography>
            <Typography variant="h6">{results?.length || 0}</Typography>
          </Box>
          <Box>
            <Typography variant="caption" color="text.secondary">Filtered Items</Typography>
            <Typography variant="h6">{filteredResults.length}</Typography>
          </Box>
          <Box>
            <Typography variant="caption" color="text.secondary">Selected Items</Typography>
            <Typography variant="h6">{selectedItems.length}</Typography>
          </Box>
          <Box>
            <Typography variant="caption" color="text.secondary">Active Filters</Typography>
            <Typography variant="h6">{Object.keys(filters).filter(key => 
              filters[key] && 
              ((Array.isArray(filters[key]) && filters[key].length > 0) || 
               (typeof filters[key] === 'object' && filters[key].length !== undefined))
            ).length}</Typography>
          </Box>
        </Box>
      </Box>

      {/* Instructions */}
      <Box sx={{ mt: 2, p: 2, backgroundColor: '#e3f2fd', borderRadius: 1 }}>
        <Typography variant="subtitle2" gutterBottom>
          Usage Instructions
        </Typography>
        <Typography variant="body2" color="text.secondary" component="div">
          <ul>
            <li>Use the filter panel above to narrow down your results by key, mode, complexity, etc.</li>
            <li>Switch between Network Graph and Timeline views using the tabs</li>
            <li>Click on nodes in the Network Graph or points in the Timeline to select items</li>
            <li>Use the export button to save visualizations in different formats</li>
            <li>Drag nodes in the Network Graph to reposition them for better viewing</li>
          </ul>
        </Typography>
      </Box>
    </Paper>
  );
};

export default MidiDatabaseVisualizer;