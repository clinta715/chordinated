# ChordMaster GUI Guide

This comprehensive guide covers the Graphical User Interface (GUI) components and features of ChordMaster.

## Overview

The ChordMaster GUI provides a modern, intuitive web-based interface for chord progression generation, analysis, and management. Built with React and Material-UI, the GUI offers drag-and-drop functionality, real-time parameter controls, and interactive visualizations.

## System Requirements

### Prerequisites

- **Node.js**: 16.0.0 or higher
- **npm**: 6.0.0 or higher (included with Node.js)
- **Python Backend**: ChordMaster API server running on port 8000
- **Modern Browser**: Chrome 90+, Firefox 88+, Safari 14+, Edge 90+

### Hardware Requirements

- **CPU**: 2-core processor minimum
- **RAM**: 4GB minimum, 8GB recommended
- **Storage**: 500MB free space for installation
- **Display**: 1024x768 minimum resolution

## Installation

### Step 1: Install Node.js Dependencies

Navigate to the GUI directory and install dependencies:

```bash
cd chordmaster/gui/web
npm install
```

### Step 2: Configure Environment (Optional)

Create or modify the `.env` file in the GUI directory:

```bash
# .env
REACT_APP_API_BASE_URL=http://localhost:8000/api
REACT_APP_VERSION=2.0.0
REACT_APP_DEBUG=true
```

### Step 3: Start Development Server

Launch the development server:

```bash
npm run dev
```

The GUI will be available at `http://localhost:3000`.

### Step 4: Verify Installation

1. Open your browser and navigate to `http://localhost:3000`
2. Check that the ChordMaster logo and interface load correctly
3. Verify that all navigation tabs are functional
4. Test drag-and-drop functionality with a sample MIDI file

## User Interface Overview

### Main Layout

The GUI follows a modern, responsive design with the following main areas:

```
┌─────────────────────────────────────────────────────────────┐
│                        Header                               │
├─────────────────────────────────────────────────────────────┤
│  Navigation Tabs: Generate | Analyze | Search | Settings   │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│                     Main Content Area                       │
│                                                             │
├─────────────────────────────────────────────────────────────┤
│                        Footer                               │
└─────────────────────────────────────────────────────────────┘
```

### Navigation Tabs

#### 1. Generate Tab
- **Purpose**: Create new chord progressions
- **Features**: Parameter controls, real-time preview, multiple output formats
- **Access**: Click "Generate" in the navigation bar

#### 2. Analyze Tab
- **Purpose**: Upload and analyze MIDI files
- **Features**: Drag-and-drop upload, feature extraction, vector analysis
- **Access**: Click "Analyze" in the navigation bar

#### 3. Search Tab
- **Purpose**: Search for similar chord progressions
- **Features**: Similarity search, filtering options, result visualization
- **Access**: Click "Search" in the navigation bar

#### 4. Settings Tab
- **Purpose**: Configure application preferences
- **Features**: Theme selection, audio settings, export preferences
- **Access**: Click "Settings" in the navigation bar

## Generate Tab

### Parameter Panel

The parameter panel provides comprehensive controls for chord generation:

#### Basic Parameters
- **Key**: Root key selection (C, C#, D, D#, E, F, F#, G, G#, A, A#, B)
- **Mode**: Musical mode selection (Major, Minor, Dorian, Phrygian, Lydian, Mixolydian, Locrian, Harmonic Minor)
- **Length**: Number of chords (4-32)
- **Complexity**: Harmonic complexity level (1-5)

#### Advanced Parameters
- **Randomness**: Balance between structure and creativity (0.0-1.0)
- **Tempo**: Playback tempo in BPM (60-200)
- **Extensions**: Include 7th, 9th, 11th, 13th chords
- **Voice Leading**: Enforce smooth voice leading principles

#### Output Options
- **Format**: MIDI, JSON, or Text output
- **Filename**: Custom filename (auto-generated if not specified)
- **Include Metadata**: Add generation parameters to output

### Real-Time Preview

The GUI provides real-time preview of generated progressions:

- **Chord Display**: Visual representation of chord sequence
- **Audio Preview**: Click chords to hear them played
- **MIDI Export**: Generate and download MIDI files instantly
- **Parameter Feedback**: Immediate response to parameter changes

### Generation Workflow

1. **Select Parameters**: Choose key, mode, length, and complexity
2. **Adjust Advanced Settings**: Fine-tune randomness and extensions
3. **Preview**: Generate and preview the chord progression
4. **Refine**: Adjust parameters based on preview results
5. **Export**: Save in desired format (MIDI, JSON, or Text)

## Analyze Tab

### File Upload

#### Drag-and-Drop Interface
- **Supported Formats**: MIDI (.mid, .midi), JSON (.json)
- **File Size Limit**: 50MB per file
- **Multiple Files**: Upload multiple files simultaneously
- **Progress Tracking**: Visual upload progress indicators

#### Upload Process
1. **Drag files** into the upload zone or click to browse
2. **Preview** file information before processing
3. **Select** analysis options (full analysis, chroma only, etc.)
4. **Process** files with progress tracking
5. **View Results** in the analysis results panel

### Analysis Features

#### Feature Extraction
- **Chord Analysis**: Identify chords and progressions
- **Key Detection**: Determine musical key and mode
- **Tempo Analysis**: Extract tempo and rhythmic information
- **Harmonic Analysis**: Assess harmonic complexity and structure

#### Vector Generation
- **Chroma Vectors**: 12-dimensional pitch class distributions
- **Chord Vectors**: Progression-based embeddings
- **Temporal Vectors**: Rhythm and timing features
- **Composite Vectors**: Multi-modal vector representations

#### Visualization
- **Chord Diagrams**: Visual chord representations
- **Progression Maps**: 2D projection of chord relationships
- **Similarity Heatmaps**: Visual similarity comparisons
- **Timeline Views**: Temporal analysis displays

### Analysis Results

#### Result Display
- **Summary Statistics**: Key metrics and measurements
- **Detailed Analysis**: Comprehensive feature breakdown
- **Comparison Tools**: Compare against database entries
- **Export Options**: Save results in multiple formats

#### Interactive Features
- **Playback Controls**: Play analyzed progressions
- **Zoom and Pan**: Navigate detailed visualizations
- **Filtering**: Filter results by various criteria
- **Search Integration**: Add results to search database

## Search Tab

### Similarity Search

#### Query Interface
- **Vector Query**: Search by vector embeddings
- **MIDI Query**: Search by uploading MIDI files
- **Parameter Query**: Search by musical parameters
- **Text Query**: Search by chord names or descriptions

#### Search Filters
- **Key Filter**: Filter by musical key
- **Mode Filter**: Filter by musical mode
- **Complexity Filter**: Filter by harmonic complexity
- **Length Filter**: Filter by progression length
- **Similarity Threshold**: Set minimum similarity score

#### Search Results
- **Result List**: Ranked list of similar progressions
- **Similarity Scores**: Numerical similarity measurements
- **Metadata Display**: Generation parameters and metadata
- **Preview Options**: Preview and compare results

### Visualization Modes

#### Network Graph
- **Nodes**: Represent individual chord progressions
- **Edges**: Represent similarity relationships
- **Clustering**: Group similar progressions
- **Interactive**: Click nodes for details, drag to explore

#### Similarity Matrix
- **Grid Display**: 2D matrix of similarity scores
- **Heatmap**: Color-coded similarity visualization
- **Hierarchical Clustering**: Dendrogram representation
- **Interactive Selection**: Select regions for detailed view

#### Timeline View
- **Temporal Layout**: Time-based progression display
- **Evolution Tracking**: Track progression development
- **Animation**: Animated transitions between progressions
- **Playback**: Synchronized audio playback

#### Comparison View
- **Side-by-Side**: Compare multiple progressions
- **Difference Highlighting**: Visual difference indicators
- **Synchronized Scrolling**: Linked navigation
- **Merge Preview**: Preview merged progressions

## Settings Tab

### Theme Configuration

#### Light Theme
- **Clean Interface**: Bright, professional appearance
- **High Contrast**: Easy readability in bright environments
- **Standard Colors**: Familiar color scheme

#### Dark Theme
- **Eye-Friendly**: Reduced eye strain in low light
- **Battery Saving**: OLED display optimization
- **Modern Look**: Contemporary dark interface

#### Custom Themes
- **Color Customization**: Personalize accent colors
- **Font Selection**: Choose preferred fonts
- **Layout Options**: Adjust component spacing
- **Theme Export**: Save and share custom themes

### Audio Settings

#### Playback Options
- **Instrument Selection**: Choose MIDI instruments
- **Volume Control**: Master and individual track volumes
- **Pan Settings**: Stereo positioning
- **Reverb/Effects**: Audio processing options

#### Preview Settings
- **Chord Duration**: Set preview playback length
- **Note Velocity**: Control playback intensity
- **Instrument Bank**: Select sound banks
- **MIDI Output**: Configure MIDI device output

### Export Preferences

#### Default Formats
- **MIDI Settings**: Default tempo, instrument, format
- **JSON Structure**: Metadata inclusion, formatting
- **Text Layout**: Chord notation style, formatting

#### Batch Settings
- **Naming Convention**: Auto-generated filename patterns
- **Directory Structure**: Default output organization
- **Compression**: File compression options
- **Metadata**: Default metadata inclusion

### Performance Settings

#### Rendering Options
- **Animation Quality**: Graphics performance vs. quality
- **Update Frequency**: Real-time update intervals
- **Caching**: Memory vs. performance optimization
- **Lazy Loading**: Component loading strategies

#### Network Settings
- **Timeout Values**: API request timeouts
- **Retry Limits**: Network error retry attempts
- **Connection Pooling**: HTTP connection management
- **Offline Mode**: Offline functionality options

## Advanced Features

### Batch Operations

#### Batch Generation
- **Multiple Progressions**: Generate many progressions at once
- **Parameter Sweeps**: Systematically vary parameters
- **Monte Carlo Methods**: Probabilistic generation strategies
- **Result Filtering**: Automatic quality filtering

#### Batch Analysis
- **File Processing**: Analyze entire directories
- **Parallel Processing**: Multi-threaded analysis
- **Progress Tracking**: Real-time progress monitoring
- **Error Handling**: Robust error recovery

#### Batch Export
- **Format Conversion**: Convert between formats in bulk
- **Archive Creation**: Create ZIP archives
- **Metadata Extraction**: Extract metadata from batches
- **Quality Control**: Batch quality validation

### Collaborative Features

#### Shared Workspaces
- **Project Sharing**: Share progressions and analyses
- **Real-time Collaboration**: Live editing and feedback
- **Version Control**: Track changes and revisions
- **Comment System**: Add notes and annotations

#### Integration APIs
- **RESTful API**: Programmatic access to features
- **WebSocket Support**: Real-time updates
- **Authentication**: User authentication and authorization
- **Rate Limiting**: API usage management

### Advanced Visualizations

#### 3D Chord Spaces
- **Dimensionality Reduction**: Multi-dimensional scaling
- **Interactive 3D**: Rotate, zoom, and explore
- **Clustering**: Automatic grouping of similar progressions
- **Animation**: Smooth transitions and morphing

#### Musical Analysis Views
- **Harmonic Function**: Functional harmony analysis
- **Voice Leading**: Voice leading visualization
- **Tension/Release**: Musical tension analysis
- **Style Recognition**: Automatic style identification

#### Comparative Analysis
- **A/B Testing**: Compare different progressions
- **Statistical Analysis**: Statistical comparisons
- **Pattern Recognition**: Identify common patterns
- **Evolution Tracking**: Track progression evolution

## Troubleshooting

### Common Issues

#### Performance Problems
- **Slow Loading**: Clear browser cache, check network
- **Memory Usage**: Close unused tabs, restart browser
- **Rendering Issues**: Update graphics drivers, check GPU acceleration

#### Upload Problems
- **File Rejection**: Check file format and size limits
- **Upload Failure**: Check network connection, try smaller files
- **Processing Errors**: Verify file integrity, check for corruption

#### Audio Issues
- **No Sound**: Check audio settings, browser permissions
- **Playback Errors**: Verify MIDI support, check audio drivers
- **Latency Problems**: Adjust buffer size, check audio interface

#### Search Problems
- **No Results**: Check search parameters, verify database
- **Slow Search**: Optimize filters, check database performance
- **Incorrect Results**: Review similarity thresholds, check metadata

### Debug Mode

Enable debug mode for detailed logging:

```bash
# Set debug environment variable
export REACT_APP_DEBUG=true

# Or add to .env file
echo "REACT_APP_DEBUG=true" >> .env
```

### Browser Console

Access browser developer tools (F12) for:
- **Console Errors**: JavaScript errors and warnings
- **Network Tab**: API request/response details
- **Performance Tab**: Rendering and memory usage
- **Application Tab**: Local storage and cache

## Performance Optimization

### Browser Optimization
- **Hardware Acceleration**: Enable GPU acceleration
- **Memory Management**: Clear browser cache regularly
- **Extension Management**: Disable unnecessary extensions
- **Update Browser**: Keep browser updated

### System Optimization
- **Memory**: Ensure adequate RAM availability
- **Storage**: Maintain free disk space
- **Network**: Stable internet connection
- **Power Settings**: High performance power plan

### Application Settings
- **Animation Quality**: Reduce for better performance
- **Update Frequency**: Lower frequency for slower systems
- **Caching**: Enable aggressive caching
- **Preloading**: Disable for slower connections

## Accessibility

### Keyboard Navigation
- **Tab Navigation**: Navigate through all interactive elements
- **Keyboard Shortcuts**: Standard shortcuts for common actions
- **Focus Indicators**: Clear visual focus indicators
- **Skip Links**: Quick navigation to main content

### Screen Reader Support
- **ARIA Labels**: Comprehensive labeling for screen readers
- **Semantic HTML**: Proper heading structure and landmarks
- **Alternative Text**: Descriptions for visual elements
- **Live Regions**: Dynamic content announcements

### Visual Accessibility
- **High Contrast**: High contrast mode support
- **Font Scaling**: Support for larger text sizes
- **Color Independence**: Information not conveyed by color alone
- **Motion Sensitivity**: Option to reduce animations

## Mobile Support

### Responsive Design
- **Touch Interface**: Optimized for touch interactions
- **Mobile Navigation**: Collapsible navigation menu
- **Touch Gestures**: Swipe, pinch, and tap gestures
- **Mobile Keyboard**: Optimized on-screen keyboard

### Performance on Mobile
- **Battery Optimization**: Reduced power consumption
- **Network Efficiency**: Optimized data usage
- **Offline Support**: Limited offline functionality
- **Caching Strategy**: Aggressive caching for mobile

### Mobile-Specific Features
- **Gesture Controls**: Swipe gestures for navigation
- **Voice Input**: Voice command support (future)
- **Camera Integration**: QR code and image recognition
- **Location Services**: Location-based features (future)

## API Integration

### RESTful API

The GUI communicates with the ChordMaster backend through RESTful APIs:

#### Core Endpoints
- `POST /api/upload` - Upload MIDI files
- `POST /api/search` - Search for similar progressions
- `POST /api/generate` - Generate new progressions
- `POST /api/export` - Export results
- `GET /api/schemas/*` - Load configuration schemas

#### Authentication
- **API Keys**: Optional API key authentication
- **Session Management**: Browser session handling
- **CORS Support**: Cross-origin request handling
- **Rate Limiting**: Request rate management

### WebSocket Support

Real-time features use WebSocket connections:

#### Real-time Updates
- **Live Generation**: Real-time generation progress
- **Collaborative Editing**: Live collaboration features
- **Status Updates**: Operation status notifications
- **Error Reporting**: Real-time error notifications

#### Connection Management
- **Auto-reconnect**: Automatic reconnection on connection loss
- **Heartbeat**: Connection health monitoring
- **Message Queuing**: Message queuing for offline periods
- **Graceful Degradation**: Fallback for WebSocket unavailable

## Deployment

### Development Deployment
- **Local Development**: Run on localhost for development
- **Hot Reload**: Automatic reloading on code changes
- **Debug Tools**: Development debugging tools enabled
- **Source Maps**: Source code mapping for debugging

### Production Deployment
- **Build Process**: Optimized production build
- **Static Hosting**: Serve static files from CDN
- **Environment Configuration**: Production environment variables
- **Security Headers**: Security hardening headers

### Container Deployment
- **Docker Support**: Containerized deployment
- **Multi-stage Builds**: Optimized Docker builds
- **Environment Variables**: Container environment configuration
- **Health Checks**: Container health monitoring

## Contributing to the GUI

### Development Setup
1. **Fork Repository**: Fork the main repository
2. **Clone Fork**: Clone your forked repository
3. **Install Dependencies**: Run `npm install`
4. **Start Development**: Run `npm run dev`
5. **Create Branch**: Create feature branch for changes

### Code Standards
- **ESLint**: JavaScript linting standards
- **Prettier**: Code formatting standards
- **TypeScript**: Type safety (where applicable)
- **React Best Practices**: Component design patterns

### Testing
- **Unit Tests**: Component and utility testing
- **Integration Tests**: Component integration testing
- **E2E Tests**: End-to-end user workflow testing
- **Accessibility Tests**: Accessibility compliance testing

### Pull Request Process
1. **Create Feature Branch**: Branch from main
2. **Make Changes**: Implement features or fixes
3. **Add Tests**: Include appropriate tests
4. **Update Documentation**: Update relevant documentation
5. **Submit PR**: Create pull request with description

This GUI guide provides comprehensive coverage of the ChordMaster graphical interface. For specific development tasks, refer to the developer documentation in the `docs/developers/` directory. For troubleshooting specific issues, see the [Troubleshooting Guide](../support/troubleshooting.md).