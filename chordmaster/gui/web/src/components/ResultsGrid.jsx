import React from 'react';
import {
  Box,
  Card,
  CardContent,
  Typography,
  LinearProgress,
  Chip,
  IconButton,
} from '@mui/material';
import { PlayArrow as PlayIcon, Pause as PauseIcon } from '@mui/icons-material';

const ResultsGrid = ({ results, selectedIds, onSelectionChange, config }) => {
  const handleCardClick = (resultId) => {
    if (selectedIds.includes(resultId)) {
      onSelectionChange(selectedIds.filter(id => id !== resultId));
    } else {
      onSelectionChange([...selectedIds, resultId]);
    }
  };

  const formatDuration = (seconds) => {
    const mins = Math.floor(seconds / 60);
    const secs = Math.floor(seconds % 60);
    return `${mins}:${secs.toString().padStart(2, '0')}`;
  };

  const getSimilarityColor = (score) => {
    if (score >= 0.8) return 'success';
    if (score >= 0.6) return 'warning';
    return 'error';
  };

  return (
    <Box className="results-grid">
      {results.map((result) => (
        <Card
          key={result.id}
          className={`result-card ${selectedIds.includes(result.id) ? 'selected' : ''}`}
          onClick={() => handleCardClick(result.id)}
          sx={{
            cursor: 'pointer',
            transition: 'all 0.2s ease-in-out',
          }}
        >
          <CardContent className="result-card-content">
            <Box className="result-card-header">
              <Typography variant="h6" className="result-card-title">
                {result.name || `Result ${result.id}`}
              </Typography>
              <Typography variant="caption" className="result-card-subtitle">
                {result.source || 'Generated'}
              </Typography>
            </Box>

            <Box sx={{ mt: 1, mb: 1 }}>
              <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 1 }}>
                <Typography variant="body2">Similarity</Typography>
                <Chip
                  label={`${Math.round((result.similarity_score || 0) * 100)}%`}
                  color={getSimilarityColor(result.similarity_score || 0)}
                  size="small"
                />
              </Box>
              <LinearProgress
                variant="determinate"
                value={(result.similarity_score || 0) * 100}
                sx={{
                  height: 6,
                  borderRadius: 3,
                  backgroundColor: '#e0e0e0',
                  '& .MuiLinearProgress-bar': {
                    borderRadius: 3,
                    background: `linear-gradient(90deg, #f44336 0%, #ff9800 50%, #4caf50 100%)`,
                  },
                }}
              />
            </Box>

            <Box className="result-metadata">
              <Box className="result-metadata-item">
                <Typography variant="caption" className="result-metadata-label">
                  Duration
                </Typography>
                <Typography variant="body2">
                  {formatDuration(result.duration || 0)}
                </Typography>
              </Box>

              <Box className="result-metadata-item">
                <Typography variant="caption" className="result-metadata-label">
                  Chords
                </Typography>
                <Typography variant="body2">
                  {result.chord_count || 0}
                </Typography>
              </Box>

              <Box className="result-metadata-item">
                <Typography variant="caption" className="result-metadata-label">
                  Key
                </Typography>
                <Typography variant="body2">
                  {result.key || 'C'}
                </Typography>
              </Box>
            </Box>

            {result.description && (
              <Typography variant="body2" sx={{ mt: 1, color: 'text.secondary' }}>
                {result.description}
              </Typography>
            )}

            <Box sx={{ mt: 2, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <Typography variant="caption" color="text.secondary">
                Click to {selectedIds.includes(result.id) ? 'deselect' : 'select'}
              </Typography>
              <IconButton size="small" color="primary">
                {result.isPlaying ? <PauseIcon /> : <PlayIcon />}
              </IconButton>
            </Box>
          </CardContent>
        </Card>
      ))}
    </Box>
  );
};

export default ResultsGrid;