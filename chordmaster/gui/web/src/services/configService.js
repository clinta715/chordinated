// Configuration service for managing app settings
class ConfigService {
  constructor() {
    this.defaultConfig = {
      version: '1.0.0',
      api: {
        baseUrl: process.env.REACT_APP_API_BASE_URL || 'http://localhost:8000/api',
        timeout: 30000,
      },
      ui: {
        theme: 'light',
        maxFileSize: 10 * 1024 * 1024, // 10MB
        maxResults: 100,
        defaultParameters: {
          similarity_threshold: 0.5,
          max_results: 20,
          search_type: 'similarity',
        },
      },
      upload: {
        allowedTypes: ['audio/midi', '.mid', '.midi'],
        maxFiles: 10,
      },
    };

    this.config = { ...this.defaultConfig };
    this.listeners = new Set();
  }

  // Get current configuration
  getConfig() {
    return { ...this.config };
  }

  // Update configuration
  updateConfig(newConfig) {
    this.config = { ...this.config, ...newConfig };
    this.notifyListeners();
  }

  // Reset to default configuration
  resetConfig() {
    this.config = { ...this.defaultConfig };
    this.notifyListeners();
  }

  // Get specific config section
  getConfigSection(section) {
    return this.config[section] ? { ...this.config[section] } : {};
  }

  // Update specific config section
  updateConfigSection(section, updates) {
    if (!this.config[section]) {
      this.config[section] = {};
    }
    this.config[section] = { ...this.config[section], ...updates };
    this.notifyListeners();
  }

  // Subscribe to configuration changes
  subscribe(listener) {
    this.listeners.add(listener);
    return () => {
      this.listeners.delete(listener);
    };
  }

  // Notify all listeners of configuration changes
  notifyListeners() {
    this.listeners.forEach(listener => {
      try {
        listener(this.getConfig());
      } catch (error) {
        console.error('Config listener error:', error);
      }
    });
  }

  // Save configuration to localStorage
  saveToStorage() {
    try {
      localStorage.setItem('chordmaster_config', JSON.stringify(this.config));
    } catch (error) {
      console.error('Failed to save config to localStorage:', error);
    }
  }

  // Load configuration from localStorage
  loadFromStorage() {
    try {
      const stored = localStorage.getItem('chordmaster_config');
      if (stored) {
        const parsedConfig = JSON.parse(stored);
        this.config = { ...this.defaultConfig, ...parsedConfig };
        this.notifyListeners();
        return true;
      }
    } catch (error) {
      console.error('Failed to load config from localStorage:', error);
    }
    return false;
  }

  // Export configuration for backup
  exportConfig() {
    return JSON.stringify(this.config, null, 2);
  }

  // Import configuration from backup
  importConfig(configJson) {
    try {
      const newConfig = JSON.parse(configJson);
      this.config = { ...this.defaultConfig, ...newConfig };
      this.notifyListeners();
      this.saveToStorage();
      return true;
    } catch (error) {
      console.error('Failed to import config:', error);
      return false;
    }
  }

  // Validate file against configuration
  validateFile(file) {
    const errors = [];

    // Check file type
    const isAllowedType = this.config.upload.allowedTypes.some(type => {
      if (type.startsWith('.')) {
        return file.name.toLowerCase().endsWith(type.toLowerCase());
      }
      return file.type === type;
    });

    if (!isAllowedType) {
      errors.push(`File type not allowed. Allowed types: ${this.config.upload.allowedTypes.join(', ')}`);
    }

    // Check file size
    if (file.size > this.config.ui.maxFileSize) {
      const maxSizeMB = this.config.ui.maxFileSize / (1024 * 1024);
      errors.push(`File too large. Maximum size: ${maxSizeMB}MB`);
    }

    return {
      isValid: errors.length === 0,
      errors,
    };
  }
}

// Create singleton instance
export const configService = new ConfigService();

// Auto-load from storage on initialization
configService.loadFromStorage();