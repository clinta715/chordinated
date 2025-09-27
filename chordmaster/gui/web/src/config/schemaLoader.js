// Schema loader for loading and managing application schemas
class SchemaLoader {
  constructor() {
    this.schemas = {
      parameter_schemas: {
        parameters: [
          {
            name: 'similarity_threshold',
            type: 'slider',
            label: 'Similarity Threshold',
            description: 'Minimum similarity score for results (0.0 to 1.0)',
            validation: {
              min: 0.0,
              max: 1.0,
              step: 0.1,
              default: 0.5,
              marks: [
                { value: 0.0, label: '0%' },
                { value: 0.5, label: '50%' },
                { value: 1.0, label: '100%' },
              ],
            },
          },
          {
            name: 'max_results',
            type: 'slider',
            label: 'Maximum Results',
            description: 'Maximum number of similar progressions to return',
            validation: {
              min: 1,
              max: 100,
              step: 1,
              default: 20,
              marks: [
                { value: 1, label: '1' },
                { value: 50, label: '50' },
                { value: 100, label: '100' },
              ],
            },
          },
          {
            name: 'search_algorithm',
            type: 'select',
            label: 'Search Algorithm',
            description: 'Algorithm used for similarity matching',
            validation: {
              default: 'cosine',
              options: [
                { value: 'cosine', label: 'Cosine Similarity' },
                { value: 'euclidean', label: 'Euclidean Distance' },
                { value: 'manhattan', label: 'Manhattan Distance' },
              ],
            },
          },
          {
            name: 'key_weight',
            type: 'slider',
            label: 'Key Matching Weight',
            description: 'Importance of key matching in similarity (0.0 to 1.0)',
            validation: {
              min: 0.0,
              max: 1.0,
              step: 0.1,
              default: 0.3,
            },
          },
          {
            name: 'rhythm_weight',
            type: 'slider',
            label: 'Rhythm Weight',
            description: 'Importance of rhythm patterns in similarity (0.0 to 1.0)',
            validation: {
              min: 0.0,
              max: 1.0,
              step: 0.1,
              default: 0.4,
            },
          },
          {
            name: 'chord_progression_weight',
            type: 'slider',
            label: 'Chord Progression Weight',
            description: 'Importance of chord sequence matching (0.0 to 1.0)',
            validation: {
              min: 0.0,
              max: 1.0,
              step: 0.1,
              default: 0.8,
            },
          },
        ],
      },
      ui_config: {
        themes: {
          default: 'light',
          available: ['light', 'dark', 'auto'],
        },
        layout: {
          drawerWidth: 320,
          maxContentWidth: 1200,
        },
        animations: {
          enabled: true,
          duration: 200,
        },
      },
    };
  }

  // Load configuration from API or cache
  async loadConfig() {
    try {
      // Try to load from API first
      const response = await fetch('/api/config');
      if (response.ok) {
        const apiConfig = await response.json();
        return this.mergeWithDefaults(apiConfig);
      }
    } catch (error) {
      console.warn('Failed to load config from API, using defaults:', error);
    }

    // Fall back to default configuration
    return this.getDefaultConfig();
  }

  // Get default configuration
  getDefaultConfig() {
    return JSON.parse(JSON.stringify(this.schemas));
  }

  // Merge API config with defaults
  mergeWithDefaults(apiConfig) {
    const merged = JSON.parse(JSON.stringify(this.schemas));

    // Deep merge the configurations
    if (apiConfig.parameter_schemas) {
      merged.parameter_schemas = {
        ...merged.parameter_schemas,
        ...apiConfig.parameter_schemas,
      };
    }

    if (apiConfig.ui_config) {
      merged.ui_config = {
        ...merged.ui_config,
        ...apiConfig.ui_config,
      };
    }

    return merged;
  }

  // Validate configuration against schema
  validateConfig(config) {
    const errors = [];

    // Validate parameter schemas
    if (config.parameter_schemas?.parameters) {
      config.parameter_schemas.parameters.forEach((param, index) => {
        if (!param.name) {
          errors.push(`Parameter ${index}: Missing name`);
        }
        if (!param.type) {
          errors.push(`Parameter ${param.name || index}: Missing type`);
        }
        if (!param.validation) {
          errors.push(`Parameter ${param.name || index}: Missing validation`);
        }
      });
    }

    return {
      isValid: errors.length === 0,
      errors,
    };
  }

  // Get parameter schema by name
  getParameterSchema(parameterName) {
    const parameter = this.schemas.parameter_schemas.parameters.find(
      p => p.name === parameterName
    );
    return parameter || null;
  }

  // Get all parameter schemas
  getAllParameterSchemas() {
    return [...this.schemas.parameter_schemas.parameters];
  }

  // Update parameter schema
  updateParameterSchema(parameterName, updates) {
    const index = this.schemas.parameter_schemas.parameters.findIndex(
      p => p.name === parameterName
    );

    if (index !== -1) {
      this.schemas.parameter_schemas.parameters[index] = {
        ...this.schemas.parameter_schemas.parameters[index],
        ...updates,
      };
      return true;
    }

    return false;
  }

  // Add new parameter schema
  addParameterSchema(parameterSchema) {
    if (!parameterSchema.name || !parameterSchema.type) {
      throw new Error('Parameter schema must have name and type');
    }

    // Check if parameter already exists
    if (this.getParameterSchema(parameterSchema.name)) {
      throw new Error(`Parameter '${parameterSchema.name}' already exists`);
    }

    this.schemas.parameter_schemas.parameters.push(parameterSchema);
    return true;
  }

  // Remove parameter schema
  removeParameterSchema(parameterName) {
    const index = this.schemas.parameter_schemas.parameters.findIndex(
      p => p.name === parameterName
    );

    if (index !== -1) {
      this.schemas.parameter_schemas.parameters.splice(index, 1);
      return true;
    }

    return false;
  }
}

// Create singleton instance
export const schemaLoader = new SchemaLoader();

// Convenience function to load config
export const loadConfig = () => schemaLoader.loadConfig();