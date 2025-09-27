import React, { useEffect, useRef } from 'react';
import { Box, Typography, Paper, Chip } from '@mui/material';
import * as d3 from 'd3';

const SimilarityViewer = ({ results, onSelectionChange, config }) => {
  const svgRef = useRef(null);

  useEffect(() => {
    if (!results || results.length === 0 || !svgRef.current) {
      return;
    }

    const svg = d3.select(svgRef.current);
    svg.selectAll('*').remove();

    const width = 800;
    const height = 400;
    const margin = { top: 20, right: 20, bottom: 20, left: 20 };

    svg
      .attr('width', width)
      .attr('height', height)
      .style('background', '#fafafa');

    // Create a simple visualization showing results as cards
    const resultCards = svg
      .selectAll('.result-card')
      .data(results)
      .enter()
      .append('g')
      .attr('class', 'result-card')
      .attr('transform', (d, i) => `translate(${margin.left + (i % 3) * 250}, ${margin.top + Math.floor(i / 3) * 120})`);

    // Add background rectangles
    resultCards
      .append('rect')
      .attr('width', 240)
      .attr('height', 100)
      .attr('fill', 'white')
      .attr('stroke', '#e0e0e0')
      .attr('stroke-width', 1)
      .attr('rx', 4)
      .style('cursor', 'pointer')
      .on('click', (event, d) => {
        onSelectionChange([d.id]);
      });

    // Add similarity score bars
    resultCards
      .append('rect')
      .attr('class', 'similarity-bar')
      .attr('x', 10)
      .attr('y', 10)
      .attr('width', (d) => Math.max(0, (d.similarity_score || 0.5) * 220))
      .attr('height', 8)
      .attr('fill', (d) => {
        const score = d.similarity_score || 0.5;
        if (score > 0.7) return '#4caf50';
        if (score > 0.4) return '#ff9800';
        return '#f44336';
      });

    // Add text elements
    resultCards
      .append('text')
      .attr('x', 10)
      .attr('y', 35)
      .attr('font-family', 'sans-serif')
      .attr('font-size', '12px')
      .attr('font-weight', 'bold')
      .text((d) => d.name || `Result ${d.id}`);

    resultCards
      .append('text')
      .attr('x', 10)
      .attr('y', 50)
      .attr('font-family', 'sans-serif')
      .attr('font-size', '11px')
      .attr('fill', '#666')
      .text((d) => `Score: ${(d.similarity_score || 0.5).toFixed(2)}`);

    resultCards
      .append('text')
      .attr('x', 10)
      .attr('y', 65)
      .attr('font-family', 'sans-serif')
      .attr('font-size', '10px')
      .attr('fill', '#999')
      .text((d) => d.description || 'Chord progression');

  }, [results, onSelectionChange]);

  if (!results || results.length === 0) {
    return (
      <Paper sx={{ p: 3, textAlign: 'center', minHeight: 200 }}>
        <Typography variant="h6" color="text.secondary">
          No similarity results to display
        </Typography>
        <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
          Upload MIDI files and run a similarity search to see results here
        </Typography>
      </Paper>
    );
  }

  return (
    <Paper sx={{ p: 2, mb: 2 }}>
      <Typography variant="h6" sx={{ mb: 2 }}>
        Similarity Results ({results.length})
      </Typography>
      <Box sx={{ overflow: 'auto', maxHeight: 400 }}>
        <svg ref={svgRef} style={{ width: '100%', height: 'auto', minHeight: 300 }} />
      </Box>
      <Box sx={{ mt: 2 }}>
        <Typography variant="caption" color="text.secondary">
          Click on any result to select it for export
        </Typography>
      </Box>
    </Paper>
  );
};

export default SimilarityViewer;