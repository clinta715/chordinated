import React, { useCallback, useState } from 'react';
import { Box, Typography, Paper } from '@mui/material';
import { CloudUpload as CloudUploadIcon } from '@mui/icons-material';

const DragDropZone = ({ onFilesUploaded, disabled = false }) => {
  const [isDragOver, setIsDragOver] = useState(false);

  const handleDragOver = useCallback((e) => {
    e.preventDefault();
    if (!disabled) {
      setIsDragOver(true);
    }
  }, [disabled]);

  const handleDragLeave = useCallback((e) => {
    e.preventDefault();
    setIsDragOver(false);
  }, []);

  const handleDrop = useCallback((e) => {
    e.preventDefault();
    setIsDragOver(false);

    if (disabled) return;

    const files = Array.from(e.dataTransfer.files);
    const midiFiles = files.filter(file => file.type === 'audio/midi' || file.name.toLowerCase().endsWith('.mid'));

    if (midiFiles.length > 0) {
      onFilesUploaded(midiFiles);
    }
  }, [disabled, onFilesUploaded]);

  const handleFileInput = useCallback((e) => {
    const files = Array.from(e.target.files);
    if (files.length > 0) {
      onFilesUploaded(files);
    }
  }, [onFilesUploaded]);

  return (
    <Paper
      className={`drag-drop-zone ${isDragOver ? 'drag-over' : ''} ${disabled ? 'disabled' : ''}`}
      onDragOver={handleDragOver}
      onDragLeave={handleDragLeave}
      onDrop={handleDrop}
      sx={{
        p: 3,
        textAlign: 'center',
        cursor: disabled ? 'not-allowed' : 'pointer',
        opacity: disabled ? 0.6 : 1,
      }}
    >
      <input
        type="file"
        accept=".mid,.midi"
        multiple
        onChange={handleFileInput}
        disabled={disabled}
        style={{ display: 'none' }}
        id="file-input"
      />

      <label htmlFor="file-input" style={{ cursor: disabled ? 'not-allowed' : 'pointer' }}>
        <Box sx={{ mb: 2 }}>
          <CloudUploadIcon sx={{ fontSize: 48, color: 'primary.main', mb: 1 }} />
        </Box>
        <Typography variant="h6" gutterBottom>
          Drop MIDI files here or click to browse
        </Typography>
        <Typography variant="body2" color="text.secondary">
          Supported formats: .mid, .midi
        </Typography>
      </label>
    </Paper>
  );
};

export default DragDropZone;