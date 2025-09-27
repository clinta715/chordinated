import React, { useState, useEffect, useRef } from 'react';
import {
  Box,
  Typography,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Slider,
  Button,
  ButtonGroup,
  ToggleButton,
  ToggleButtonGroup,
  Paper,
  IconButton,
  Tooltip,
} from '@mui/material';
import {
  ZoomIn as ZoomInIcon,
  ZoomOut as ZoomOutIcon,
  Refresh as RefreshIcon,
  ViewList as ListViewIcon,
  BubbleChart as NetworkIcon,
  GridOn as MatrixIcon,
  Timeline as TimelineIcon,
  Image as ExportImageIcon,
  GetApp as ExportDataIcon,
} from '@mui/icons-material';
import * as d3 from 'd3';

const SimilarityViewer = ({
  results = [],
  onSelectionChange,
  config = null
}) => {
  const [viewMode, setViewMode] = useState('network');
  const [similarityThreshold, setSimilarityThreshold] = useState(0.3);
  const [selectedNodes, setSelectedNodes] = useState([]);
  const [hoveredNode, setHoveredNode] = useState(null);

  const svgRef = useRef(null);
  const containerRef = useRef(null);

  const width = 800;
  const height = 600;

  // Filter results based on threshold
  const filteredResults = results.filter(result =>
    (1 - result.distance) >= similarityThreshold
  );

  // Handle view mode change
  const handleViewModeChange = (event, newMode) => {
    if (newMode) {
      setViewMode(newMode);
      setSelectedNodes([]);
    }
  };

  // Handle threshold change
  const handleThresholdChange = (event, newValue) => {
    setSimilarityThreshold(newValue);
  };

  // Handle node selection
  const handleNodeClick = (nodeId) => {
    setSelectedNodes(prev => {
      const isSelected = prev.includes(nodeId);
      const newSelection = isSelected
        ? prev.filter(id => id !== nodeId)
        : [...prev, nodeId];

      // Notify parent component
      if (onSelectionChange) {
        onSelectionChange(newSelection);
      }

      return newSelection;
    });
  };

  // Export visualization as image
  const handleExportImage = () => {
    if (!svgRef.current) return;

    const svgElement = svgRef.current;
    const serializer = new XMLSerializer();
    const svgString = serializer.serializeToString(svgElement);

    const canvas = document.createElement('canvas');
    const ctx = canvas.getContext('2d');
    canvas.width = width;
    canvas.height = height;

    const img = new Image();
    const svgBlob = new Blob([svgString], { type: 'image/svg+xml;charset=utf-8' });
    const url = URL.createObjectURL(svgBlob);

    img.onload = () => {
      ctx.drawImage(img, 0, 0);
      const link = document.createElement('a');
      link.download = `similarity-visualization-${Date.now()}.png`;
      link.href = canvas.toDataURL();
      link.click();

      URL.revokeObjectURL(url);
    };

    img.src = url;
  };

  // Export data as JSON
  const handleExportData = () => {
    const exportData = {
      timestamp: new Date().toISOString(),
      threshold: similarityThreshold,
      results: filteredResults,
      selectedNodes,
      viewMode,
    };

    const dataStr = JSON.stringify(exportData, null, 2);
    const dataBlob = new Blob([dataStr], { type: 'application/json' });
    const url = URL.createObjectURL(dataBlob);

    const link = document.createElement('a');
    link.download = `similarity-data-${Date.now()}.json`;
    link.href = url;
    link.click();

    URL.revokeObjectURL(url);
  };

  // Render network graph
  const renderNetworkGraph = () => {
    if (!svgRef.current || filteredResults.length === 0) return;

    const svg = d3.select(svgRef.current);
    svg.selectAll("*").remove(); // Clear previous content

    // Create simulation
    const simulation = d3.forceSimulation(filteredResults)
      .force("link", d3.forceLink().id(d => d.id).distance(100).strength(0.1))
      .force("charge", d3.forceManyBody().strength(-300))
      .force("center", d3.forceCenter(width / 2, height / 2))
      .force("collision", d3.forceCollide().radius(20));

    // Create links (similarity connections)
    const links = [];
    for (let i = 0; i < filteredResults.length; i++) {
      for (let j = i + 1; j < filteredResults.length; j++) {
        const similarity = 1 - Math.abs(filteredResults[i].distance - filteredResults[j].distance);
        if (similarity >= similarityThreshold) {
          links.push({
            source: filteredResults[i].id,
            target: filteredResults[j].id,
            value: similarity,
          });
        }
      }
    }

    // Draw links
    const link = svg.append("g")
      .attr("class", "links")
      .selectAll("line")
      .data(links)
      .enter().append("line")
      .attr("stroke", d => d3.interpolateViridis(d.value))
      .attr("stroke-width", d => Math.sqrt(d.value) * 3)
      .attr("stroke-opacity", 0.6);

    // Draw nodes
    const node = svg.append("g")
      .attr("class", "nodes")
      .selectAll("circle")
      .data(filteredResults)
      .enter().append("circle")
      .attr("r", d => {
        const baseRadius = 8;
        const complexity = d.metadata?.complexity || 3;
        return baseRadius + (complexity - 1) * 2;
      })
      .attr("fill", d => {
        const similarity = 1 - d.distance;
        return d3.interpolatePlasma(similarity);
      })
      .attr("stroke", d => selectedNodes.includes(d.id) ? "#fff" : "#333")
      .attr("stroke-width", d => selectedNodes.includes(d.id) ? 3 : 2)
      .style("cursor", "pointer")
      .on("click", (event, d) => handleNodeClick(d.id))
      .on("mouseover", (event, d) => setHoveredNode(d))
      .on("mouseout", () => setHoveredNode(null))
      .call(d3.drag()
        .on("start", (event, d) => {
          if (!event.active) simulation.alphaTarget(0.3).restart();
          d.fx = d.x;
          d.fy = d.y;
        })
        .on("drag", (event, d) => {
          d.fx = event.x;
          d.fy = event.y;
        })
        .on("end", (event, d) => {
          if (!event.active) simulation.alphaTarget(0);
          d.fx = null;
          d.fy = null;
        }));

    // Add labels
    const labels = svg.append("g")
      .attr("class", "labels")
      .selectAll("text")
      .data(filteredResults)
      .enter().append("text")
      .attr("dx", 12)
      .attr("dy", ".35em")
      .attr("font-size", "10px")
      .attr("fill", "#333")
      .style("pointer-events", "none")
      .text(d => d.metadata?.filename || d.id);

    // Update positions on simulation tick
    simulation.on("tick", () => {
      link
        .attr("x1", d => d.source.x)
        .attr("y1", d => d.source.y)
        .attr("x2", d => d.target.x)
        .attr("y2", d => d.target.y);

      node
        .attr("cx", d => d.x)
        .attr("cy", d => d.y);

      labels
        .attr("x", d => d.x)
        .attr("y", d => d.y);
    });

    // Add legend
    const legend = svg.append("g")
      .attr("class", "legend")
      .attr("transform", `translate(20, 20)`);

    legend.append("text")
      .attr("x", 0)
      .attr("y", 0)
      .attr("font-size", "12px")
      .attr("font-weight", "bold")
      .text("Similarity Scale");

    const legendScale = d3.scaleSequential(d3.interpolateViridis)
      .domain([0, 1]);

    const legendAxis = d3.axisBottom(legendScale)
      .ticks(5)
      .tickFormat(d3.format(".2f"));

    const legendGroup = legend.append("g")
      .attr("transform", "translate(0, 10)");

    legendGroup.selectAll("rect")
      .data(d3.range(0, 1.1, 0.1))
      .enter().append("rect")
      .attr("x", d => d * 100)
      .attr("width", 10)
      .attr("height", 15)
      .attr("fill", d => d3.interpolateViridis(d));

    legendGroup.append("g")
      .attr("transform", "translate(0, 25)")
      .call(legendAxis);
  };

  // Render matrix view
  const renderMatrixView = () => {
    if (!svgRef.current || filteredResults.length === 0) return;

    const svg = d3.select(svgRef.current);
    svg.selectAll("*").remove();

    const cellSize = Math.min(width / filteredResults.length, height / filteredResults.length, 30);
    const matrixSize = cellSize * filteredResults.length;

    // Create matrix data
    const matrixData = [];
    for (let i = 0; i < filteredResults.length; i++) {
      for (let j = 0; j < filteredResults.length; j++) {
        const similarity = 1 - Math.abs(filteredResults[i].distance - filteredResults[j].distance);
        if (similarity >= similarityThreshold) {
          matrixData.push({
            x: j,
            y: i,
            value: similarity,
            sourceId: filteredResults[i].id,
            targetId: filteredResults[j].id,
          });
        }
      }
    }

    // Draw matrix cells
    svg.selectAll("rect")
      .data(matrixData)
      .enter().append("rect")
      .attr("x", d => d.x * cellSize)
      .attr("y", d => d.y * cellSize)
      .attr("width", cellSize)
      .attr("height", cellSize)
      .attr("fill", d => d3.interpolateViridis(d.value))
      .attr("stroke", "#fff")
      .attr("stroke-width", 1)
      .style("cursor", "pointer")
      .on("click", d => {
        handleNodeClick(d.sourceId);
        handleNodeClick(d.targetId);
      })
      .on("mouseover", (event, d) => {
        setHoveredNode({ id: `${d.sourceId}-${d.targetId}`, similarity: d.value });
      })
      .on("mouseout", () => setHoveredNode(null));

    // Add row labels
    svg.selectAll(".row-label")
      .data(filteredResults)
      .enter().append("text")
      .attr("class", "row-label")
      .attr("x", -5)
      .attr("y", (d, i) => i * cellSize + cellSize / 2)
      .attr("text-anchor", "end")
      .attr("dominant-baseline", "middle")
      .attr("font-size", "8px")
      .text((d, i) => d.metadata?.filename || d.id);

    // Add column labels
    svg.selectAll(".col-label")
      .data(filteredResults)
      .enter().append("text")
      .attr("class", "col-label")
      .attr("x", (d, i) => i * cellSize + cellSize / 2)
      .attr("y", -5)
      .attr("text-anchor", "middle")
      .attr("font-size", "8px")
      .text((d, i) => d.metadata?.filename || d.id)
      .attr("transform", (d, i) => `rotate(-45, ${i * cellSize + cellSize / 2}, -5)`);
  };

  // Render timeline view
  const renderTimelineView = () => {
    if (!svgRef.current || filteredResults.length === 0) return;

    const svg = d3.select(svgRef.current);
    svg.selectAll("*").remove();

    const margin = { top: 20, right: 20, bottom: 40, left: 60 };
    const innerWidth = width - margin.left - margin.right;
    const innerHeight = height - margin.top - margin.bottom;

    // Sort results by creation time or length
    const sortedResults = [...filteredResults].sort((a, b) => {
      const aTime = new Date(a.metadata?.created_at || 0).getTime();
      const bTime = new Date(b.metadata?.created_at || 0).getTime();
      return aTime - bTime;
    });

    const xScale = d3.scaleTime()
      .domain(d3.extent(sortedResults, d => new Date(d.metadata?.created_at || 0)))
      .range([0, innerWidth]);

    const yScale = d3.scaleLinear()
      .domain([0, d3.max(sortedResults, d => d.metadata?.length || 32)])
      .range([innerHeight, 0]);

    // Draw timeline
    const timeline = svg.append("g")
      .attr("transform", `translate(${margin.left}, ${margin.top})`);

    // Draw axes
    timeline.append("g")
      .attr("transform", `translate(0, ${innerHeight})`)
      .call(d3.axisBottom(xScale));

    timeline.append("g")
      .call(d3.axisLeft(yScale));

    // Draw data points
    timeline.selectAll("circle")
      .data(sortedResults)
      .enter().append("circle")
      .attr("cx", d => xScale(new Date(d.metadata?.created_at || 0)))
      .attr("cy", d => yScale(d.metadata?.length || 32))
      .attr("r", d => {
        const similarity = 1 - d.distance;
        return 3 + similarity * 7;
      })
      .attr("fill", d => d3.interpolatePlasma(1 - d.distance))
      .attr("stroke", d => selectedNodes.includes(d.id) ? "#fff" : "#333")
      .attr("stroke-width", d => selectedNodes.includes(d.id) ? 2 : 1)
      .style("cursor", "pointer")
      .on("click", (event, d) => handleNodeClick(d.id))
      .on("mouseover", (event, d) => setHoveredNode(d))
      .on("mouseout", () => setHoveredNode(null));

    // Add labels
    timeline.selectAll("text")
      .data(sortedResults)
      .enter().append("text")
      .attr("x", d => xScale(new Date(d.metadata?.created_at || 0)))
      .attr("y", d => yScale(d.metadata?.length || 32) - 10)
      .attr("text-anchor", "middle")
      .attr("font-size", "8px")
      .text(d => d.metadata?.filename || d.id);
  };

  // Re-render when data or settings change
  useEffect(() => {
    if (viewMode === 'network') {
      renderNetworkGraph();
    } else if (viewMode === 'matrix') {
      renderMatrixView();
    } else if (viewMode === 'timeline') {
      renderTimelineView();
    }
  }, [filteredResults, viewMode, similarityThreshold, selectedNodes]);

  return (
    <Box sx={{ mb: 3 }}>
      {/* Controls */}
      <Paper sx={{ p: 2, mb: 2 }}>
        <Box sx={{ display: 'flex', alignItems: 'center', gap: 2, flexWrap: 'wrap' }}>
          {/* View Mode Toggle */}
          <ToggleButtonGroup
            value={viewMode}
            exclusive
            onChange={handleViewModeChange}
            aria-label="view mode"
          >
            <ToggleButton value="network" aria-label="network view">
              <NetworkIcon />
            </ToggleButton>
            <ToggleButton value="matrix" aria-label="matrix view">
              <MatrixIcon />
            </ToggleButton>
            <ToggleButton value="timeline" aria-label="timeline view">
              <TimelineIcon />
            </ToggleButton>
          </ToggleButtonGroup>

          {/* Similarity Threshold */}
          <Box sx={{ minWidth: 200 }}>
            <Typography gutterBottom>Similarity Threshold</Typography>
            <Slider
              value={similarityThreshold}
              onChange={handleThresholdChange}
              min={0}
              max={1}
              step={0.1}
              valueLabelDisplay="auto"
              valueLabelFormat={(value) => `${Math.round(value * 100)}%`}
            />
          </Box>

          {/* Export Buttons */}
          <ButtonGroup variant="outlined" size="small">
            <Button
              startIcon={<ExportImageIcon />}
              onClick={handleExportImage}
              disabled={filteredResults.length === 0}
            >
              Export Image
            </Button>
            <Button
              startIcon={<ExportDataIcon />}
              onClick={handleExportData}
              disabled={filteredResults.length === 0}
            >
              Export Data
            </Button>
          </ButtonGroup>
        </Box>
      </Paper>

      {/* Visualization */}
      <Paper sx={{ p: 2 }}>
        <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
          <Typography variant="h6">
            Similarity Visualization ({filteredResults.length} results)
          </Typography>

          {/* Zoom Controls for Network View */}
          {viewMode === 'network' && (
            <Box sx={{ display: 'flex', gap: 1 }}>
              <Tooltip title="Zoom In">
                <IconButton size="small">
                  <ZoomInIcon />
                </IconButton>
              </Tooltip>
              <Tooltip title="Zoom Out">
                <IconButton size="small">
                  <ZoomOutIcon />
                </IconButton>
              </Tooltip>
              <Tooltip title="Reset View">
                <IconButton size="small">
                  <RefreshIcon />
                </IconButton>
              </Tooltip>
            </Box>
          )}
        </Box>

        {/* SVG Container */}
        <Box
          ref={containerRef}
          sx={{
            border: '1px solid',
            borderColor: 'divider',
            borderRadius: 1,
            overflow: 'hidden',
            backgroundColor: 'background.paper',
          }}
        >
          <svg
            ref={svgRef}
            width={width}
            height={height}
            viewBox={`0 0 ${width} ${height}`}
            style={{ display: 'block' }}
          />
        </Box>

        {/* Hover Information */}
        {hoveredNode && (
          <Paper sx={{ p: 2, mt: 2, backgroundColor: 'grey.100' }}>
            <Typography variant="body2">
              <strong>
                {hoveredNode.metadata?.filename || hoveredNode.id}
              </strong>
            </Typography>
            {hoveredNode.metadata && (
              <Typography variant="caption" color="text.secondary">
                Key: {hoveredNode.metadata.key || 'Unknown'} |
                Mode: {hoveredNode.metadata.mode || 'Unknown'} |
                Length: {hoveredNode.metadata.length || 'Unknown'} |
                Complexity: {hoveredNode.metadata.complexity || 'Unknown'}
              </Typography>
            )}
            {hoveredNode.similarity && (
              <Typography variant="caption" color="text.secondary">
                Similarity: {Math.round(hoveredNode.similarity * 100)}%
              </Typography>
            )}
          </Paper>
        )}
      </Paper>
    </Box>
  );
};

export default SimilarityViewer;