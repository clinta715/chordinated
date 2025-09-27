# ChordMaster GUI

A modern, responsive React-based graphical user interface for ChordMaster chord progression analysis and generation.

## Features

- 🎵 **Drag-and-Drop Interface**: Intuitive file upload with visual feedback
- 🔍 **Similarity Analysis**: Advanced visualization of chord progression similarities
- ⚙️ **Dynamic Parameters**: Schema-driven parameter controls with real-time preview
- 📊 **Multiple View Modes**: Network graph, matrix, and timeline visualizations
- 📱 **Responsive Design**: Works seamlessly on desktop and mobile devices
- 🎨 **Theme Support**: Light and dark themes with customization options
- 📤 **Export Options**: Multiple formats (MIDI, CSV, JSON, PDF) with batch processing
- 🔧 **Configuration-Driven**: UI components generated from configuration schemas

## Technology Stack

- **Frontend Framework**: React 18+ with TypeScript support
- **UI Components**: Material-UI (MUI) for consistent, accessible design
- **State Management**: React Query for server state and caching
- **Drag & Drop**: React DnD for file upload functionality
- **Visualization**: D3.js for interactive similarity graphs
- **Build Tool**: Webpack 5 with Babel for modern JavaScript
- **Styling**: CSS3 with CSS custom properties for theming

## Quick Start

### Prerequisites

- Node.js 16+ and npm
- Python backend (ChordMaster API) running on port 8000

### Installation

1. **Navigate to the web directory:**
   ```bash
   cd chordmaster/gui/web
   ```

2. **Install dependencies:**
   ```bash
   npm install
   ```

3. **Start development server:**
   ```bash
   npm run dev
   ```

4. **Open browser:**
   Navigate to `http://localhost:3000`

### Build for Production

```bash
npm run build
```

The built files will be in the `dist/` directory.

## Project Structure

```
chordmaster/gui/web/
├── public/                 # Static assets
├── src/                   # Source code
│   ├── components/        # React components
│   │   ├── DragDropZone.jsx
│   │   ├── ParameterPanel.jsx
│   │   ├── SimilarityViewer.jsx
│   │   ├── ResultsGrid.jsx
│   │   ├── ProgressIndicator.jsx
│   │   └── ExportPanel.jsx
│   ├── config/           # Configuration management
│   │   ├── schemaLoader.js
│   │   └── themeManager.js
│   ├── services/         # API and business logic
│   │   └── apiService.js
│   ├── utils/            # Utility functions
│   ├── styles/           # Global styles and themes
│   │   └── styles.css
│   └── App.jsx          # Main application component
├── index.html           # HTML template
├── package.json         # Dependencies and scripts
├── webpack.config.js    # Build configuration
└── README.md           # This file
```

## Configuration

The GUI is entirely configuration-driven. Configuration schemas are loaded from:

1. **API endpoints** (if available)
2. **Fallback local schemas** (embedded in the application)

### Key Configuration Files

- `ui_schemas.json` - UI component definitions and layouts
- `parameter_schemas.json` - Parameter definitions and validation
- `component_schemas.json` - Component-specific configurations
- `layout_schemas.json` - Layout definitions

## Development

### Available Scripts

- `npm start` - Start development server
- `npm run dev` - Alias for start
- `npm run build` - Build for production
- `npm run lint` - Run ESLint
- `npm run format` - Format code with Prettier
- `npm test` - Run tests

### Development Guidelines

1. **Component Structure**: Use functional components with hooks
2. **Styling**: Use Material-UI components and theme system
3. **State Management**: Use React Query for server state
4. **Error Handling**: Implement proper error boundaries
5. **Accessibility**: Follow WCAG guidelines
6. **Performance**: Optimize re-renders and use memoization

### Adding New Components

1. Create component file in `src/components/`
2. Add configuration to appropriate schema file
3. Register component in component registry
4. Update routing if needed

## API Integration

The GUI communicates with the ChordMaster backend API through the `apiService`:

### Main Endpoints

- `POST /api/upload` - Upload MIDI files
- `POST /api/search` - Search for similar progressions
- `POST /api/generate` - Generate new progressions
- `POST /api/export` - Export results
- `GET /api/schemas/*` - Load configuration schemas

### Error Handling

The application includes comprehensive error handling:

- Network errors with retry logic
- Validation errors with user feedback
- File upload errors with progress tracking
- API response errors with detailed messages

## Theming

The application supports dynamic theming:

### Built-in Themes

- **Default** (Light theme)
- **Dark** theme
- Custom themes can be added via configuration

### Theme Customization

Themes can be customized by modifying the theme configuration or adding new themes through the theme manager.

## Deployment

### Environment Variables

Configure the following environment variables:

```bash
REACT_APP_API_BASE_URL=http://localhost:8000/api
REACT_APP_VERSION=1.0.0
```

### Production Build

1. Set environment variables
2. Run `npm run build`
3. Deploy the `dist/` folder to your web server
4. Configure server to serve `index.html` for all routes (SPA routing)

### Docker Deployment

```dockerfile
FROM nginx:alpine
COPY dist/ /usr/share/nginx/html
COPY nginx.conf /etc/nginx/nginx.conf
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

## Browser Support

- Chrome 90+
- Firefox 88+
- Safari 14+
- Edge 90+

## Contributing

1. Follow the existing code style and patterns
2. Write tests for new components
3. Update documentation
4. Ensure accessibility compliance
5. Test on multiple browsers and devices

## Troubleshooting

### Common Issues

1. **Build fails**: Clear node_modules and reinstall
2. **API connection fails**: Check backend is running and CORS is configured
3. **Styles not loading**: Check webpack configuration
4. **Components not rendering**: Verify component imports and exports

### Debug Mode

Enable debug mode by setting `DEBUG=true` in environment variables to see detailed logging.

## License

MIT License - see main project LICENSE file.