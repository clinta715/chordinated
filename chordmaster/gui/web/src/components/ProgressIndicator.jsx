import React from 'react';
import { Box, Typography, LinearProgress, Paper } from '@mui/material';

const ProgressIndicator = ({ progress, message = 'Processing...' }) => {
  return (
    <Paper className="progress-container">
      <Box className="progress-text">
        <Typography variant="body1" className="progress-message">
          {message}
        </Typography>
        <Typography variant="body2" className="progress-percentage">
          {Math.round(progress)}%
        </Typography>
      </Box>
      <LinearProgress
        variant="determinate"
        value={progress}
        className="progress-bar"
        sx={{
          height: 8,
          borderRadius: 4,
          backgroundColor: '#bbdefb',
          '& .MuiLinearProgress-bar': {
            borderRadius: 4,
            backgroundColor: '#1976d2',
          },
        }}
      />
    </Paper>
  );
};

export default ProgressIndicator;