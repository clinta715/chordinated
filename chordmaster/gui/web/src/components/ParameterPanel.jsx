import React from 'react';
import {
  Box,
  Typography,
  Slider,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  TextField,
  Paper,
} from '@mui/material';

const ParameterPanel = ({ parameters, onParameterChange, config }) => {
  if (!config || !config.parameter_schemas) {
    return (
      <Paper sx={{ p: 2, mb: 2 }}>
        <Typography>Loading parameters...</Typography>
      </Paper>
    );
  }

  const { parameters: paramSchemas } = config.parameter_schemas;

  const handleSliderChange = (parameterName, newValue) => {
    onParameterChange(parameterName, newValue);
  };

  const handleSelectChange = (parameterName, event) => {
    onParameterChange(parameterName, event.target.value);
  };

  const handleTextChange = (parameterName, event) => {
    onParameterChange(parameterName, event.target.value);
  };

  const renderParameterControl = (param) => {
    const value = parameters[param.name] ?? param.validation.default;

    switch (param.type) {
      case 'slider':
        return (
          <Box key={param.name} sx={{ mb: 3 }}>
            <Typography variant="subtitle2" sx={{ mb: 1 }}>
              {param.label}
            </Typography>
            <Typography variant="caption" color="text.secondary" sx={{ mb: 2, display: 'block' }}>
              {param.description}
            </Typography>
            <Slider
              value={value}
              onChange={(e, newValue) => handleSliderChange(param.name, newValue)}
              min={param.validation.min}
              max={param.validation.max}
              step={param.validation.step || 1}
              marks={param.validation.marks || false}
              valueLabelDisplay="auto"
              disabled={param.validation.disabled || false}
            />
          </Box>
        );

      case 'select':
        return (
          <Box key={param.name} sx={{ mb: 3 }}>
            <Typography variant="subtitle2" sx={{ mb: 1 }}>
              {param.label}
            </Typography>
            <Typography variant="caption" color="text.secondary" sx={{ mb: 2, display: 'block' }}>
              {param.description}
            </Typography>
            <FormControl fullWidth>
              <InputLabel>{param.label}</InputLabel>
              <Select
                value={value}
                label={param.label}
                onChange={(e) => handleSelectChange(param.name, e)}
              >
                {param.validation.options.map((option) => (
                  <MenuItem key={option.value} value={option.value}>
                    {option.label}
                  </MenuItem>
                ))}
              </Select>
            </FormControl>
          </Box>
        );

      case 'text':
        return (
          <Box key={param.name} sx={{ mb: 3 }}>
            <Typography variant="subtitle2" sx={{ mb: 1 }}>
              {param.label}
            </Typography>
            <Typography variant="caption" color="text.secondary" sx={{ mb: 2, display: 'block' }}>
              {param.description}
            </Typography>
            <TextField
              fullWidth
              value={value}
              onChange={(e) => handleTextChange(param.name, e)}
              placeholder={param.validation.placeholder || ''}
              disabled={param.validation.disabled || false}
            />
          </Box>
        );

      default:
        return (
          <Box key={param.name} sx={{ mb: 3 }}>
            <Typography variant="body2" color="error">
              Unsupported parameter type: {param.type}
            </Typography>
          </Box>
        );
    }
  };

  return (
    <Paper sx={{ p: 2, mb: 2 }}>
      <Typography variant="h6" sx={{ mb: 2 }}>
        Parameters
      </Typography>
      {paramSchemas.map(renderParameterControl)}
    </Paper>
  );
};

export default ParameterPanel;