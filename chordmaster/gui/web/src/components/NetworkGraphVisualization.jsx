import React, { useEffect, useRef, useState } from 'react';
import { Box, Typography, Paper, Slider, Select, MenuItem, FormControl, InputLabel } from '@mui/material';
import * as d3 from 'd3';

const NetworkGraphVisualization = ({ results, config, onNodeClick }) => {
  const svgRef = useRef(null);
  const [layoutType, setLayoutType] = useState('force_directed');
  const [colorScheme, setColorScheme] = useState('similarity');
  const [threshold, setThreshold] = useState(0.3);
  const [simulation, setSimulation] = useState(null);

  useEffect(() => {
    if (!results || results.length === 0 || !svgRef.current) {
      return;
    }

    const svg = d3.select(svgRef.current);
    svg.selectAll('*').remove();

    const width = svgRef.current.clientWidth || 800;
    const height = Math.max(400, window.innerHeight * 0.6);

    svg
      .attr('width', width)
      .attr('height', height)
      .style('background', '#fafafa');

    // Filter results based on similarity threshold
    const filteredResults = results.filter(result => 
      (result.similarity_score || 0) >= threshold
    );

    if (filteredResults.length === 0) {
      svg.append('text')
        .attr('x', width / 2)
        .attr('y', height / 2)
        .attr('text-anchor', 'middle')
        .attr('dy', '0.35em')
        .style('font-size', '14px')
        .style('fill', '#666')
        .text('No results above similarity threshold');
      return;
    }

    // Create nodes and links
    const nodes = filteredResults.map((result, index) => ({
      id: result.id,
      name: result.name || `Result ${result.id}`,
      similarity: result.similarity_score || 0,
      key: result.key || 'C',
      complexity: result.complexity || 3,
      length: result.length || 8,
      index: index
    }));

    const links = [];
    for (let i = 0; i < nodes.length; i++) {
      for (let j = i + 1; j < nodes.length; j++) {
        const similarity = Math.abs(nodes[i].similarity - nodes[j].similarity);
        if (similarity <= (1 - threshold)) {
          links.push({
            source: i,
            target: j,
            value: 1 - similarity
          });
        }
      }
    }

    // Create simulation
    const newSimulation = d3.forceSimulation(nodes)
      .force('link', d3.forceLink(links).id(d => d.index).distance(50).strength(0.1))
      .force('charge', d3.forceManyBody().strength(-200))
      .force('center', d3.forceCenter(width / 2, height / 2))
      .force('collision', d3.forceCollide().radius(30));

    setSimulation(newSimulation);

    // Create links
    const link = svg.append('g')
      .attr('class', 'links')
      .selectAll('line')
      .data(links)
      .enter()
      .append('line')
      .attr('stroke', '#99')
      .attr('stroke-opacity', 0.6)
      .attr('stroke-width', d => Math.max(1, d.value * 2));

    // Create nodes
    const node = svg.append('g')
      .attr('class', 'nodes')
      .selectAll('circle')
      .data(nodes)
      .enter()
      .append('g')
      .attr('transform', d => `translate(${d.x},${d.y})`)
      .call(d3.drag()
        .on('start', (event, d) => {
          if (!event.active) newSimulation.alphaTarget(0.3).restart();
          d.fx = d.x;
          d.fy = d.y;
        })
        .on('drag', (event, d) => {
          d.fx = event.x;
          d.fy = event.y;
        })
        .on('end', (event, d) => {
          if (!event.active) newSimulation.alphaTarget(0);
          d.fx = null;
          d.fy = null;
        }));

    // Add circles to nodes
    node.append('circle')
      .attr('r', d => {
        const baseSize = 15;
        const similarityFactor = (d.similarity || 0.5) * 2;
        return Math.max(10, baseSize * similarityFactor);
      })
      .attr('fill', d => {
        switch (colorScheme) {
          case 'similarity':
            const similarity = d.similarity || 0.5;
            return d3.interpolateViridis(similarity);
          case 'key':
            const keyColors = {
              'C': '#1f77b4', 'C#': '#ff7f0e', 'D': '#2ca02c', 'D#': '#d62728',
              'E': '#9467bd', 'F': '#8c564b', 'F#': '#e377c2', 'G': '#7f7f7f',
              'G#': '#bcbd22', 'A': '#17becf', 'A#': '#aec7e8', 'B': '#ffbb78'
            };
            return keyColors[d.key] || '#666';
          case 'complexity':
            const complexityScale = d3.scaleSequential(d3.interpolatePlasma)
              .domain([1, 5]);
            return complexityScale(d.complexity);
          case 'length':
            const lengthScale = d3.scaleSequential(d3.interpolateCividis)
              .domain([1, 32]);
            return lengthScale(d.length);
          default:
            return '#666';
        }
      })
      .attr('stroke', '#fff')
      .attr('stroke-width', 2)
      .style('cursor', 'pointer')
      .on('click', (event, d) => {
        if (onNodeClick) {
          onNodeClick(d.id);
        }
      })
      .on('mouseover', function(event, d) {
        d3.select(this).attr('r', d => Math.max(20, (d.similarity || 0.5) * 30));
        
        // Add tooltip
        const tooltip = svg.append('g')
          .attr('class', 'tooltip')
          .attr('transform', `translate(${event.x + 10},${event.y - 10})`);
        
        tooltip.append('rect')
          .attr('x', 0)
          .attr('y', -25)
          .attr('width', 150)
          .attr('height', 50)
          .attr('fill', 'rgba(0,0,0,0.8)')
          .attr('rx', 4);
        
        tooltip.append('text')
          .attr('x', 5)
          .attr('y', -10)
          .attr('fill', 'white')
          .attr('font-size', '12px')
          .text(d.name);
        
        tooltip.append('text')
          .attr('x', 5)
          .attr('y', 5)
          .attr('fill', 'white')
          .attr('font-size', '11px')
          .text(`Similarity: ${(d.similarity || 0).toFixed(2)}`);
        
        tooltip.append('text')
          .attr('x', 5)
          .attr('y', 20)
          .attr('fill', 'white')
          .attr('font-size', '11px')
          .text(`Key: ${d.key}, Complexity: ${d.complexity}`);
      })
      .on('mouseout', function(event, d) {
        d3.select(this).attr('r', d => Math.max(10, (d.similarity || 0.5) * 20));
        svg.selectAll('.tooltip').remove();
      });

    // Add labels to nodes
    node.append('text')
      .attr('x', 0)
      .attr('y', 25)
      .attr('text-anchor', 'middle')
      .attr('font-size', '10px')
      .attr('fill', '#333')
      .text(d => d.name.length > 10 ? d.name.substring(0, 10) + '...' : d.name);

    // Update positions on tick
    newSimulation.on('tick', () => {
      link
        .attr('x1', d => d.source.x)
        .attr('y1', d => d.source.y)
        .attr('x2', d => d.target.x)
        .attr('y2', d => d.target.y);

      node.attr('transform', d => `translate(${d.x},${d.y})`);
    });

    return () => {
      newSimulation.stop();
    };
  }, [results, layoutType, colorScheme, threshold, onNodeClick]);

  const handleLayoutChange = (event) => {
    setLayoutType(event.target.value);
  };

  const handleColorSchemeChange = (event) => {
    setColorScheme(event.target.value);
  };

  const handleThresholdChange = (event, newValue) => {
    setThreshold(newValue);
  };

  return (
    <Paper sx={{ p: 2, mb: 2 }}>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
        <Typography variant="h6">
          Network Graph Visualization
        </Typography>
        <Box sx={{ display: 'flex', gap: 2, alignItems: 'center' }}>
          <FormControl size="small" sx={{ minWidth: 120 }}>
            <InputLabel>Layout</InputLabel>
            <Select
              value={layoutType}
              label="Layout"
              onChange={handleLayoutChange}
            >
              <MenuItem value="force_directed">Force Directed</MenuItem>
              <MenuItem value="circular">Circular</MenuItem>
              <MenuItem value="hierarchical">Hierarchical</MenuItem>
              <MenuItem value="grid">Grid</MenuItem>
            </Select>
          </FormControl>
          <FormControl size="small" sx={{ minWidth: 120 }}>
            <InputLabel>Color Scheme</InputLabel>
            <Select
              value={colorScheme}
              label="Color Scheme"
              onChange={handleColorSchemeChange}
            >
              <MenuItem value="similarity">Similarity</MenuItem>
              <MenuItem value="key">Key</MenuItem>
              <MenuItem value="complexity">Complexity</MenuItem>
              <MenuItem value="length">Length</MenuItem>
            </Select>
          </FormControl>
        </Box>
      </Box>
      
      <Box sx={{ mb: 2 }}>
        <Typography variant="body2" gutterBottom>
          Similarity Threshold: {threshold.toFixed(2)}
        </Typography>
        <Slider
          value={threshold}
          onChange={handleThresholdChange}
          min={0.0}
          max={1.0}
          step={0.01}
          valueLabelDisplay="auto"
        />
      </Box>

      <Box sx={{ 
        border: '1px solid #e0e0e0', 
        borderRadius: 1, 
        overflow: 'hidden',
        minHeight: 400 
      }}>
        <svg ref={svgRef} style={{ width: '100%', height: '100%' }} />
      </Box>
      
      <Box sx={{ mt: 2, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <Typography variant="caption" color="text.secondary">
          Click on nodes to select, drag to reposition, scroll to zoom
        </Typography>
        <Typography variant="caption" color="text.secondary">
          Showing {results ? results.filter(r => (r.similarity_score || 0) >= threshold).length : 0} of {results ? results.length : 0} results
        </Typography>
      </Box>
    </Paper>
  );
};

export default NetworkGraphVisualization;