import React from 'react';
import {
  Box,
  LinearProgress,
  Typography,
  Paper,
  IconButton,
  Collapse,
} from '@mui/icons-material';
import {
  Close as CloseIcon,
  Minimize as MinimizeIcon,
  Maximize as MaximizeIcon,
} from '@mui/icons-material';

const ProgressIndicator = ({
  progress = 0,
  message = 'Processing...',
  showPercentage = true,
  showETA = true,
  allowMinimize = true,
  showCancelButton = false,
  onCancel = null,
  variant = 'determinate', // 'determinate' | 'indeterminate' | 'buffer' | 'query'
}) => {
  const [isMinimized, setIsMinimized] = React.useState(false);
  const [startTime] = React.useState(Date.now());

  // Calculate ETA
  const getETA = () => {
    if (progress <= 0 || progress >= 100) return null;

    const elapsed = Date.now() - startTime;
    const estimatedTotal = elapsed / (progress / 100);
    const remaining = estimatedTotal - elapsed;

    if (remaining <= 0) return null;

    const minutes = Math.floor(remaining / 60000);
    const seconds = Math.floor((remaining % 60000) / 1000);

    if (minutes > 0) {
      return `${minutes}m ${seconds}s`;
    } else {
      return `${seconds}s`;
    }
  };

  const eta = getETA();

  const handleMinimize = () => {
    setIsMinimized(!isMinimized);
  };

  const handleCancel = () => {
    if (onCancel) {
      onCancel();
    }
  };

  return (
    <Paper
      elevation={3}
      sx={{
        position: 'fixed',
        top: 20,
        right: 20,
        minWidth: 300,
        maxWidth: 400,
        zIndex: 1300,
        transition: 'all 0.3s ease-in-out',
        transform: isMinimized ? 'translateY(-80%)' : 'translateY(0)',
        opacity: isMinimized ? 0.8 : 1,
      }}
    >
      <Box sx={{ p: 2 }}>
        {/* Header */}
        <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
          <Typography variant="subtitle2" sx={{ flex: 1, fontWeight: 500 }}>
            {message}
          </Typography>

          <Box sx={{ display: 'flex', gap: 0.5 }}>
            {allowMinimize && (
              <IconButton
                size="small"
                onClick={handleMinimize}
                sx={{ p: 0.5 }}
              >
                {isMinimized ? <MaximizeIcon fontSize="small" /> : <MinimizeIcon fontSize="small" />}
              </IconButton>
            )}

            {showCancelButton && onCancel && (
              <IconButton
                size="small"
                onClick={handleCancel}
                sx={{ p: 0.5 }}
              >
                <CloseIcon fontSize="small" />
              </IconButton>
            )}
          </Box>
        </Box>

        <Collapse in={!isMinimized}>
          {/* Progress Bar */}
          <Box sx={{ mb: 1 }}>
            <LinearProgress
              variant={variant}
              value={variant === 'determinate' ? progress : undefined}
              sx={{
                height: 8,
                borderRadius: 1,
                backgroundColor: 'grey.200',
                '& .MuiLinearProgress-bar': {
                  backgroundColor: 'primary.main',
                  borderRadius: 1,
                },
              }}
            />
          </Box>

          {/* Progress Details */}
          <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <Box sx={{ display: 'flex', gap: 2, alignItems: 'center' }}>
              {showPercentage && (
                <Typography variant="caption" color="text.secondary">
                  {Math.round(progress)}%
                </Typography>
              )}

              {showETA && eta && (
                <Typography variant="caption" color="text.secondary">
                  ETA: {eta}
                </Typography>
              )}
            </Box>

            {variant === 'indeterminate' && (
              <Typography variant="caption" color="text.secondary">
                Processing...
              </Typography>
            )}
          </Box>

          {/* Additional Info */}
          {progress > 0 && progress < 100 && (
            <Typography variant="caption" color="text.secondary" sx={{ mt: 1, display: 'block' }}>
              This may take a few moments depending on file size and complexity.
            </Typography>
          )}
        </Collapse>

        {isMinimized && (
          <Box sx={{ py: 1 }}>
            <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
              <LinearProgress
                variant={variant}
                value={variant === 'determinate' ? progress : undefined}
                sx={{
                  flex: 1,
                  height: 4,
                  borderRadius: 1,
                }}
              />
              {showPercentage && (
                <Typography variant="caption" color="text.secondary" sx={{ minWidth: '40px' }}>
                  {Math.round(progress)}%
                </Typography>
              )}
            </Box>
          </Box>
        )}
      </Box>
    </Paper>
  );
};

// Specialized progress indicators for different operations
export const FileUploadProgress = ({
  files = [],
  onCancel,
  ...props
}) => {
  const [completedFiles, setCompletedFiles] = React.useState(0);
  const [currentFile, setCurrentFile] = React.useState('');

  React.useEffect(() => {
    let completed = 0;
    let current = '';

    files.forEach(file => {
      if (file.status === 'completed') completed++;
      if (file.status === 'uploading') current = file.name;
    });

    setCompletedFiles(completed);
    setCurrentFile(current);
  }, [files]);

  const overallProgress = files.length > 0 ? (completedFiles / files.length) * 100 : 0;
  const message = currentFile
    ? `Uploading ${completedFiles + 1} of ${files.length}: ${currentFile}`
    : `Uploaded ${completedFiles} of ${files.length} files`;

  return (
    <ProgressIndicator
      progress={overallProgress}
      message={message}
      showCancelButton={!!onCancel}
      onCancel={onCancel}
      {...props}
    />
  );
};

export const SimilaritySearchProgress = ({
  totalFiles = 0,
  processedFiles = 0,
  currentFile = '',
  stage = 'analyzing', // 'analyzing' | 'comparing' | 'finalizing'
  ...props
}) => {
  const progress = totalFiles > 0 ? (processedFiles / totalFiles) * 100 : 0;

  const getStageMessage = () => {
    switch (stage) {
      case 'analyzing':
        return currentFile
          ? `Analyzing ${processedFiles + 1} of ${totalFiles}: ${currentFile}`
          : `Analyzing files...`;
      case 'comparing':
        return `Comparing progressions...`;
      case 'finalizing':
        return 'Finalizing results...';
      default:
        return 'Processing...';
    }
  };

  return (
    <ProgressIndicator
      progress={progress}
      message={getStageMessage()}
      {...props}
    />
  );
};

export const ExportProgress = ({
  format = '',
  items = [],
  processed = 0,
  ...props
}) => {
  const progress = items.length > 0 ? (processed / items.length) * 100 : 0;

  const message = format
    ? `Exporting ${processed} of ${items.length} items as ${format.toUpperCase()}`
    : `Exporting ${processed} of ${items.length} items`;

  return (
    <ProgressIndicator
      progress={progress}
      message={message}
      {...props}
    />
  );
};

export default ProgressIndicator;