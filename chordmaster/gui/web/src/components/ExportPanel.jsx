import React from 'react';
import {
  Box,
  Typography,
  Button,
  Paper,
  List,
  ListItem,
  ListItemIcon,
  ListItemText,
  Chip,
} from '@mui/material';
import {
  Download as DownloadIcon,
  MusicNote as MusicIcon,
  InsertDriveFile as FileIcon,
  Image as ImageIcon,
} from '@mui/icons-material';

const ExportPanel = ({ selectedResults, onExport, disabled = false }) => {
  const exportFormats = [
    {
      id: 'midi',
      name: 'MIDI File',
      description: 'Standard MIDI format',
      icon: <MusicIcon />,
      extension: '.mid',
    },
    {
      id: 'json',
      name: 'JSON Data',
      description: 'Structured data format',
      icon: <FileIcon />,
      extension: '.json',
    },
    {
      id: 'csv',
      name: 'CSV Spreadsheet',
      description: 'Comma-separated values',
      icon: <FileIcon />,
      extension: '.csv',
    },
  ];

  const handleExport = (format) => {
    if (disabled || selectedResults.length === 0) return;
    onExport(format, selectedResults);
  };

  return (
    <Paper className="export-panel">
      <Typography variant="h6" sx={{ mb: 2 }}>
        Export Options
      </Typography>

      {selectedResults.length === 0 ? (
        <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
          Select results to enable export options
        </Typography>
      ) : (
        <Box sx={{ mb: 2 }}>
          <Typography variant="body2" color="text.secondary" sx={{ mb: 1 }}>
            {selectedResults.length} result(s) selected for export
          </Typography>
          <Chip
            label={`${selectedResults.length} selected`}
            color="primary"
            size="small"
          />
        </Box>
      )}

      <List>
        {exportFormats.map((format) => (
          <ListItem key={format.id} sx={{ px: 0 }}>
            <Button
              fullWidth
              variant="outlined"
              onClick={() => handleExport(format.id)}
              disabled={disabled || selectedResults.length === 0}
              startIcon={format.icon}
              sx={{
                justifyContent: 'flex-start',
                textAlign: 'left',
                py: 1.5,
              }}
            >
              <Box sx={{ flex: 1 }}>
                <Typography variant="subtitle2">
                  {format.name}
                </Typography>
                <Typography variant="caption" color="text.secondary">
                  {format.description}
                </Typography>
              </Box>
            </Button>
          </ListItem>
        ))}
      </List>

      {selectedResults.length > 0 && (
        <Box sx={{ mt: 2, p: 2, bgcolor: 'background.paper', borderRadius: 1 }}>
          <Typography variant="caption" color="text.secondary">
            Selected results will be exported as a single archive containing all files.
          </Typography>
        </Box>
      )}
    </Paper>
  );
};

export default ExportPanel;