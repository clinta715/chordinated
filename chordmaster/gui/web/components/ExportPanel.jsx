import React, { useState } from 'react';
import {
  Box,
  Button,
  ButtonGroup,
  Typography,
  Paper,
  List,
  ListItem,
  ListItemIcon,
  ListItemText,
  ListItemSecondaryAction,
  IconButton,
  Chip,
  Alert,
  CircularProgress,
  Divider,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  TextField,
  Checkbox,
  FormControlLabel,
} from '@mui/material';
import {
  GetApp as ExportIcon,
  MusicNote as MidiIcon,
  TableChart as CsvIcon,
  Code as JsonIcon,
  PictureAsPdf as PdfIcon,
  Image as ImageIcon,
  Settings as SettingsIcon,
  CheckCircle as SuccessIcon,
  Error as ErrorIcon,
} from '@mui/icons-material';

const ExportPanel = ({
  selectedResults = [],
  onExport,
  disabled = false,
}) => {
  const [exportFormat, setExportFormat] = useState('midi');
  const [exportSettings, setExportSettings] = useState({
    includeMetadata: true,
    includeSimilarityScores: true,
    combineFiles: false,
    filename: '',
    compressOutput: false,
  });
  const [exportProgress, setExportProgress] = useState(null);
  const [exportHistory, setExportHistory] = useState([]);
  const [settingsDialogOpen, setSettingsDialogOpen] = useState(false);
  const [error, setError] = useState(null);

  // Handle export initiation
  const handleExport = async () => {
    if (selectedResults.length === 0) {
      setError('No results selected for export');
      return;
    }

    setError(null);
    setExportProgress({ completed: 0, total: selectedResults.length, currentFile: '' });

    try {
      // Simulate export process
      for (let i = 0; i < selectedResults.length; i++) {
        const resultId = selectedResults[i];
        setExportProgress({
          completed: i,
          total: selectedResults.length,
          currentFile: `Exporting result ${i + 1} of ${selectedResults.length}`,
        });

        // Simulate processing time
        await new Promise(resolve => setTimeout(resolve, 500));
      }

      setExportProgress({
        completed: selectedResults.length,
        total: selectedResults.length,
        currentFile: 'Export completed',
      });

      // Add to history
      const historyItem = {
        id: Date.now(),
        timestamp: new Date().toISOString(),
        format: exportFormat,
        count: selectedResults.length,
        settings: { ...exportSettings },
        status: 'success',
      };

      setExportHistory(prev => [historyItem, ...prev.slice(0, 9)]); // Keep last 10

      // Call parent export handler
      if (onExport) {
        await onExport(exportFormat, selectedResults);
      }

      // Reset progress after a delay
      setTimeout(() => {
        setExportProgress(null);
      }, 2000);

    } catch (err) {
      console.error('Export failed:', err);
      setError('Export failed. Please try again.');
      setExportProgress(null);

      // Add error to history
      const historyItem = {
        id: Date.now(),
        timestamp: new Date().toISOString(),
        format: exportFormat,
        count: selectedResults.length,
        settings: { ...exportSettings },
        status: 'error',
        error: err.message,
      };

      setExportHistory(prev => [historyItem, ...prev.slice(0, 9)]);
    }
  };

  // Handle settings change
  const handleSettingsChange = (setting, value) => {
    setExportSettings(prev => ({
      ...prev,
      [setting]: value,
    }));
  };

  // Get format-specific options
  const getFormatOptions = () => {
    switch (exportFormat) {
      case 'midi':
        return {
          icon: <MidiIcon />,
          label: 'MIDI Files',
          description: 'Export chord progressions as MIDI files',
          supportsBatch: true,
          supportsCombine: true,
        };
      case 'csv':
        return {
          icon: <CsvIcon />,
          label: 'CSV Spreadsheet',
          description: 'Export data as comma-separated values',
          supportsBatch: false,
          supportsCombine: false,
        };
      case 'json':
        return {
          icon: <JsonIcon />,
          label: 'JSON Data',
          description: 'Export detailed data as JSON',
          supportsBatch: false,
          supportsCombine: false,
        };
      case 'pdf':
        return {
          icon: <PdfIcon />,
          label: 'PDF Report',
          description: 'Export formatted report as PDF',
          supportsBatch: false,
          supportsCombine: false,
        };
      default:
        return {
          icon: <ExportIcon />,
          label: 'Export',
          description: 'Export selected results',
          supportsBatch: true,
          supportsCombine: true,
        };
    }
  };

  const formatOptions = getFormatOptions();

  // Generate filename suggestion
  const generateFilename = () => {
    const timestamp = new Date().toISOString().slice(0, 19).replace(/:/g, '-');
    const baseName = exportSettings.filename || `chordmaster-export-${timestamp}`;
    return `${baseName}.${exportFormat}`;
  };

  return (
    <Box sx={{ mt: 3 }}>
      {/* Export Controls */}
      <Paper sx={{ p: 2 }}>
        <Typography variant="h6" gutterBottom>
          Export Results ({selectedResults.length} selected)
        </Typography>

        {selectedResults.length === 0 && (
          <Alert severity="info" sx={{ mb: 2 }}>
            Select results from the grid above to enable export options.
          </Alert>
        )}

        {/* Format Selection */}
        <Box sx={{ mb: 2 }}>
          <Typography variant="subtitle2" gutterBottom>
            Export Format
          </Typography>
          <ButtonGroup variant="outlined" fullWidth disabled={disabled}>
            <Button
              startIcon={<MidiIcon />}
              variant={exportFormat === 'midi' ? 'contained' : 'outlined'}
              onClick={() => setExportFormat('midi')}
              disabled={disabled}
            >
              MIDI
            </Button>
            <Button
              startIcon={<CsvIcon />}
              variant={exportFormat === 'csv' ? 'contained' : 'outlined'}
              onClick={() => setExportFormat('csv')}
              disabled={disabled}
            >
              CSV
            </Button>
            <Button
              startIcon={<JsonIcon />}
              variant={exportFormat === 'json' ? 'contained' : 'outlined'}
              onClick={() => setExportFormat('json')}
              disabled={disabled}
            >
              JSON
            </Button>
            <Button
              startIcon={<PdfIcon />}
              variant={exportFormat === 'pdf' ? 'contained' : 'outlined'}
              onClick={() => setExportFormat('pdf')}
              disabled={disabled}
            >
              PDF
            </Button>
          </ButtonGroup>
        </Box>

        {/* Format Description */}
        <Box sx={{ mb: 2, p: 2, backgroundColor: 'grey.50', borderRadius: 1 }}>
          <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
            {formatOptions.icon}
            <Typography variant="subtitle2" sx={{ ml: 1 }}>
              {formatOptions.label}
            </Typography>
          </Box>
          <Typography variant="body2" color="text.secondary">
            {formatOptions.description}
          </Typography>

          {formatOptions.supportsCombine && (
            <Box sx={{ mt: 2 }}>
              <FormControlLabel
                control={
                  <Checkbox
                    checked={exportSettings.combineFiles}
                    onChange={(e) => handleSettingsChange('combineFiles', e.target.checked)}
                    disabled={disabled}
                  />
                }
                label="Combine into single file"
              />
            </Box>
          )}
        </Box>

        {/* Export Button */}
        <Button
          fullWidth
          variant="contained"
          startIcon={exportProgress ? <CircularProgress size={20} /> : <ExportIcon />}
          onClick={handleExport}
          disabled={disabled || selectedResults.length === 0 || !!exportProgress}
          sx={{ mb: 2 }}
        >
          {exportProgress
            ? `Exporting... (${exportProgress.completed}/${exportProgress.total})`
            : `Export as ${formatOptions.label}`
          }
        </Button>

        {/* Settings Button */}
        <Button
          fullWidth
          variant="outlined"
          startIcon={<SettingsIcon />}
          onClick={() => setSettingsDialogOpen(true)}
          disabled={disabled}
        >
          Export Settings
        </Button>

        {/* Error Display */}
        {error && (
          <Alert severity="error" sx={{ mt: 2 }}>
            {error}
          </Alert>
        )}
      </Paper>

      {/* Export History */}
      {exportHistory.length > 0 && (
        <Paper sx={{ p: 2, mt: 2 }}>
          <Typography variant="h6" gutterBottom>
            Export History
          </Typography>
          <List dense>
            {exportHistory.slice(0, 5).map((item) => (
              <ListItem key={item.id} sx={{ px: 0 }}>
                <ListItemIcon>
                  {item.status === 'success' ? (
                    <SuccessIcon color="success" />
                  ) : (
                    <ErrorIcon color="error" />
                  )}
                </ListItemIcon>
                <ListItemText
                  primary={
                    <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                      <Typography variant="body2">
                        {item.format.toUpperCase()} export
                      </Typography>
                      <Chip
                        label={`${item.count} items`}
                        size="small"
                        variant="outlined"
                      />
                    </Box>
                  }
                  secondary={
                    <Typography variant="caption" color="text.secondary">
                      {new Date(item.timestamp).toLocaleString()}
                    </Typography>
                  }
                />
                <ListItemSecondaryAction>
                  <IconButton size="small">
                    {formatOptions.icon}
                  </IconButton>
                </ListItemSecondaryAction>
              </ListItem>
            ))}
          </List>
        </Paper>
      )}

      {/* Settings Dialog */}
      <Dialog
        open={settingsDialogOpen}
        onClose={() => setSettingsDialogOpen(false)}
        maxWidth="sm"
        fullWidth
      >
        <DialogTitle>Export Settings</DialogTitle>
        <DialogContent>
          <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2, pt: 1 }}>
            <TextField
              label="Filename"
              value={exportSettings.filename}
              onChange={(e) => handleSettingsChange('filename', e.target.value)}
              placeholder={generateFilename()}
              helperText="Leave empty for auto-generated filename"
              fullWidth
            />

            <FormControlLabel
              control={
                <Checkbox
                  checked={exportSettings.includeMetadata}
                  onChange={(e) => handleSettingsChange('includeMetadata', e.target.checked)}
                />
              }
              label="Include metadata (key, mode, tempo, etc.)"
            />

            <FormControlLabel
              control={
                <Checkbox
                  checked={exportSettings.includeSimilarityScores}
                  onChange={(e) => handleSettingsChange('includeSimilarityScores', e.target.checked)}
                />
              }
              label="Include similarity scores"
            />

            {exportFormat === 'midi' && (
              <FormControlLabel
                control={
                  <Checkbox
                    checked={exportSettings.combineFiles}
                    onChange={(e) => handleSettingsChange('combineFiles', e.target.checked)}
                  />
                }
                label="Combine all progressions into single MIDI file"
              />
            )}

            {exportFormat === 'json' && (
              <FormControlLabel
                control={
                  <Checkbox
                    checked={exportSettings.compressOutput}
                    onChange={(e) => handleSettingsChange('compressOutput', e.target.checked)}
                  />
                }
                label="Compress output (smaller file size)"
              />
            )}
          </Box>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setSettingsDialogOpen(false)}>
            Cancel
          </Button>
          <Button
            onClick={() => setSettingsDialogOpen(false)}
            variant="contained"
          >
            Apply Settings
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
};

export default ExportPanel;