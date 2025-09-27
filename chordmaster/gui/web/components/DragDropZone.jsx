import React, { useState, useCallback, useRef } from 'react';
import {
  Box,
  Typography,
  Paper,
  List,
  ListItem,
  ListItemIcon,
  ListItemText,
  ListItemSecondaryAction,
  IconButton,
  LinearProgress,
  Alert,
  Button,
} from '@mui/material';
import {
  CloudUpload as CloudUploadIcon,
  InsertDriveFile as FileIcon,
  Delete as DeleteIcon,
  MusicNote as MusicNoteIcon,
} from '@mui/icons-material';
import { useDropzone } from 'react-dropzone';
import clsx from 'clsx';

const DragDropZone = ({ onFilesUploaded, disabled = false, config = null }) => {
  const [uploadedFiles, setUploadedFiles] = useState([]);
  const [uploadProgress, setUploadProgress] = useState({});
  const [error, setError] = useState(null);
  const [isDragActive, setIsDragActive] = useState(false);

  const fileInputRef = useRef(null);

  // Configuration defaults
  const maxFiles = config?.file_upload_zone?.max_files || 10;
  const maxFileSize = (config?.file_upload_zone?.max_file_size_mb || 50) * 1024 * 1024;
  const acceptedTypes = config?.file_upload_zone?.accepted_types || ['.mid', '.midi'];
  const allowMultiple = config?.file_upload_zone?.allow_multiple !== false;

  // Validate file type
  const isValidFileType = useCallback((fileName) => {
    const extension = fileName.toLowerCase().substring(fileName.lastIndexOf('.'));
    return acceptedTypes.includes(extension);
  }, [acceptedTypes]);

  // Validate file size
  const isValidFileSize = useCallback((fileSize) => {
    return fileSize <= maxFileSize;
  }, [maxFileSize]);

  // Handle file selection
  const onDrop = useCallback(async (acceptedFiles, rejectedFiles) => {
    setError(null);

    // Handle rejected files
    if (rejectedFiles.length > 0) {
      const errors = rejectedFiles.map(rejection => {
        const { file, errors } = rejection;
        if (errors.some(error => error.code === 'file-too-large')) {
          return `${file.name} is too large (max ${maxFileSize / 1024 / 1024}MB)`;
        }
        if (errors.some(error => error.code === 'file-invalid-type')) {
          return `${file.name} is not a supported file type`;
        }
        return `${file.name}: ${errors[0].message}`;
      });
      setError(errors.join(', '));
      return;
    }

    // Validate file count
    if (!allowMultiple && acceptedFiles.length > 1) {
      setError('Only one file is allowed');
      return;
    }

    if (uploadedFiles.length + acceptedFiles.length > maxFiles) {
      setError(`Maximum ${maxFiles} files allowed`);
      return;
    }

    // Process accepted files
    const validFiles = acceptedFiles.filter(file => {
      if (!isValidFileType(file.name)) {
        setError(`${file.name} is not a supported file type`);
        return false;
      }
      if (!isValidFileSize(file.size)) {
        setError(`${file.name} is too large (max ${maxFileSize / 1024 / 1024}MB)`);
        return false;
      }
      return true;
    });

    if (validFiles.length === 0) return;

    // Add files to state with initial progress
    const newFiles = validFiles.map(file => ({
      id: `${Date.now()}-${Math.random().toString(36).substr(2, 9)}`,
      file,
      name: file.name,
      size: file.size,
      status: 'uploading',
      progress: 0,
    }));

    setUploadedFiles(prev => [...prev, ...newFiles]);

    // Simulate upload process
    for (const fileItem of newFiles) {
      await simulateUpload(fileItem);
    }

    // Notify parent component
    if (onFilesUploaded) {
      const completedFiles = newFiles.filter(f => f.status === 'completed');
      if (completedFiles.length > 0) {
        onFilesUploaded(completedFiles.map(f => ({
          id: f.id,
          name: f.name,
          size: f.size,
          file: f.file,
        })));
      }
    }
  }, [uploadedFiles, maxFiles, allowMultiple, isValidFileType, isValidFileSize, onFilesUploaded]);

  // Simulate file upload process
  const simulateUpload = async (fileItem) => {
    const progressInterval = setInterval(() => {
      setUploadedFiles(prev => prev.map(f => {
        if (f.id === fileItem.id) {
          const newProgress = Math.min(f.progress + Math.random() * 30, 90);
          return { ...f, progress: newProgress };
        }
        return f;
      }));
    }, 200);

    // Simulate processing time
    await new Promise(resolve => setTimeout(resolve, 1000 + Math.random() * 2000));

    clearInterval(progressInterval);

    // Mark as completed
    setUploadedFiles(prev => prev.map(f =>
      f.id === fileItem.id
        ? { ...f, status: 'completed', progress: 100 }
        : f
    ));
  };

  // Handle file removal
  const handleRemoveFile = (fileId) => {
    setUploadedFiles(prev => prev.filter(f => f.id !== fileId));
    setUploadProgress(prev => {
      const newProgress = { ...prev };
      delete newProgress[fileId];
      return newProgress;
    });
  };

  // Handle manual file selection
  const handleFileSelect = () => {
    if (fileInputRef.current) {
      fileInputRef.current.click();
    }
  };

  const handleFileInputChange = (event) => {
    const files = Array.from(event.target.files);
    if (files.length > 0) {
      onDrop(files, []);
    }
    // Reset input value to allow selecting the same file again
    event.target.value = null;
  };

  // Dropzone configuration
  const { getRootProps, getInputProps, isDragActive: dropzoneIsDragActive } = useDropzone({
    onDrop,
    accept: {
      'audio/midi': acceptedTypes,
      'audio/mid': acceptedTypes,
    },
    maxSize: maxFileSize,
    multiple: allowMultiple,
    disabled: disabled || uploadedFiles.length >= maxFiles,
  });

  // Format file size
  const formatFileSize = (bytes) => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  };

  return (
    <Box sx={{ mb: 3 }}>
      {/* Drop Zone */}
      <Paper
        {...getRootProps()}
        className={clsx('drag-drop-zone', {
          'drag-over': dropzoneIsDragActive,
          'disabled': disabled || uploadedFiles.length >= maxFiles,
        })}
        sx={{
          p: 3,
          border: '2px dashed',
          borderColor: dropzoneIsDragActive ? 'primary.main' : 'grey.300',
          backgroundColor: dropzoneIsDragActive ? 'action.hover' : 'background.paper',
          transition: 'all 0.2s ease-in-out',
          cursor: disabled ? 'not-allowed' : 'pointer',
          opacity: disabled || uploadedFiles.length >= maxFiles ? 0.6 : 1,
          '&:hover': {
            borderColor: !disabled ? 'primary.main' : 'grey.300',
            backgroundColor: !disabled ? 'action.selected' : 'background.paper',
          },
        }}
      >
        <input {...getInputProps()} ref={fileInputRef} />
        <Box textAlign="center">
          <CloudUploadIcon
            sx={{
              fontSize: 48,
              color: 'text.secondary',
              mb: 2,
              opacity: disabled ? 0.5 : 1,
            }}
          />
          <Typography variant="h6" gutterBottom>
            {dropzoneIsDragActive ? 'Drop MIDI files here' : 'Upload MIDI Files'}
          </Typography>
          <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
            Drag and drop MIDI files here, or click to browse
          </Typography>
          <Typography variant="caption" display="block">
            Supports {acceptedTypes.join(', ')} files (max {maxFiles} files, {maxFileSize / 1024 / 1024}MB each)
          </Typography>
          {uploadedFiles.length >= maxFiles && (
            <Typography variant="caption" display="block" color="error.main" sx={{ mt: 1 }}>
              Maximum number of files reached
            </Typography>
          )}
        </Box>
      </Paper>

      {/* Error Display */}
      {error && (
        <Alert severity="error" sx={{ mt: 2 }}>
          {error}
        </Alert>
      )}

      {/* File List */}
      {uploadedFiles.length > 0 && (
        <Box sx={{ mt: 2 }}>
          <Typography variant="subtitle2" gutterBottom>
            Uploaded Files ({uploadedFiles.length})
          </Typography>
          <List dense>
            {uploadedFiles.map((fileItem) => (
              <ListItem key={fileItem.id} sx={{ px: 0 }}>
                <ListItemIcon>
                  <MusicNoteIcon color="primary" />
                </ListItemIcon>
                <ListItemText
                  primary={
                    <Box>
                      <Typography variant="body2" component="span">
                        {fileItem.name}
                      </Typography>
                      <Typography variant="caption" color="text.secondary" component="div">
                        {formatFileSize(fileItem.size)}
                      </Typography>
                    </Box>
                  }
                  secondary={
                    fileItem.status === 'uploading' ? (
                      <Box sx={{ mt: 1 }}>
                        <LinearProgress
                          variant="determinate"
                          value={fileItem.progress}
                          sx={{ height: 4, borderRadius: 2 }}
                        />
                        <Typography variant="caption" color="text.secondary">
                          Processing... {Math.round(fileItem.progress)}%
                        </Typography>
                      </Box>
                    ) : (
                      <Typography variant="caption" color="success.main">
                        ✓ Completed
                      </Typography>
                    )
                  }
                />
                <ListItemSecondaryAction>
                  <IconButton
                    edge="end"
                    onClick={() => handleRemoveFile(fileItem.id)}
                    size="small"
                    color="error"
                  >
                    <DeleteIcon />
                  </IconButton>
                </ListItemSecondaryAction>
              </ListItem>
            ))}
          </List>
        </Box>
      )}

      {/* Manual file input (hidden) */}
      <input
        ref={fileInputRef}
        type="file"
        multiple={allowMultiple}
        accept={acceptedTypes.join(',')}
        style={{ display: 'none' }}
        onChange={handleFileInputChange}
      />
    </Box>
  );
};

export default DragDropZone;