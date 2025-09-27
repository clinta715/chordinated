/**
 * Theme Manager for ChordMaster GUI
 * Manages dynamic theming and theme switching
 */

import { createTheme } from '@mui/material/styles';

class ThemeManager {
  constructor() {
    this.currentTheme = null;
    this.themeConfig = {
      default: {
        primary_color: '#1976d2',
        secondary_color: '#dc004e',
        background_color: '#ffffff',
        surface_color: '#f5f5f5',
        text_primary: '#212121',
        text_secondary: '#757575',
        border_color: '#e0e0e0',
        error_color: '#d32f2f',
        success_color: '#2e7d32',
        warning_color: '#f57c00',
      },
      dark: {
        primary_color: '#90caf9',
        secondary_color: '#f48fb1',
        background_color: '#121212',
        surface_color: '#1e1e1e',
        text_primary: '#ffffff',
        text_secondary: '#b3b3b3',
        border_color: '#333333',
        error_color: '#f44336',
        success_color: '#4caf50',
        warning_color: '#ff9800',
      },
    };

    this.muiThemeCache = new Map();
  }

  /**
   * Set the current theme
   */
  setTheme(themeName) {
    if (!this.themeConfig[themeName]) {
      console.warn(`Theme "${themeName}" not found, using default`);
      themeName = 'default';
    }

    this.currentTheme = themeName;
    return this.getTheme();
  }

  /**
   * Get the current theme configuration
   */
  getThemeConfig(themeName = null) {
    const theme = themeName || this.currentTheme || 'default';
    return this.themeConfig[theme] || this.themeConfig.default;
  }

  /**
   * Get Material-UI theme object
   */
  getTheme(themeName = null) {
    const theme = themeName || this.currentTheme || 'default';

    if (this.muiThemeCache.has(theme)) {
      return this.muiThemeCache.get(theme);
    }

    const config = this.getThemeConfig(theme);
    const muiTheme = this.createMuiTheme(config);

    this.muiThemeCache.set(theme, muiTheme);
    return muiTheme;
  }

  /**
   * Create Material-UI theme from configuration
   */
  createMuiTheme(config) {
    return createTheme({
      palette: {
        mode: this.isDarkTheme(config) ? 'dark' : 'light',
        primary: {
          main: config.primary_color,
          contrastText: this.getContrastText(config.primary_color),
        },
        secondary: {
          main: config.secondary_color,
          contrastText: this.getContrastText(config.secondary_color),
        },
        background: {
          default: config.background_color,
          paper: config.surface_color,
        },
        text: {
          primary: config.text_primary,
          secondary: config.text_secondary,
        },
        error: {
          main: config.error_color,
        },
        success: {
          main: config.success_color,
        },
        warning: {
          main: config.warning_color,
        },
        divider: config.border_color,
      },
      typography: {
        fontFamily: '"Inter", "Roboto", "Helvetica", "Arial", sans-serif',
        h1: {
          fontSize: '2.5rem',
          fontWeight: 600,
          lineHeight: 1.2,
        },
        h2: {
          fontSize: '2rem',
          fontWeight: 600,
          lineHeight: 1.3,
        },
        h3: {
          fontSize: '1.75rem',
          fontWeight: 600,
          lineHeight: 1.4,
        },
        h4: {
          fontSize: '1.5rem',
          fontWeight: 600,
          lineHeight: 1.4,
        },
        h5: {
          fontSize: '1.25rem',
          fontWeight: 600,
          lineHeight: 1.5,
        },
        h6: {
          fontSize: '1rem',
          fontWeight: 600,
          lineHeight: 1.5,
        },
        body1: {
          fontSize: '1rem',
          lineHeight: 1.6,
        },
        body2: {
          fontSize: '0.875rem',
          lineHeight: 1.5,
        },
        caption: {
          fontSize: '0.75rem',
          lineHeight: 1.4,
        },
      },
      shape: {
        borderRadius: 8,
      },
      components: {
        MuiButton: {
          styleOverrides: {
            root: {
              textTransform: 'none',
              fontWeight: 500,
              borderRadius: 8,
              padding: '8px 16px',
            },
            contained: {
              boxShadow: '0 2px 8px rgba(0, 0, 0, 0.15)',
              '&:hover': {
                boxShadow: '0 4px 12px rgba(0, 0, 0, 0.25)',
              },
            },
          },
        },
        MuiPaper: {
          styleOverrides: {
            root: {
              borderRadius: 8,
            },
            elevation1: {
              boxShadow: '0 2px 8px rgba(0, 0, 0, 0.1)',
            },
            elevation2: {
              boxShadow: '0 4px 12px rgba(0, 0, 0, 0.15)',
            },
            elevation3: {
              boxShadow: '0 6px 16px rgba(0, 0, 0, 0.2)',
            },
          },
        },
        MuiCard: {
          styleOverrides: {
            root: {
              borderRadius: 12,
              boxShadow: '0 2px 12px rgba(0, 0, 0, 0.08)',
              '&:hover': {
                boxShadow: '0 4px 20px rgba(0, 0, 0, 0.12)',
              },
            },
          },
        },
        MuiTextField: {
          styleOverrides: {
            root: {
              '& .MuiOutlinedInput-root': {
                borderRadius: 8,
              },
            },
          },
        },
        MuiSelect: {
          styleOverrides: {
            root: {
              borderRadius: 8,
            },
          },
        },
        MuiChip: {
          styleOverrides: {
            root: {
              borderRadius: 6,
              fontWeight: 500,
            },
          },
        },
        MuiSlider: {
          styleOverrides: {
            root: {
              color: config.primary_color,
            },
            thumb: {
              backgroundColor: '#fff',
              border: `2px solid ${config.primary_color}`,
              '&:hover': {
                boxShadow: '0 0 0 8px rgba(25, 118, 210, 0.16)',
              },
            },
            track: {
              backgroundColor: config.primary_color,
            },
            rail: {
              backgroundColor: 'rgba(0, 0, 0, 0.2)',
            },
          },
        },
        MuiSwitch: {
          styleOverrides: {
            root: {
              '& .MuiSwitch-switchBase.Mui-checked': {
                color: config.primary_color,
              },
              '& .MuiSwitch-switchBase.Mui-checked + .MuiSwitch-track': {
                backgroundColor: config.primary_color,
              },
            },
          },
        },
        MuiLinearProgress: {
          styleOverrides: {
            root: {
              borderRadius: 4,
              backgroundColor: 'rgba(0, 0, 0, 0.1)',
            },
            bar: {
              borderRadius: 4,
              backgroundColor: config.primary_color,
            },
          },
        },
        MuiAccordion: {
          styleOverrides: {
            root: {
              borderRadius: 8,
              '&:before': {
                display: 'none',
              },
              '&.Mui-expanded': {
                margin: 0,
              },
            },
          },
        },
      },
      spacing: 8,
    });
  }

  /**
   * Determine if theme is dark
   */
  isDarkTheme(config) {
    // Simple heuristic based on background brightness
    const rgb = this.hexToRgb(config.background_color);
    if (!rgb) return false;

    const brightness = (rgb.r * 299 + rgb.g * 587 + rgb.b * 114) / 1000;
    return brightness < 128;
  }

  /**
   * Get appropriate contrast text color
   */
  getContrastText(backgroundColor) {
    const rgb = this.hexToRgb(backgroundColor);
    if (!rgb) return '#000';

    const brightness = (rgb.r * 299 + rgb.g * 587 + rgb.b * 114) / 1000;
    return brightness > 186 ? '#000' : '#fff';
  }

  /**
   * Convert hex color to RGB
   */
  hexToRgb(hex) {
    const result = /^#?([a-f\d]{2})([a-f\d]{2})([a-f\d]{2})$/i.exec(hex);
    return result ? {
      r: parseInt(result[1], 16),
      g: parseInt(result[2], 16),
      b: parseInt(result[3], 16)
    } : null;
  }

  /**
   * Add custom theme
   */
  addTheme(name, config) {
    this.themeConfig[name] = config;
    // Clear cached MUI theme
    this.muiThemeCache.delete(name);
  }

  /**
   * Remove custom theme
   */
  removeTheme(name) {
    if (name !== 'default' && name !== 'dark') {
      delete this.themeConfig[name];
      this.muiThemeCache.delete(name);
    }
  }

  /**
   * Get all available themes
   */
  getAvailableThemes() {
    return Object.keys(this.themeConfig);
  }

  /**
   * Get theme CSS variables
   */
  getThemeCSSVariables(themeName = null) {
    const config = this.getThemeConfig(themeName);
    const isDark = this.isDarkTheme(config);

    return {
      '--primary-color': config.primary_color,
      '--secondary-color': config.secondary_color,
      '--background-color': config.background_color,
      '--surface-color': config.surface_color,
      '--text-primary': config.text_primary,
      '--text-secondary': config.text_secondary,
      '--border-color': config.border_color,
      '--error-color': config.error_color,
      '--success-color': config.success_color,
      '--warning-color': config.warning_color,
      '--theme-mode': isDark ? 'dark' : 'light',
    };
  }

  /**
   * Apply theme to document
   */
  applyThemeToDocument(themeName = null) {
    const variables = this.getThemeCSSVariables(themeName);

    Object.entries(variables).forEach(([property, value]) => {
      document.documentElement.style.setProperty(property, value);
    });

    // Add theme class to body
    document.body.className = document.body.className
      .replace(/theme-\w+/g, '')
      .trim();

    const theme = themeName || this.currentTheme || 'default';
    document.body.classList.add(`theme-${theme}`);
  }

  /**
   * Save theme preference
   */
  saveThemePreference(themeName) {
    try {
      localStorage.setItem('chordmaster_theme', themeName);
      this.currentTheme = themeName;
    } catch (error) {
      console.warn('Could not save theme preference:', error);
    }
  }

  /**
   * Load theme preference
   */
  loadThemePreference() {
    try {
      const savedTheme = localStorage.getItem('chordmaster_theme');
      if (savedTheme && this.themeConfig[savedTheme]) {
        this.currentTheme = savedTheme;
        return savedTheme;
      }
    } catch (error) {
      console.warn('Could not load theme preference:', error);
    }

    // Default to system preference
    const prefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
    const defaultTheme = prefersDark ? 'dark' : 'default';
    this.currentTheme = defaultTheme;
    return defaultTheme;
  }

  /**
   * Toggle between light and dark theme
   */
  toggleDarkMode() {
    const current = this.currentTheme;
    const newTheme = current === 'dark' ? 'default' : 'dark';
    this.setTheme(newTheme);
    this.saveThemePreference(newTheme);
    return newTheme;
  }

  /**
   * Watch for system theme changes
   */
  watchSystemTheme(onChange) {
    const mediaQuery = window.matchMedia('(prefers-color-scheme: dark)');

    const handleChange = (e) => {
      if (!localStorage.getItem('chordmaster_theme')) {
        const systemTheme = e.matches ? 'dark' : 'default';
        this.currentTheme = systemTheme;
        this.applyThemeToDocument();
        if (onChange) onChange(systemTheme);
      }
    };

    mediaQuery.addEventListener('change', handleChange);
    return () => mediaQuery.removeEventListener('change', handleChange);
  }

  /**
   * Initialize theme system
   */
  initialize() {
    // Load saved preference or use system preference
    const initialTheme = this.loadThemePreference();
    this.applyThemeToDocument(initialTheme);

    // Watch for system theme changes if no preference is saved
    if (!localStorage.getItem('chordmaster_theme')) {
      this.watchSystemTheme((theme) => {
        console.log('System theme changed to:', theme);
      });
    }

    return initialTheme;
  }
}

// Export singleton instance
export const themeManager = new ThemeManager();
export default themeManager;