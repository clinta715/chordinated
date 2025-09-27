import React, { useState, useMemo } from 'react';
import { 
  Box, 
  Typography, 
  Paper, 
  Slider, 
  Select, 
  MenuItem, 
  FormControl, 
  InputLabel, 
  Checkbox, 
 FormControlLabel,
  Chip,
  ToggleButton,
  ToggleButtonGroup
} from '@mui/material';

const VisualizationFilter = ({ results, onFilterChange }) => {
  const [filters, setFilters] = useState({
    key: [],
    mode: [],
    complexity: [1, 5],
    similarity: [0, 1],
    length: [1, 32],
    timestampRange: null,
    searchQuery: ''
  });

  const [showAdvanced, setShowAdvanced] = useState(false);

  // Get unique values for dropdowns
  const uniqueKeys = useMemo(() => {
    if (!results) return [];
    const keys = new Set();
    results.forEach(result => {
      if (result.key) keys.add(result.key);
    });
    return Array.from(keys).sort();
  }, [results]);

  const uniqueModes = useMemo(() => {
    if (!results) return [];
    const modes = new Set();
    results.forEach(result => {
      if (result.mode) modes.add(result.mode);
    });
    return Array.from(modes).sort();
  }, [results]);

  const handleKeyChange = (event) => {
    const value = event.target.value;
    const newKeys = typeof value === 'string' ? value.split(',') : value;
    setFilters(prev => ({ ...prev, key: newKeys }));
  };

  const handleModeChange = (event) => {
    const value = event.target.value;
    const newModes = typeof value === 'string' ? value.split(',') : value;
    setFilters(prev => ({ ...prev, mode: newModes }));
  };

  const handleComplexityChange = (event, newValue) => {
    setFilters(prev => ({ ...prev, complexity: newValue }));
  };

  const handleSimilarityChange = (event, newValue) => {
    setFilters(prev => ({ ...prev, similarity: newValue }));
  };

  const handleLengthChange = (event, newValue) => {
    setFilters(prev => ({ ...prev, length: newValue }));
  };

  const handleSearchChange = (event) => {
    setFilters(prev => ({ ...prev, searchQuery: event.target.value }));
  };

  const handleResetFilters = () => {
    setFilters({
      key: [],
      mode: [],
      complexity: [1, 5],
      similarity: [0, 1],
      length: [1, 32],
      timestampRange: null,
      searchQuery: ''
    });
  };

 const filteredResults = useMemo(() => {
    if (!results) return [];

    return results.filter(result => {
      // Key filter
      if (filters.key.length > 0 && !filters.key.includes(result.key)) {
        return false;
      }

      // Mode filter
      if (filters.mode.length > 0 && !filters.mode.includes(result.mode)) {
        return false;
      }

      // Complexity filter
      if (result.complexity && 
          (result.complexity < filters.complexity[0] || result.complexity > filters.complexity[1])) {
        return false;
      }

      // Similarity filter
      if (result.similarity_score !== undefined && 
          (result.similarity_score < filters.similarity[0] || result.similarity_score > filters.similarity[1])) {
        return false;
      }

      // Length filter
      if (result.length && 
          (result.length < filters.length[0] || result.length > filters.length[1])) {
        return false;
      }

      // Search query filter
      if (filters.searchQuery && filters.searchQuery.trim() !== '') {
        const query = filters.searchQuery.toLowerCase();
        const searchableText = [
          result.name,
          result.id,
          result.key,
          result.mode,
          result.description
        ].filter(Boolean).join(' ').toLowerCase();
        
        if (!searchableText.includes(query)) {
          return false;
        }
      }

      return true;
    });
  }, [results, filters]);

  // Trigger parent callback when filters change
  React.useEffect(() => {
    if (onFilterChange) {
      onFilterChange(filteredResults, filters);
    }
  }, [filteredResults, filters, onFilterChange]);

  return (
    <Paper sx={{ p: 2, mb: 2 }}>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
        <Typography variant="h6">
          Filter Results
        </Typography>
        <Box sx={{ display: 'flex', gap: 1 }}>
          <Chip
            label={`Filtered: ${filteredResults.length}/${results ? results.length : 0}`}
            size="small"
            color={filteredResults.length === (results ? results.length : 0) ? 'default' : 'primary'}
          />
          <Chip
            label="Reset"
            size="small"
            onClick={handleResetFilters}
            sx={{ cursor: 'pointer' }}
          />
        </Box>
      </Box>

      <Box sx={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: 2, mb: 2 }}>
        {/* Search Input */}
        <FormControl fullWidth size="small">
          <InputLabel>Search</InputLabel>
          <input
            type="text"
            value={filters.searchQuery}
            onChange={handleSearchChange}
            placeholder="Search by name, key, etc."
            style={{
              padding: '8px 12px',
              border: '1px solid #ccc',
              borderRadius: '4px',
              fontSize: '14px'
            }}
          />
        </FormControl>

        {/* Key Filter */}
        <FormControl fullWidth size="small">
          <InputLabel>Key</InputLabel>
          <Select
            multiple
            value={filters.key}
            onChange={handleKeyChange}
            label="Key"
            renderValue={(selected) => (
              <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 0.5 }}>
                {selected.map((value) => (
                  <Chip key={value} label={value} size="small" />
                ))}
              </Box>
            )}
          >
            {uniqueKeys.map((key) => (
              <MenuItem key={key} value={key}>
                <Checkbox checked={filters.key.indexOf(key) > -1} />
                {key}
              </MenuItem>
            ))}
          </Select>
        </FormControl>

        {/* Mode Filter */}
        <FormControl fullWidth size="small">
          <InputLabel>Mode</InputLabel>
          <Select
            multiple
            value={filters.mode}
            onChange={handleModeChange}
            label="Mode"
            renderValue={(selected) => (
              <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 0.5 }}>
                {selected.map((value) => (
                  <Chip key={value} label={value} size="small" />
                ))}
              </Box>
            )}
          >
            {uniqueModes.map((mode) => (
              <MenuItem key={mode} value={mode}>
                <Checkbox checked={filters.mode.indexOf(mode) > -1} />
                {mode}
              </MenuItem>
            ))}
          </Select>
        </FormControl>
      </Box>

      <Box sx={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', gap: 2 }}>
        {/* Similarity Range */}
        <Box>
          <Typography variant="body2" gutterBottom>
            Similarity: {filters.similarity[0].toFixed(2)} - {filters.similarity[1].toFixed(2)}
          </Typography>
          <Slider
            value={filters.similarity}
            onChange={handleSimilarityChange}
            min={0}
            max={1}
            step={0.01}
            valueLabelDisplay="auto"
            marks={[
              { value: 0, label: '0' },
              { value: 0.5, label: '0.5' },
              { value: 1, label: '1' }
            ]}
          />
        </Box>

        {/* Complexity Range */}
        <Box>
          <Typography variant="body2" gutterBottom>
            Complexity: {filters.complexity[0]} - {filters.complexity[1]}
          </Typography>
          <Slider
            value={filters.complexity}
            onChange={handleComplexityChange}
            min={1}
            max={5}
            step={1}
            valueLabelDisplay="auto"
            marks={[
              { value: 1, label: '1' },
              { value: 2, label: '2' },
              { value: 3, label: '3' },
              { value: 4, label: '4' },
              { value: 5, label: '5' }
            ]}
          />
        </Box>

        {/* Length Range */}
        <Box>
          <Typography variant="body2" gutterBottom>
            Length: {filters.length[0]} - {filters.length[1]}
          </Typography>
          <Slider
            value={filters.length}
            onChange={handleLengthChange}
            min={1}
            max={32}
            step={1}
            valueLabelDisplay="auto"
            marks={[
              { value: 1, label: '1' },
              { value: 8, label: '8' },
              { value: 16, label: '16' },
              { value: 24, label: '24' },
              { value: 32, label: '32' }
            ]}
          />
        </Box>
      </Box>

      {/* Advanced Filters Toggle */}
      <Box sx={{ mt: 2 }}>
        <ToggleButtonGroup
          value={showAdvanced}
          exclusive
          onChange={(e, newValue) => setShowAdvanced(newValue)}
          size="small"
        >
          <ToggleButton value={false}>Basic Filters</ToggleButton>
          <ToggleButton value={true}>Advanced Filters</ToggleButton>
        </ToggleButtonGroup>
      </Box>

      {showAdvanced && (
        <Box sx={{ mt: 2, p: 2, backgroundColor: '#f5f5f5', borderRadius: 1 }}>
          <Typography variant="subtitle2" gutterBottom>
            Advanced Filter Options
          </Typography>
          <Box sx={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: 2 }}>
            {/* Additional advanced filters can be added here */}
            <Typography variant="body2" color="text.secondary">
              Advanced filtering options will be available based on your data structure
            </Typography>
          </Box>
        </Box>
      )}
    </Paper>
  );
};

export default VisualizationFilter;