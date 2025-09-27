import { createTheme } from '@mui/material/styles';

// Theme configurations
const themes = {
  light: createTheme({
    palette: {
      mode: 'light',
      primary: {
        main: '#1976d2',
        light: '#42a5f5',
        dark: '#1565c0',
        contrastText: '#ffffff',
      },
      secondary: {
        main: '#dc004e',
        light: '#ff5983',
        dark: '#9a0036',
        contrastText: '#ffffff',
      },
      background: {
        default: '#fafafa',
        paper: '#ffffff',
      },
      text: {
        primary: '#212121',
        secondary: '#757575',
      },
      divider: '#e0e0e0',
    },
    typography: {
      fontFamily: [
        'Inter',
        '-apple-system',
        'BlinkMacSystemFont',
        '"Segoe UI"',
        'Roboto',
        '"Helvetica Neue"',
        'Arial',
        'sans-serif',
      ].join(','),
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
    },
    components: {
      MuiButton: {
        styleOverrides: {
          root: {
            borderRadius: 8,
            textTransform: 'none',
            fontWeight: 500,
            padding: '8px 16px',
          },
          contained: {
            boxShadow: '0 2px 8px rgba(25, 118, 210, 0.2)',
            '&:hover': {
              boxShadow: '0 4px 12px rgba(25, 118, 210, 0.3)',
            },
          },
        },
      },
      MuiCard: {
        styleOverrides: {
          root: {
            borderRadius: 12,
            boxShadow: '0 2px 8px rgba(0, 0, 0, 0.1)',
            '&:hover': {
              boxShadow: '0 4px 12px rgba(0, 0, 0, 0.15)',
            },
          },
        },
      },
      MuiPaper: {
        styleOverrides: {
          root: {
            borderRadius: 8,
          },
        },
      },
      MuiDrawer: {
        styleOverrides: {
          paper: {
            borderRight: '1px solid #e0e0e0',
          },
        },
      },
    },
    shape: {
      borderRadius: 8,
    },
  }),

  dark: createTheme({
    palette: {
      mode: 'dark',
      primary: {
        main: '#42a5f5',
        light: '#64b5f6',
        dark: '#1e88e5',
        contrastText: '#ffffff',
      },
      secondary: {
        main: '#f48fb1',
        light: '#f8bbd9',
        dark: '#ec407a',
        contrastText: '#000000',
      },
      background: {
        default: '#121212',
        paper: '#1e1e1e',
      },
      text: {
        primary: '#ffffff',
        secondary: '#b3b3b3',
      },
      divider: '#333333',
    },
    typography: {
      fontFamily: [
        'Inter',
        '-apple-system',
        'BlinkMacSystemFont',
        '"Segoe UI"',
        'Roboto',
        '"Helvetica Neue"',
        'Arial',
        'sans-serif',
      ].join(','),
    },
    components: {
      MuiButton: {
        styleOverrides: {
          root: {
            borderRadius: 8,
            textTransform: 'none',
            fontWeight: 500,
          },
        },
      },
      MuiCard: {
        styleOverrides: {
          root: {
            borderRadius: 12,
            backgroundImage: 'none',
          },
        },
      },
      MuiPaper: {
        styleOverrides: {
          root: {
            borderRadius: 8,
            backgroundImage: 'none',
          },
        },
      },
      MuiDrawer: {
        styleOverrides: {
          paper: {
            borderRight: '1px solid #333333',
          },
        },
      },
    },
  }),
};

// Theme manager class
class ThemeManager {
  constructor() {
    this.currentTheme = 'light';
    this.themes = themes;
    this.listeners = new Set();

    // Detect system theme preference
    this.detectSystemTheme();
  }

  // Detect system theme preference
  detectSystemTheme() {
    if (window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches) {
      this.currentTheme = 'dark';
    }
  }

  // Set theme by name
  setTheme(themeName) {
    if (!this.themes[themeName]) {
      console.warn(`Theme '${themeName}' not found, falling back to light`);
      themeName = 'light';
    }

    this.currentTheme = themeName;
    this.notifyListeners();
    this.saveThemePreference();
  }

  // Get current theme object
  getTheme() {
    return this.themes[this.currentTheme];
  }

  // Get current theme name
  getCurrentThemeName() {
    return this.currentTheme;
  }

  // Get all available themes
  getAvailableThemes() {
    return Object.keys(this.themes);
  }

  // Toggle between light and dark themes
  toggleTheme() {
    const newTheme = this.currentTheme === 'light' ? 'dark' : 'light';
    this.setTheme(newTheme);
  }

  // Set theme to auto (follow system preference)
  setAutoTheme() {
    this.detectSystemTheme();
    this.notifyListeners();
    localStorage.setItem('chordmaster_theme', 'auto');
  }

  // Save theme preference to localStorage
  saveThemePreference() {
    localStorage.setItem('chordmaster_theme', this.currentTheme);
  }

  // Load theme preference from localStorage
  loadThemePreference() {
    try {
      const saved = localStorage.getItem('chordmaster_theme');
      if (saved && this.themes[saved]) {
        this.currentTheme = saved;
        return true;
      }
    } catch (error) {
      console.error('Failed to load theme preference:', error);
    }
    return false;
  }

  // Subscribe to theme changes
  subscribe(listener) {
    this.listeners.add(listener);
    return () => {
      this.listeners.delete(listener);
    };
  }

  // Notify listeners of theme changes
  notifyListeners() {
    this.listeners.forEach(listener => {
      try {
        listener(this.getTheme(), this.currentTheme);
      } catch (error) {
        console.error('Theme listener error:', error);
      }
    });
  }

  // Get theme colors for custom components
  getThemeColors() {
    const theme = this.getTheme();
    return {
      primary: theme.palette.primary.main,
      secondary: theme.palette.secondary.main,
      background: theme.palette.background.default,
      paper: theme.palette.background.paper,
      text: theme.palette.text.primary,
      textSecondary: theme.palette.text.secondary,
    };
  }

  // Check if current theme is dark
  isDarkTheme() {
    return this.currentTheme === 'dark';
  }

  // Initialize theme from saved preference or system
  initialize() {
    // Try to load saved preference first
    if (!this.loadThemePreference()) {
      // If no saved preference, use system preference
      this.detectSystemTheme();
    }
    this.notifyListeners();
  }
}

// Create singleton instance
export const themeManager = new ThemeManager();

// Auto-initialize on load
themeManager.initialize();