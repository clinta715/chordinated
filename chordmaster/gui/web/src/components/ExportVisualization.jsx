import React, { useRef, useState } from 'react';
import { 
  Box, 
  Typography, 
  Paper, 
  Button, 
  Menu, 
  MenuItem, 
  IconButton,
  Chip,
  LinearProgress,
  Alert
} from '@mui/material';
import { SaveAlt as SaveIcon, Download as DownloadIcon } from '@mui/icons-material';
import * as d3 from 'd3';

const ExportVisualization = ({ 
  results, 
  svgRef, 
  title = "Visualization", 
 onExportComplete,
  exportFormats = ['png', 'svg', 'json', 'csv'] 
}) => {
  const [anchorEl, setAnchorEl] = useState(null);
  const [isExporting, setIsExporting] = useState(false);
  const [exportProgress, setExportProgress] = useState(0);
  const [exportMessage, setExportMessage] = useState('');
  const [exportError, setExportError] = useState(null);

  const open = Boolean(anchorEl);

  const handleClick = (event) => {
    setAnchorEl(event.currentTarget);
  };

  const handleClose = () => {
    setAnchorEl(null);
  };

  const handleExport = async (format) => {
    setAnchorEl(null);
    setIsExporting(true);
    setExportProgress(0);
    setExportMessage(`Exporting ${title} as ${format.toUpperCase()}...`);
    setExportError(null);

    try {
      let exportResult = null;

      switch (format.toLowerCase()) {
        case 'png':
          exportResult = await exportToPNG();
          break;
        case 'svg':
          exportResult = await exportToSVG();
          break;
        case 'json':
          exportResult = await exportToJSON();
          break;
        case 'csv':
          exportResult = await exportToCSV();
          break;
        default:
          throw new Error(`Unsupported export format: ${format}`);
      }

      if (exportResult) {
        setExportMessage(`${title} exported successfully as ${format.toUpperCase()}`);
        if (onExportComplete) {
          onExportComplete(format, exportResult);
        }
      }
    } catch (error) {
      setExportError(`Export failed: ${error.message}`);
      console.error('Export error:', error);
    } finally {
      setIsExporting(false);
      setTimeout(() => {
        setExportMessage('');
        setExportError(null);
      }, 3000);
    }
  };

  const exportToPNG = () => {
    return new Promise((resolve, reject) => {
      try {
        if (!svgRef?.current) {
          reject(new Error('SVG reference not available'));
          return;
        }

        const svg = d3.select(svgRef.current);
        const svgContent = svg.node().outerHTML;
        
        // Create a temporary canvas
        const canvas = document.createElement('canvas');
        const ctx = canvas.getContext('2d');
        const svgSize = svgRef.current.getBoundingClientRect();
        
        canvas.width = svgSize.width * 2; // 2x for better quality
        canvas.height = svgSize.height * 2;
        
        const img = new Image();
        img.onload = () => {
          ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
          
          // Trigger download
          const link = document.createElement('a');
          link.download = `${title.replace(/\s+/g, '_')}_${new Date().toISOString().split('T')[0]}.png`;
          link.href = canvas.toDataURL('image/png');
          link.click();
          
          resolve(true);
        };
        
        img.onerror = (error) => {
          reject(error);
        };
        
        // Convert SVG to data URL
        const svgBlob = new Blob([`
          <svg xmlns="http://www.w3.org/2000/svg" width="${svgSize.width}" height="${svgSize.height}">
            ${svgContent}
          </svg>
        `], { type: 'image/svg+xml' });
        
        const url = URL.createObjectURL(svgBlob);
        img.src = url;
      } catch (error) {
        reject(error);
      }
    });
 };

  const exportToSVG = () => {
    return new Promise((resolve, reject) => {
      try {
        if (!svgRef?.current) {
          reject(new Error('SVG reference not available'));
          return;
        }

        const svgContent = svgRef.current.outerHTML;
        const blob = new Blob([`
          <svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/199/xlink">
            ${svgContent}
          </svg>
        `], { type: 'image/svg+xml' });
        
        const link = document.createElement('a');
        link.download = `${title.replace(/\s+/g, '_')}_${new Date().toISOString().split('T')[0]}.svg`;
        link.href = URL.createObjectURL(blob);
        link.click();
        
        resolve(true);
      } catch (error) {
        reject(error);
      }
    });
  };

  const exportToJSON = () => {
    return new Promise((resolve, reject) => {
      try {
        const exportData = {
          title: title,
          timestamp: new Date().toISOString(),
          results: results || [],
          format: 'json',
          metadata: {
            totalResults: results?.length || 0,
            exportType: 'visualization_data'
          }
        };

        const blob = new Blob([JSON.stringify(exportData, null, 2)], { type: 'application/json' });
        const link = document.createElement('a');
        link.download = `${title.replace(/\s+/g, '_')}_${new Date().toISOString().split('T')[0]}.json`;
        link.href = URL.createObjectURL(blob);
        link.click();
        
        resolve(exportData);
      } catch (error) {
        reject(error);
      }
    });
  };

  const exportToCSV = () => {
    return new Promise((resolve, reject) => {
      try {
        if (!results || results.length === 0) {
          reject(new Error('No results to export'));
          return;
        }

        // Create CSV header
        const headers = ['id', 'name', 'similarity_score', 'key', 'mode', 'complexity', 'length', 'timestamp', 'description'];
        let csvContent = headers.join(',') + '\n';

        // Add data rows
        results.forEach(result => {
          const row = headers.map(header => {
            let value = result[header] || '';
            if (typeof value === 'string') {
              value = value.replace(/"/g, '""'); // Escape quotes
              if (value.includes(',') || value.includes('\n') || value.includes('"')) {
                value = `"${value}"`;
              }
            }
            return value;
          });
          csvContent += row.join(',') + '\n';
        });

        const blob = new Blob([csvContent], { type: 'text/csv' });
        const link = document.createElement('a');
        link.download = `${title.replace(/\s+/g, '_')}_${new Date().toISOString().split('T')[0]}.csv`;
        link.href = URL.createObjectURL(blob);
        link.click();
        
        resolve(csvContent);
      } catch (error) {
        reject(error);
      }
    });
  };

  return (
    <Paper sx={{ p: 2, mb: 2 }}>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
        <Typography variant="h6">
          Export Visualization
        </Typography>
        
        <Box sx={{ display: 'flex', gap: 1, alignItems: 'center' }}>
          {isExporting && (
            <Chip
              label="Exporting..."
              size="small"
              color="info"
              variant="outlined"
            />
          )}
          
          <IconButton
            onClick={handleClick}
            disabled={isExporting}
            color="primary"
            size="small"
          >
            <SaveIcon />
          </IconButton>
          
          <Menu
            anchorEl={anchorEl}
            open={open}
            onClose={handleClose}
            MenuListProps={{
              'aria-labelledby': 'export-button',
            }}
          >
            {exportFormats.map((format) => (
              <MenuItem
                key={format}
                onClick={() => handleExport(format)}
                disabled={isExporting}
              >
                <DownloadIcon sx={{ mr: 1, fontSize: '1rem' }} />
                Export as {format.toUpperCase()}
              </MenuItem>
            ))}
          </Menu>
        </Box>
      </Box>

      {isExporting && (
        <Box sx={{ mb: 2 }}>
          <LinearProgress 
            variant="determinate" 
            value={exportProgress}
            sx={{ mb: 1 }}
          />
          <Typography variant="caption" color="text.secondary">
            {exportMessage}
          </Typography>
        </Box>
      )}

      {exportError && (
        <Alert severity="error" sx={{ mb: 2 }}>
          {exportError}
        </Alert>
      )}

      {exportMessage && !isExporting && !exportError && (
        <Alert severity="success" sx={{ mb: 2 }}>
          {exportMessage}
        </Alert>
      )}

      <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap' }}>
        <Chip
          label="PNG: High-quality image"
          size="small"
          variant="outlined"
        />
        <Chip
          label="SVG: Scalable vector graphic"
          size="small"
          variant="outlined"
        />
        <Chip
          label="JSON: Raw data export"
          size="small"
          variant="outlined"
        />
        <Chip
          label="CSV: Spreadsheet format"
          size="small"
          variant="outlined"
        />
      </Box>
    </Paper>
  );
};

export default ExportVisualization;