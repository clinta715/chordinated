import React, { useState, useMemo } from 'react';
import {
  Box,
  Grid,
  Card,
  CardContent,
  Typography,
  Checkbox,
  LinearProgress,
  FormControlLabel,
  IconButton,
  Tooltip,
  Chip,
  Button,
  TextField,
  InputAdornment,
  Select,
  MenuItem,
  FormControl,
  InputLabel,
  Paper,
} from '@mui/material';
import {
  PlayArrow as PlayIcon,
  Pause as PauseIcon,
  SkipNext as SkipNextIcon,
  SkipPrevious as SkipPreviousIcon,
  VolumeUp as VolumeIcon,
  Favorite as FavoriteIcon,
  FavoriteBorder as FavoriteBorderIcon,
  Search as SearchIcon,
  Sort as SortIcon,
  FilterList as FilterIcon,
} from '@mui/icons-material';

const ResultsGrid = ({
  results = [],
  selectedIds = [],
  onSelectionChange,
  config = null
}) => {
  const [sortBy, setSortBy] = useState('similarity');
  const [sortOrder, setSortOrder] = useState('desc');
  const [searchTerm, setSearchTerm] = useState('');
  const [filterKey, setFilterKey] = useState('all');
  const [filterMode, setFilterMode] = useState('all');
  const [playingId, setPlayingId] = useState(null);
  const [favorites, setFavorites] = useState(new Set());

  // Sort and filter results
  const processedResults = useMemo(() => {
    let filtered = results.filter(result => {
      // Text search
      if (searchTerm) {
        const searchLower = searchTerm.toLowerCase();
        const matchesSearch =
          (result.metadata?.filename || result.id).toLowerCase().includes(searchLower) ||
          (result.metadata?.key || '').toLowerCase().includes(searchLower) ||
          (result.metadata?.mode || '').toLowerCase().includes(searchLower);
        if (!matchesSearch) return false;
      }

      // Key filter
      if (filterKey !== 'all' && result.metadata?.key !== filterKey) {
        return false;
      }

      // Mode filter
      if (filterMode !== 'all' && result.metadata?.mode !== filterMode) {
        return false;
      }

      return true;
    });

    // Sort results
    filtered.sort((a, b) => {
      let aVal, bVal;

      switch (sortBy) {
        case 'similarity':
          aVal = 1 - a.distance;
          bVal = 1 - b.distance;
          break;
        case 'filename':
          aVal = result.metadata?.filename || result.id;
          bVal = result.metadata?.filename || result.id;
          break;
        case 'key':
          aVal = result.metadata?.key || '';
          bVal = result.metadata?.key || '';
          break;
        case 'mode':
          aVal = result.metadata?.mode || '';
          bVal = result.metadata?.mode || '';
          break;
        case 'length':
          aVal = result.metadata?.length || 0;
          bVal = result.metadata?.length || 0;
          break;
        case 'complexity':
          aVal = result.metadata?.complexity || 0;
          bVal = result.metadata?.complexity || 0;
          break;
        default:
          aVal = 1 - a.distance;
          bVal = 1 - b.distance;
      }

      if (sortOrder === 'asc') {
        return aVal < bVal ? -1 : aVal > bVal ? 1 : 0;
      } else {
        return aVal > bVal ? -1 : aVal < bVal ? 1 : 0;
      }
    });

    return filtered;
  }, [results, sortBy, sortOrder, searchTerm, filterKey, filterMode]);

  // Handle select all
  const handleSelectAll = (checked) => {
    if (checked) {
      onSelectionChange(processedResults.map(r => r.id));
    } else {
      onSelectionChange([]);
    }
  };

  // Handle individual selection
  const handleSelectOne = (resultId, checked) => {
    const newSelection = checked
      ? [...selectedIds, resultId]
      : selectedIds.filter(id => id !== resultId);
    onSelectionChange(newSelection);
  };

  // Handle play/pause
  const handlePlayPause = (resultId) => {
    if (playingId === resultId) {
      setPlayingId(null);
      // Stop audio playback
    } else {
      setPlayingId(resultId);
      // Start audio playback
    }
  };

  // Handle favorite toggle
  const handleFavoriteToggle = (resultId) => {
    setFavorites(prev => {
      const newFavorites = new Set(prev);
      if (newFavorites.has(resultId)) {
        newFavorites.delete(resultId);
      } else {
        newFavorites.add(resultId);
      }
      return newFavorites;
    });
  };

  // Get available keys for filter
  const availableKeys = useMemo(() => {
    const keys = new Set(results.map(r => r.metadata?.key).filter(Boolean));
    return Array.from(keys).sort();
  }, [results]);

  // Get available modes for filter
  const availableModes = useMemo(() => {
    const modes = new Set(results.map(r => r.metadata?.mode).filter(Boolean));
    return Array.from(modes).sort();
  }, [results]);

  return (
    <Box sx={{ mb: 3 }}>
      {/* Controls */}
      <Paper sx={{ p: 2, mb: 2 }}>
        <Grid container spacing={2} alignItems="center">
          {/* Search */}
          <Grid item xs={12} sm={6} md={3}>
            <TextField
              fullWidth
              placeholder="Search results..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              InputProps={{
                startAdornment: (
                  <InputAdornment position="start">
                    <SearchIcon />
                  </InputAdornment>
                ),
              }}
              size="small"
            />
          </Grid>

          {/* Sort */}
          <Grid item xs={12} sm={6} md={2}>
            <FormControl fullWidth size="small">
              <InputLabel>Sort By</InputLabel>
              <Select
                value={sortBy}
                onChange={(e) => setSortBy(e.target.value)}
                label="Sort By"
              >
                <MenuItem value="similarity">Similarity</MenuItem>
                <MenuItem value="filename">Filename</MenuItem>
                <MenuItem value="key">Key</MenuItem>
                <MenuItem value="mode">Mode</MenuItem>
                <MenuItem value="length">Length</MenuItem>
                <MenuItem value="complexity">Complexity</MenuItem>
              </Select>
            </FormControl>
          </Grid>

          {/* Filter Key */}
          <Grid item xs={12} sm={6} md={2}>
            <FormControl fullWidth size="small">
              <InputLabel>Key</InputLabel>
              <Select
                value={filterKey}
                onChange={(e) => setFilterKey(e.target.value)}
                label="Key"
              >
                <MenuItem value="all">All Keys</MenuItem>
                {availableKeys.map(key => (
                  <MenuItem key={key} value={key}>{key}</MenuItem>
                ))}
              </Select>
            </FormControl>
          </Grid>

          {/* Filter Mode */}
          <Grid item xs={12} sm={6} md={2}>
            <FormControl fullWidth size="small">
              <InputLabel>Mode</InputLabel>
              <Select
                value={filterMode}
                onChange={(e) => setFilterMode(e.target.value)}
                label="Mode"
              >
                <MenuItem value="all">All Modes</MenuItem>
                {availableModes.map(mode => (
                  <MenuItem key={mode} value={mode}>{mode}</MenuItem>
                ))}
              </Select>
            </FormControl>
          </Grid>

          {/* Select All */}
          <Grid item xs={12} sm={6} md={3}>
            <FormControlLabel
              control={
                <Checkbox
                  indeterminate={
                    selectedIds.length > 0 &&
                    selectedIds.length < processedResults.length
                  }
                  checked={
                    processedResults.length > 0 &&
                    selectedIds.length === processedResults.length
                  }
                  onChange={(e) => handleSelectAll(e.target.checked)}
                />
              }
              label={`Select All (${selectedIds.length}/${processedResults.length})`}
            />
          </Grid>
        </Grid>
      </Paper>

      {/* Results Summary */}
      <Box sx={{ mb: 2, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <Typography variant="h6">
          Search Results ({processedResults.length} of {results.length})
        </Typography>

        {selectedIds.length > 0 && (
          <Typography variant="body2" color="text.secondary">
            {selectedIds.length} selected
          </Typography>
        )}
      </Box>

      {/* Results Grid */}
      <Grid container spacing={2}>
        {processedResults.map((result) => {
          const isSelected = selectedIds.includes(result.id);
          const isFavorite = favorites.has(result.id);
          const similarity = 1 - result.distance;

          return (
            <Grid item xs={12} sm={6} md={4} lg={3} key={result.id}>
              <Card
                sx={{
                  height: '100%',
                  display: 'flex',
                  flexDirection: 'column',
                  transition: 'all 0.2s ease-in-out',
                  cursor: 'pointer',
                  border: isSelected ? 2 : 1,
                  borderColor: isSelected ? 'primary.main' : 'divider',
                  backgroundColor: isSelected ? 'action.selected' : 'background.paper',
                  '&:hover': {
                    transform: 'translateY(-2px)',
                    boxShadow: 3,
                  },
                }}
                onClick={() => handleSelectOne(result.id, !isSelected)}
              >
                <CardContent sx={{ flex: 1, p: 2 }}>
                  {/* Header */}
                  <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
                    <Checkbox
                      checked={isSelected}
                      onChange={(e) => handleSelectOne(result.id, e.target.checked)}
                      onClick={(e) => e.stopPropagation()}
                      size="small"
                    />
                    <Typography
                      variant="subtitle2"
                      sx={{
                        flex: 1,
                        minWidth: 0,
                        overflow: 'hidden',
                        textOverflow: 'ellipsis',
                        whiteSpace: 'nowrap',
                      }}
                    >
                      {result.metadata?.filename || result.id}
                    </Typography>
                    <IconButton
                      size="small"
                      onClick={(e) => {
                        e.stopPropagation();
                        handleFavoriteToggle(result.id);
                      }}
                    >
                      {isFavorite ? <FavoriteIcon color="error" /> : <FavoriteBorderIcon />}
                    </IconButton>
                  </Box>

                  {/* Similarity Bar */}
                  <Box sx={{ mb: 1 }}>
                    <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 0.5 }}>
                      <Typography variant="caption" color="text.secondary">
                        Similarity
                      </Typography>
                      <Typography variant="caption" color="text.secondary">
                        {Math.round(similarity * 100)}%
                      </Typography>
                    </Box>
                    <LinearProgress
                      variant="determinate"
                      value={similarity * 100}
                      sx={{
                        height: 6,
                        borderRadius: 1,
                        backgroundColor: 'grey.200',
                        '& .MuiLinearProgress-bar': {
                          backgroundColor: similarity > 0.7 ? 'success.main' :
                                         similarity > 0.4 ? 'warning.main' : 'error.main',
                        },
                      }}
                    />
                  </Box>

                  {/* Metadata */}
                  <Box sx={{ mb: 1 }}>
                    <Box sx={{ display: 'flex', gap: 0.5, mb: 0.5 }}>
                      {result.metadata?.key && (
                        <Chip
                          label={result.metadata.key}
                          size="small"
                          color="primary"
                          variant="outlined"
                        />
                      )}
                      {result.metadata?.mode && (
                        <Chip
                          label={result.metadata.mode}
                          size="small"
                          variant="outlined"
                        />
                      )}
                    </Box>

                    <Typography variant="caption" color="text.secondary" display="block">
                      Length: {result.metadata?.length || 'Unknown'} |
                      Complexity: {result.metadata?.complexity || 'Unknown'}
                    </Typography>

                    {result.metadata?.tempo && (
                      <Typography variant="caption" color="text.secondary" display="block">
                        Tempo: {result.metadata.tempo} BPM
                      </Typography>
                    )}
                  </Box>

                  {/* Playback Controls */}
                  <Box sx={{ display: 'flex', justifyContent: 'center', mt: 'auto' }}>
                    <Button
                      size="small"
                      variant="outlined"
                      startIcon={playingId === result.id ? <PauseIcon /> : <PlayIcon />}
                      onClick={(e) => {
                        e.stopPropagation();
                        handlePlayPause(result.id);
                      }}
                      sx={{ minWidth: 'auto' }}
                    >
                      {playingId === result.id ? 'Pause' : 'Play'}
                    </Button>
                  </Box>
                </CardContent>
              </Card>
            </Grid>
          );
        })}
      </Grid>

      {/* Empty State */}
      {processedResults.length === 0 && results.length > 0 && (
        <Paper sx={{ p: 4, textAlign: 'center' }}>
          <Typography variant="h6" color="text.secondary" gutterBottom>
            No results match your filters
          </Typography>
          <Typography variant="body2" color="text.secondary">
            Try adjusting your search terms or filters
          </Typography>
        </Paper>
      )}

      {processedResults.length === 0 && results.length === 0 && (
        <Paper sx={{ p: 4, textAlign: 'center' }}>
          <Typography variant="h6" color="text.secondary" gutterBottom>
            No results yet
          </Typography>
          <Typography variant="body2" color="text.secondary">
            Upload MIDI files and run a similarity search to see results here
          </Typography>
        </Paper>
      )}
    </Box>
  );
};

export default ResultsGrid;