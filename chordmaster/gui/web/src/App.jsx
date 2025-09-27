import React, { useState, useEffect } from 'react';
import {
  ThemeProvider,
  CssBaseline,
  Box,
  AppBar,
  Toolbar,
  Typography,
  IconButton,
  Drawer,
  useMediaQuery,
  useTheme,
 Tabs,
  Tab,
} from '@mui/material';
import {
  Menu as MenuIcon,
  MusicNote as MusicNoteIcon,
  Settings as SettingsIcon,
  Help as HelpIcon,
  BarChart as BarChartIcon,
} from '@mui/icons-material';
import { SnackbarProvider } from 'notistack';

// Import components
import DragDropZone from './components/DragDropZone.jsx';
import ParameterPanel from './components/ParameterPanel.jsx';
import SimilarityViewer from './components/SimilarityViewer.jsx';
import ResultsGrid from './components/ResultsGrid.jsx';
import ProgressIndicator from './components/ProgressIndicator.jsx';
import ExportPanel from './components/ExportPanel.jsx';
import MidiDatabaseVisualizer from './components/MidiDatabaseVisualizer.jsx';

// Import services and utilities
import { loadConfig } from './config/schemaLoader.js';
import { apiService } from './services/apiService.js';
import { configService } from './services/configService.js';
import { themeManager } from './config/themeManager.js';

// Import styles
import './styles.css';

const DRAWER_WIDTH = 320;

function App() {
  const [config, setConfig] = useState(null);
 const [parameters, setParameters] = useState({});
 const [uploadedFiles, setUploadedFiles] = useState([]);
  const [similarityResults, setSimilarityResults] = useState([]);
  const [selectedResults, setSelectedResults] = useState([]);
  const [isProcessing, setIsProcessing] = useState(false);
 const [progress, setProgress] = useState(0);
  const [error, setError] = useState(null);
 const [mobileDrawerOpen, setMobileDrawerOpen] = useState(false);
  const [activeTab, setActiveTab] = useState(0);

  const theme = useTheme();
 const isMobile = useMediaQuery(theme.breakpoints.down('md'));

  // Load configuration on app startup
  useEffect(() => {
    const initializeApp = async () => {
      try {
        const appConfig = await loadConfig();
        setConfig(appConfig);

        // Initialize parameters from config
        const defaultParams = {};
        appConfig.parameter_schemas.parameters.forEach(param => {
          defaultParams[param.name] = param.validation.default;
        });
        setParameters(defaultParams);

        // Initialize theme
        themeManager.setTheme(appConfig.ui_config.themes.default);
      } catch (err) {
        console.error('Failed to initialize app:', err);
        setError('Failed to load application configuration');
      }
    };

    initializeApp();
  }, []);

  // Handle file uploads
  const handleFilesUploaded = async (files) => {
    setIsProcessing(true);
    setProgress(0);
    setError(null);

    try {
      const uploadPromises = files.map(async (file) => {
        const result = await apiService.uploadMidiFile(file);
        return result;
      });

      const uploadResults = await Promise.all(uploadPromises);

      setUploadedFiles(prev => [...prev, ...uploadResults]);
      setIsProcessing(false);
      setProgress(100);
    } catch (err) {
      console.error('File upload failed:', err);
      setError('Failed to upload files. Please try again.');
      setIsProcessing(false);
    }
  };

  // Handle parameter changes
 const handleParameterChange = (parameterName, value) => {
    setParameters(prev => ({
      ...prev,
      [parameterName]: value
    }));

    // Real-time preview (optional)
    // debouncedPreviewGeneration({ ...parameters, [parameterName]: value });
  };

  // Handle similarity search
 const handleSimilaritySearch = async () => {
    if (uploadedFiles.length === 0) {
      setError('Please upload MIDI files first');
      return;
    }

    setIsProcessing(true);
    setProgress(0);

    try {
      const searchPromises = uploadedFiles.map(async (file) => {
        const results = await apiService.searchSimilarProgressions(file.id, parameters);
        return results;
      });

      const searchResults = await Promise.all(searchPromises);
      const allResults = searchResults.flat();

      setSimilarityResults(allResults);
      setIsProcessing(false);
      setProgress(100);
    } catch (err) {
      console.error('Similarity search failed:', err);
      setError('Similarity search failed. Please try again.');
      setIsProcessing(false);
    }
 };

  // Handle result selection
 const handleResultSelection = (selectedIds) => {
    setSelectedResults(selectedIds);
 };

  // Handle export
  const handleExport = async (format, selectedIds) => {
    try {
      await apiService.exportResults(selectedIds, format);
    } catch (err) {
      console.error('Export failed:', err);
      setError('Export failed. Please try again.');
    }
 };

  // Handle drawer toggle
 const handleDrawerToggle = () => {
    setMobileDrawerOpen(!mobileDrawerOpen);
  };

  const handleTabChange = (event, newValue) => {
    setActiveTab(newValue);
  };

  if (!config) {
    return (
      <Box
        display="flex"
        justifyContent="center"
        alignItems="center"
        minHeight="100vh"
      >
        <Typography variant="h6">Loading ChordMaster...</Typography>
      </Box>
    );
  }

  const drawerContent = (
    <Box sx={{ p: 2, height: '100%', display: 'flex', flexDirection: 'column' }}>
      {/* File Upload Zone */}
      <DragDropZone
        onFilesUploaded={handleFilesUploaded}
        disabled={isProcessing}
      />

      {/* Parameter Controls */}
      <ParameterPanel
        parameters={parameters}
        onParameterChange={handleParameterChange}
        config={config}
      />

      {/* Export Panel */}
      <ExportPanel
        selectedResults={selectedResults}
        onExport={handleExport}
        disabled={selectedResults.length === 0}
      />
    </Box>
  );

  return (
    <ThemeProvider theme={themeManager.getTheme()}>
      <CssBaseline />
      <SnackbarProvider
        maxSnack={3}
        anchorOrigin={{
          vertical: 'bottom',
          horizontal: 'right',
        }}
      >
        <Box sx={{ display: 'flex', minHeight: '100vh' }}>
          {/* App Bar */}
          <AppBar
            position="fixed"
            sx={{
              width: { md: `calc(100% - ${DRAWER_WIDTH}px)` },
              ml: { md: `${DRAWER_WIDTH}px` },
            }}
          >
            <Toolbar>
              <IconButton
                color="inherit"
                aria-label="open drawer"
                edge="start"
                onClick={handleDrawerToggle}
                sx={{ mr: 2, display: { md: 'none' } }}
              >
                <MenuIcon />
              </IconButton>

              <MusicNoteIcon sx={{ mr: 2 }} />
              <Typography variant="h6" noWrap component="div" sx={{ flexGrow: 1 }}>
                ChordMaster
              </Typography>

              {/* Tabs for switching between views */}
              <Tabs
                value={activeTab}
                onChange={handleTabChange}
                textColor="inherit"
                indicatorColor="secondary"
                sx={{ ml: 2 }}
              >
                <Tab label="Analysis" icon={<MusicNoteIcon />} iconPosition="start" />
                <Tab label="Visualizer" icon={<BarChartIcon />} iconPosition="start" />
              </Tabs>

              <IconButton color="inherit" aria-label="settings" sx={{ ml: 1 }}>
                <SettingsIcon />
              </IconButton>
              <IconButton color="inherit" aria-label="help" sx={{ ml: 1 }}>
                <HelpIcon />
              </IconButton>
            </Toolbar>
          </AppBar>

          {/* Navigation Drawer */}
          <Box
            component="nav"
            sx={{ width: { md: DRAWER_WIDTH }, flexShrink: { md: 0 } }}
          >
            {/* Mobile drawer */}
            <Drawer
              variant="temporary"
              open={mobileDrawerOpen}
              onClose={handleDrawerToggle}
              ModalProps={{
                keepMounted: true, // Better open performance on mobile.
              }}
              sx={{
                display: { xs: 'block', md: 'none' },
                '& .MuiDrawer-paper': { boxSizing: 'border-box', width: DRAWER_WIDTH },
              }}
            >
              {drawerContent}
            </Drawer>

            {/* Desktop drawer */}
            <Drawer
              variant="permanent"
              sx={{
                display: { xs: 'none', md: 'block' },
                '& .MuiDrawer-paper': { boxSizing: 'border-box', width: DRAWER_WIDTH },
              }}
              open
            >
              {drawerContent}
            </Drawer>
          </Box>

          {/* Main Content */}
          <Box
            component="main"
            sx={{
              flexGrow: 1,
              p: 3,
              width: { md: `calc(100% - ${DRAWER_WIDTH}px)` },
              mt: '64px', // AppBar height
            }}
          >
            {/* Progress Indicator */}
            {isProcessing && (
              <ProgressIndicator
                progress={progress}
                message="Processing files and searching for similarities..."
              />
            )}

            {/* Error Display */}
            {error && (
              <Box sx={{ mb: 2 }}>
                <Typography color="error" variant="body2">
                  {error}
                </Typography>
              </Box>
            )}

            {/* Tab Content */}
            {activeTab === 0 && (
              <>
                {/* Similarity Viewer */}
                <SimilarityViewer
                  results={similarityResults}
                  onSelectionChange={handleResultSelection}
                  config={config}
                />

                {/* Results Grid */}
                {similarityResults.length > 0 && (
                  <ResultsGrid
                    results={similarityResults}
                    selectedIds={selectedResults}
                    onSelectionChange={handleResultSelection}
                    config={config}
                  />
                )}

                {/* Search Action Button */}
                {uploadedFiles.length > 0 && similarityResults.length === 0 && (
                  <Box sx={{ mt: 2, textAlign: 'center' }}>
                    <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                      {uploadedFiles.length} file(s) uploaded successfully
                    </Typography>
                    <button
                      onClick={handleSimilaritySearch}
                      disabled={isProcessing}
                      className="search-button"
                    >
                      Search for Similar Progressions
                    </button>
                  </Box>
                )}
              </>
            )}

            {activeTab === 1 && (
              <MidiDatabaseVisualizer
                results={similarityResults}
                config={config}
              />
            )}
          </Box>
        </Box>
      </SnackbarProvider>
    </ThemeProvider>
  );
}

export default App;