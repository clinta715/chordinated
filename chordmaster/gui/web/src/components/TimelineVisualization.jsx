import React, { useEffect, useRef, useState } from 'react';
import { Box, Typography, Paper, Slider, Select, MenuItem, FormControl, InputLabel, Checkbox, FormControlLabel } from '@mui/material';
import * as d3 from 'd3';

const TimelineVisualization = ({ results, config, onSelectionChange }) => {
  const svgRef = useRef(null);
  const [timeRange, setTimeRange] = useState([0, 1]);
  const [showSimilarity, setShowSimilarity] = useState(true);
  const [showComplexity, setShowComplexity] = useState(true);
  const [showKeyChanges, setShowKeyChanges] = useState(true);
  const [selectedTimeRange, setSelectedTimeRange] = useState(null);

  useEffect(() => {
    if (!results || results.length === 0 || !svgRef.current) {
      return;
    }

    const svg = d3.select(svgRef.current);
    svg.selectAll('*').remove();

    const width = svgRef.current.clientWidth || 800;
    const height = 400;
    const margin = { top: 40, right: 40, bottom: 60, left: 60 };

    svg
      .attr('width', width)
      .attr('height', height)
      .style('background', '#fafafa');

    // Filter and sort results by timestamp if available
    const sortedResults = results
      .filter(result => result.timestamp || result.similarity_score !== undefined)
      .sort((a, b) => {
        if (a.timestamp && b.timestamp) {
          return new Date(a.timestamp) - new Date(b.timestamp);
        }
        return 0;
      });

    if (sortedResults.length === 0) {
      svg.append('text')
        .attr('x', width / 2)
        .attr('y', height / 2)
        .attr('text-anchor', 'middle')
        .attr('dy', '0.35em')
        .style('font-size', '14px')
        .style('fill', '#666')
        .text('No timestamped results available');
      return;
    }

    // Create scales
    const xScale = d3.scaleTime()
      .domain(d3.extent(sortedResults, d => new Date(d.timestamp || Date.now())))
      .range([margin.left, width - margin.right]);

    const ySimilarityScale = d3.scaleLinear()
      .domain([0, 1])
      .range([height - margin.bottom, margin.top]);

    const yComplexityScale = d3.scaleLinear()
      .domain([0, 5])
      .range([height - margin.bottom, margin.top]);

    // Draw axes
    const xAxis = d3.axisBottom(xScale)
      .ticks(6)
      .tickFormat(d3.timeFormat('%H:%M'));

    const yAxisSimilarity = d3.axisLeft(ySimilarityScale)
      .ticks(5);

    const xAxisGroup = svg.append('g')
      .attr('class', 'x-axis')
      .attr('transform', `translate(0, ${height - margin.bottom})`)
      .call(xAxis);

    const yAxisGroup = svg.append('g')
      .attr('class', 'y-axis')
      .attr('transform', `translate(${margin.left}, 0)`)
      .call(yAxisSimilarity);

    // Add axis labels
    svg.append('text')
      .attr('transform', `translate(${width / 2}, ${height - 10})`)
      .style('text-anchor', 'middle')
      .style('font-size', '12px')
      .style('fill', '#666')
      .text('Time');

    svg.append('text')
      .attr('transform', 'rotate(-90)')
      .attr('y', 15)
      .attr('x', -height / 2)
      .style('text-anchor', 'middle')
      .style('font-size', '12px')
      .style('fill', '#666')
      .text('Similarity / Complexity');

    // Draw similarity line
    if (showSimilarity) {
      const similarityLine = d3.line()
        .x(d => xScale(new Date(d.timestamp || Date.now())))
        .y(d => ySimilarityScale(d.similarity_score || 0))
        .curve(d3.curveMonotoneX);

      svg.append('path')
        .datum(sortedResults)
        .attr('class', 'similarity-line')
        .attr('d', similarityLine)
        .attr('fill', 'none')
        .attr('stroke', '#2196f3')
        .attr('stroke-width', 2);
    }

    // Draw complexity line
    if (showComplexity) {
      const complexityLine = d3.line()
        .x(d => xScale(new Date(d.timestamp || Date.now())))
        .y(d => yComplexityScale(d.complexity || 3))
        .curve(d3.curveMonotoneX);

      svg.append('path')
        .datum(sortedResults)
        .attr('class', 'complexity-line')
        .attr('d', complexityLine)
        .attr('fill', 'none')
        .attr('stroke', '#ff9800')
        .attr('stroke-width', 2);
    }

    // Draw key change indicators
    if (showKeyChanges) {
      const keyChanges = sortedResults.reduce((acc, curr, index) => {
        if (index > 0 && curr.key !== sortedResults[index - 1].key) {
          acc.push({ ...curr, index });
        }
        return acc;
      }, []);

      svg.selectAll('.key-change')
        .data(keyChanges)
        .enter()
        .append('line')
        .attr('class', 'key-change')
        .attr('x1', d => xScale(new Date(d.timestamp || Date.now())))
        .attr('x2', d => xScale(new Date(d.timestamp || Date.now())))
        .attr('y1', margin.top)
        .attr('y2', height - margin.bottom)
        .attr('stroke', '#f44336')
        .attr('stroke-width', 1)
        .attr('stroke-dasharray', '4,4');

      svg.selectAll('.key-change-label')
        .data(keyChanges)
        .enter()
        .append('text')
        .attr('class', 'key-change-label')
        .attr('x', d => xScale(new Date(d.timestamp || Date.now())))
        .attr('y', margin.top - 5)
        .attr('text-anchor', 'middle')
        .style('font-size', '10px')
        .style('fill', '#f44336')
        .text(d => d.key);
    }

    // Draw data points
    const points = svg.selectAll('.data-point')
      .data(sortedResults)
      .enter()
      .append('g')
      .attr('class', 'data-point')
      .attr('transform', d => 
        `translate(${xScale(new Date(d.timestamp || Date.now()))}, ${ySimilarityScale(d.similarity_score || 0)})`
      )
      .style('cursor', 'pointer')
      .on('click', (event, d) => {
        if (onSelectionChange) {
          onSelectionChange([d.id]);
        }
      })
      .on('mouseover', function(event, d) {
        d3.select(this).select('circle').attr('r', 8);
        
        // Add tooltip
        const tooltip = svg.append('g')
          .attr('class', 'tooltip')
          .attr('transform', `translate(${event.x + 10},${event.y - 10})`);
        
        tooltip.append('rect')
          .attr('x', 0)
          .attr('y', -40)
          .attr('width', 180)
          .attr('height', 60)
          .attr('fill', 'rgba(0,0,0,0.8)')
          .attr('rx', 4);
        
        tooltip.append('text')
          .attr('x', 5)
          .attr('y', -25)
          .attr('fill', 'white')
          .attr('font-size', '12px')
          .text(d.name || `Result ${d.id}`);
        
        tooltip.append('text')
          .attr('x', 5)
          .attr('y', -10)
          .attr('fill', 'white')
          .attr('font-size', '11px')
          .text(`Similarity: ${(d.similarity_score || 0).toFixed(2)}`);
        
        tooltip.append('text')
          .attr('x', 5)
          .attr('y', 5)
          .attr('fill', 'white')
          .attr('font-size', '11px')
          .text(`Key: ${d.key}, Complexity: ${d.complexity}`);
        
        tooltip.append('text')
          .attr('x', 5)
          .attr('y', 20)
          .attr('fill', 'white')
          .attr('font-size', '11px')
          .text(`Time: ${new Date(d.timestamp || Date.now()).toLocaleTimeString()}`);
      })
      .on('mouseout', function(event, d) {
        d3.select(this).select('circle').attr('r', 5);
        svg.selectAll('.tooltip').remove();
      });

    points.append('circle')
      .attr('r', 5)
      .attr('fill', d => {
        const similarity = d.similarity_score || 0.5;
        return d3.interpolateViridis(similarity);
      })
      .attr('stroke', '#fff')
      .attr('stroke-width', 1);

    // Add brush for time range selection
    const brush = d3.brushX()
      .extent([[margin.left, margin.top], [width - margin.right, height - margin.bottom]])
      .on('brush end', (event) => {
        if (event.selection) {
          const [x0, x1] = event.selection;
          const timeRange = [xScale.invert(x0), xScale.invert(x1)];
          setSelectedTimeRange(timeRange);
        } else {
          setSelectedTimeRange(null);
        }
      });

    svg.append('g')
      .attr('class', 'brush')
      .call(brush);

  }, [results, showSimilarity, showComplexity, showKeyChanges, onSelectionChange]);

  const handleTimeRangeChange = (event, newValue) => {
    setTimeRange(newValue);
  };

  const handleShowSimilarityChange = (event) => {
    setShowSimilarity(event.target.checked);
  };

  const handleShowComplexityChange = (event) => {
    setShowComplexity(event.target.checked);
  };

  const handleShowKeyChangesChange = (event) => {
    setShowKeyChanges(event.target.checked);
  };

  return (
    <Paper sx={{ p: 2, mb: 2 }}>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
        <Typography variant="h6">
          Timeline Visualization
        </Typography>
        <Box sx={{ display: 'flex', gap: 2, alignItems: 'center' }}>
          <FormControlLabel
            control={
              <Checkbox
                checked={showSimilarity}
                onChange={handleShowSimilarityChange}
                size="small"
              />
            }
            label="Similarity"
            sx={{ fontSize: '12px' }}
          />
          <FormControlLabel
            control={
              <Checkbox
                checked={showComplexity}
                onChange={handleShowComplexityChange}
                size="small"
              />
            }
            label="Complexity"
            sx={{ fontSize: '12px' }}
          />
          <FormControlLabel
            control={
              <Checkbox
                checked={showKeyChanges}
                onChange={handleShowKeyChangesChange}
                size="small"
              />
            }
            label="Key Changes"
            sx={{ fontSize: '12px' }}
          />
        </Box>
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
          Click and drag on the chart to select a time range, click on points to select results
        </Typography>
        <Typography variant="caption" color="text.secondary">
          {results ? results.length : 0} total results
        </Typography>
      </Box>
    </Paper>
  );
};

export default TimelineVisualization;