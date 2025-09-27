import React, { useState, useEffect } from 'react';
import {
  Box,
  Accordion,
  AccordionSummary,
  AccordionDetails,
  Typography,
  Slider,
  Select,
  MenuItem,
  FormControl,
  InputLabel,
  Switch,
  FormControlLabel,
  TextField,
  Button,
  ButtonGroup,
  Tooltip,
  IconButton,
} from '@mui/material';
import {
  ExpandMore as ExpandMoreIcon,
  Help as HelpIcon,
  Refresh as RefreshIcon,
  Save as SaveIcon,
  FolderOpen as FolderOpenIcon,
} from '@mui/icons-material';

const ParameterPanel = ({ parameters, onParameterChange, config }) => {
  const [localParameters, setLocalParameters] = useState(parameters || {});
  const [expandedPanels, setExpandedPanels] = useState(['generation']);

  // Initialize parameters from config when it loads
  useEffect(() => {
    if (config && config.parameter_schemas) {
      const defaultParams = {};
      config.parameter_schemas.parameters.forEach(param => {
        defaultParams[param.name] = param.validation.default;
      });

      // Merge with existing parameters
      const mergedParams = { ...defaultParams, ...parameters };
      setLocalParameters(mergedParams);
    }
  }, [config, parameters]);

  // Handle parameter change
  const handleParameterChange = (parameterName, value) => {
    const newParameters = { ...localParameters, [parameterName]: value };
    setLocalParameters(newParameters);

    // Notify parent component
    if (onParameterChange) {
      onParameterChange(parameterName, value);
    }
  };

  // Reset parameters to defaults
  const handleReset = () => {
    if (config && config.parameter_schemas) {
      const defaultParams = {};
      config.parameter_schemas.parameters.forEach(param => {
        defaultParams[param.name] = param.validation.default;
      });
      setLocalParameters(defaultParams);
    }
  };

  // Toggle panel expansion
  const handlePanelToggle = (panelId) => {
    setExpandedPanels(prev =>
      prev.includes(panelId)
        ? prev.filter(id => id !== panelId)
        : [...prev, panelId]
    );
  };

  // Render parameter control based on type
  const renderParameterControl = (paramConfig) => {
    const { name, type, label, description, validation, ui_config } = paramConfig;
    const value = localParameters[name];

    const commonProps = {
      size: ui_config?.compact ? 'small' : 'medium',
      sx: { mb: 2 },
    };

    switch (type) {
      case 'number':
        if (validation.type === 'integer') {
          return (
            <Box key={name} {...commonProps}>
              <FormControl fullWidth>
                <InputLabel>{label}</InputLabel>
                <TextField
                  type="number"
                  value={value || validation.default}
                  onChange={(e) => handleParameterChange(name, parseInt(e.target.value))}
                  inputProps={{
                    min: validation.minimum,
                    max: validation.maximum,
                    step: validation.step || 1,
                  }}
                  label={label}
                  helperText={description}
                />
              </FormControl>
            </Box>
          );
        } else {
          return (
            <Box key={name} {...commonProps}>
              <Typography gutterBottom>{label}</Typography>
              <Slider
                value={value || validation.default}
                onChange={(e, newValue) => handleParameterChange(name, newValue)}
                min={validation.minimum}
                max={validation.maximum}
                step={validation.step || 0.1}
                marks={ui_config?.marks || false}
                valueLabelDisplay={ui_config?.show_value ? 'auto' : 'off'}
                sx={{
                  color: 'primary.main',
                  '& .MuiSlider-track': {
                    border: 'none',
                  },
                  '& .MuiSlider-thumb': {
                    height: 24,
                    width: 24,
                    backgroundColor: '#fff',
                    border: '2px solid currentColor',
                    '&:focus, &:hover, &.Mui-active, &.Mui-focusVisible': {
                      boxShadow: 'inherit',
                    },
                    '&:before': {
                      display: 'none',
                    },
                  },
                }}
              />
              {ui_config?.min_label && ui_config?.max_label && (
                <Box sx={{ display: 'flex', justifyContent: 'space-between' }}>
                  <Typography variant="caption" color="text.secondary">
                    {ui_config.min_label}
                  </Typography>
                  <Typography variant="caption" color="text.secondary">
                    {ui_config.max_label}
                  </Typography>
                </Box>
              )}
              {description && (
                <Typography variant="caption" color="text.secondary" sx={{ mt: 1, display: 'block' }}>
                  {description}
                </Typography>
              )}
            </Box>
          );
        }

      case 'string':
        if (validation.type === 'enum') {
          return (
            <FormControl fullWidth key={name} {...commonProps}>
              <InputLabel>{label}</InputLabel>
              <Select
                value={value || validation.default}
                onChange={(e) => handleParameterChange(name, e.target.value)}
                label={label}
              >
                {validation.values.map(option => (
                  <MenuItem key={option} value={option}>
                    {option}
                  </MenuItem>
                ))}
              </Select>
              {description && (
                <Typography variant="caption" color="text.secondary" sx={{ mt: 1 }}>
                  {description}
                </Typography>
              )}
            </FormControl>
          );
        }
        return null;

      case 'boolean':
        return (
          <FormControl fullWidth key={name} {...commonProps}>
            <FormControlLabel
              control={
                <Switch
                  checked={value || validation.default}
                  onChange={(e) => handleParameterChange(name, e.target.checked)}
                  color="primary"
                />
              }
              label={
                <Box>
                  <Typography variant="body2">{label}</Typography>
                  {description && (
                    <Typography variant="caption" color="text.secondary">
                      {description}
                    </Typography>
                  )}
                </Box>
              }
            />
          </FormControl>
        );

      case 'array':
        if (validation.items?.type === 'enum') {
          return (
            <FormControl fullWidth key={name} {...commonProps}>
              <InputLabel>{label}</InputLabel>
              <Select
                multiple
                value={value || validation.default || []}
                onChange={(e) => handleParameterChange(name, e.target.value)}
                label={label}
                renderValue={(selected) => selected.join(', ')}
              >
                {validation.items.values.map(option => (
                  <MenuItem key={option} value={option}>
                    {option}
                  </MenuItem>
                ))}
              </Select>
              {description && (
                <Typography variant="caption" color="text.secondary" sx={{ mt: 1 }}>
                  {description}
                </Typography>
              )}
            </FormControl>
          );
        }
        return null;

      default:
        return null;
    }
  };

  if (!config || !config.parameter_schemas) {
    return (
      <Box sx={{ p: 2 }}>
        <Typography>Loading parameters...</Typography>
      </Box>
    );
  }

  const { parameter_schemas } = config;
  const { parameters: paramConfigs, parameter_groups } = parameter_schemas;

  return (
    <Box sx={{ width: '100%' }}>
      {/* Panel Actions */}
      <Box sx={{ mb: 2, display: 'flex', gap: 1 }}>
        <Button
          startIcon={<RefreshIcon />}
          onClick={handleReset}
          size="small"
          variant="outlined"
        >
          Reset
        </Button>
        <Button
          startIcon={<SaveIcon />}
          size="small"
          variant="outlined"
          disabled
        >
          Save Preset
        </Button>
        <Button
          startIcon={<FolderOpenIcon />}
          size="small"
          variant="outlined"
          disabled
        >
          Load Preset
        </Button>
      </Box>

      {/* Parameter Groups */}
      {parameter_groups && Object.entries(parameter_groups).map(([groupId, groupConfig]) => (
        <Accordion
          key={groupId}
          expanded={expandedPanels.includes(groupId)}
          onChange={() => handlePanelToggle(groupId)}
          sx={{ mb: 1 }}
        >
          <AccordionSummary expandIcon={<ExpandMoreIcon />}>
            <Box sx={{ display: 'flex', alignItems: 'center', width: '100%' }}>
              <Typography variant="h6" sx={{ flexGrow: 1 }}>
                {groupConfig.label}
              </Typography>
              <Tooltip title={groupConfig.description}>
                <IconButton size="small">
                  <HelpIcon fontSize="small" />
                </IconButton>
              </Tooltip>
            </Box>
          </AccordionSummary>
          <AccordionDetails sx={{ p: 2 }}>
            {/* Parameters in this group */}
            {groupConfig.parameters.map(paramName => {
              const paramConfig = paramConfigs.find(p => p.name === paramName);
              if (!paramConfig) return null;

              return renderParameterControl(paramConfig);
            })}
          </AccordionDetails>
        </Accordion>
      ))}

      {/* Ungrouped Parameters */}
      {paramConfigs.filter(param =>
        !parameter_groups ||
        !Object.values(parameter_groups).some(group =>
          group.parameters.includes(param.name)
        )
      ).length > 0 && (
        <Accordion
          expanded={expandedPanels.includes('other')}
          onChange={() => handlePanelToggle('other')}
          sx={{ mb: 1 }}
        >
          <AccordionSummary expandIcon={<ExpandMoreIcon />}>
            <Typography variant="h6">Other Parameters</Typography>
          </AccordionSummary>
          <AccordionDetails sx={{ p: 2 }}>
            {paramConfigs
              .filter(param =>
                !parameter_groups ||
                !Object.values(parameter_groups).some(group =>
                  group.parameters.includes(param.name)
                )
              )
              .map(paramConfig => renderParameterControl(paramConfig))
            }
          </AccordionDetails>
        </Accordion>
      )}
    </Box>
  );
};

export default ParameterPanel;