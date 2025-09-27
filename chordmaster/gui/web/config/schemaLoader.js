/**
 * Schema Loader for ChordMaster GUI
 * Loads and manages configuration schemas for dynamic UI generation
 */

class SchemaLoader {
  constructor() {
    this.loadedSchemas = new Map();
    this.schemaVersions = new Map();
  }

  /**
   * Load all configuration schemas
   */
  async loadAllSchemas() {
    try {
      const schemas = await Promise.all([
        this.loadUISchema(),
        this.loadParameterSchema(),
        this.loadComponentSchema(),
        this.loadLayoutSchema(),
      ]);

      return {
        ui: schemas[0],
        parameters: schemas[1],
        components: schemas[2],
        layouts: schemas[3],
      };
    } catch (error) {
      console.error('Failed to load schemas:', error);
      throw new Error('Schema loading failed');
    }
  }

  /**
   * Load UI configuration schema
   */
  async loadUISchema() {
    if (this.loadedSchemas.has('ui')) {
      return this.loadedSchemas.get('ui');
    }

    try {
      // Try loading from API first
      const response = await fetch('/api/schemas/ui');
      if (response.ok) {
        const schema = await response.json();
        this.loadedSchemas.set('ui', schema);
        this.schemaVersions.set('ui', schema.version);
        return schema;
      }
    } catch (error) {
      console.warn('Could not load UI schema from API, using fallback:', error);
    }

    // Fallback to local configuration
    const fallbackSchema = {
      version: '1.0.0',
      description: 'ChordMaster GUI UI Configuration',
      components: {
        main_layout: {
          type: 'layout',
          name: 'main_layout',
          layout_type: 'sidebar_main',
          sidebar_width: 320,
        },
        parameter_controls: {
          type: 'accordion_group',
          categories: [
            {
              name: 'generation',
              label: 'Generation Parameters',
              default_expanded: true,
              controls: ['length', 'complexity', 'key', 'mode', 'randomness'],
            },
          ],
        },
        similarity_visualization: {
          type: 'visualization',
          visualization_type: 'network_graph',
          default_layout: 'force_directed',
        },
        results_grid: {
          type: 'data_grid',
          columns: [
            { key: 'filename', label: 'File Name', sortable: true },
            { key: 'similarity_score', label: 'Similarity', sortable: true },
            { key: 'key', label: 'Key', sortable: true },
            { key: 'mode', label: 'Mode', sortable: true },
          ],
        },
      },
      themes: {
        default: {
          primary_color: '#1976d2',
          secondary_color: '#dc004e',
          background_color: '#ffffff',
        },
        dark: {
          primary_color: '#90caf9',
          secondary_color: '#f48fb1',
          background_color: '#121212',
        },
      },
    };

    this.loadedSchemas.set('ui', fallbackSchema);
    this.schemaVersions.set('ui', fallbackSchema.version);
    return fallbackSchema;
  }

  /**
   * Load parameter schema
   */
  async loadParameterSchema() {
    if (this.loadedSchemas.has('parameters')) {
      return this.loadedSchemas.get('parameters');
    }

    try {
      const response = await fetch('/api/schemas/parameters');
      if (response.ok) {
        const schema = await response.json();
        this.loadedSchemas.set('parameters', schema);
        this.schemaVersions.set('parameters', schema.version);
        return schema;
      }
    } catch (error) {
      console.warn('Could not load parameter schema from API, using fallback:', error);
    }

    // Fallback parameter schema
    const fallbackSchema = {
      version: '1.0.0',
      parameters: [
        {
          name: 'length',
          type: 'number',
          label: 'Progression Length',
          validation: { type: 'integer', minimum: 4, maximum: 32, default: 8 },
          ui_config: { component: 'slider', min_label: 'Short', max_label: 'Long' },
        },
        {
          name: 'complexity',
          type: 'number',
          label: 'Complexity Level',
          validation: { type: 'integer', minimum: 1, maximum: 5, default: 3 },
          ui_config: { component: 'slider', marks: true },
        },
        {
          name: 'key',
          type: 'string',
          label: 'Key',
          validation: {
            type: 'enum',
            values: ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B'],
            default: 'C'
          },
          ui_config: { component: 'select' },
        },
        {
          name: 'mode',
          type: 'string',
          label: 'Musical Mode',
          validation: {
            type: 'enum',
            values: ['major', 'minor', 'dorian', 'phrygian', 'lydian', 'mixolydian', 'locrian'],
            default: 'major'
          },
          ui_config: { component: 'select' },
        },
        {
          name: 'randomness',
          type: 'number',
          label: 'Randomness Factor',
          validation: { type: 'float', minimum: 0.0, maximum: 1.0, default: 0.5 },
          ui_config: { component: 'slider', min_label: 'Structured', max_label: 'Creative' },
        },
      ],
      parameter_groups: {
        basic: {
          name: 'basic',
          label: 'Basic Parameters',
          parameters: ['length', 'complexity', 'key', 'mode', 'randomness'],
        },
      },
    };

    this.loadedSchemas.set('parameters', fallbackSchema);
    this.schemaVersions.set('parameters', fallbackSchema.version);
    return fallbackSchema;
  }

  /**
   * Load component schema
   */
  async loadComponentSchema() {
    if (this.loadedSchemas.has('components')) {
      return this.loadedSchemas.get('components');
    }

    const fallbackSchema = {
      version: '1.0.0',
      components: {
        slider: {
          type: 'input',
          config: {
            variant: 'continuous',
            show_value: true,
            value_label_position: 'top',
          },
        },
        select: {
          type: 'input',
          config: {
            variant: 'outlined',
            show_search: false,
          },
        },
        switch: {
          type: 'input',
          config: {
            variant: 'standard',
            color: 'primary',
          },
        },
        button: {
          type: 'action',
          config: {
            variant: 'contained',
            color: 'primary',
          },
        },
      },
    };

    this.loadedSchemas.set('components', fallbackSchema);
    this.schemaVersions.set('components', fallbackSchema.version);
    return fallbackSchema;
  }

  /**
   * Load layout schema
   */
  async loadLayoutSchema() {
    if (this.loadedSchemas.has('layouts')) {
      return this.loadedSchemas.get('layouts');
    }

    const fallbackSchema = {
      version: '1.0.0',
      layouts: {
        main: {
          type: 'sidebar_main',
          sidebar: [
            { component: 'file_upload', position: 'top' },
            { component: 'parameter_controls', position: 'middle' },
            { component: 'export_controls', position: 'bottom' },
          ],
          main: [
            { component: 'similarity_visualization', position: 'top' },
            { component: 'results_grid', position: 'bottom' },
          ],
        },
        mobile: {
          type: 'stacked',
          sections: [
            { component: 'file_upload', priority: 1 },
            { component: 'parameter_controls', priority: 2 },
            { component: 'similarity_visualization', priority: 3 },
            { component: 'results_grid', priority: 4 },
            { component: 'export_controls', priority: 5 },
          ],
        },
      },
    };

    this.loadedSchemas.set('layouts', fallbackSchema);
    this.schemaVersions.set('layouts', fallbackSchema.version);
    return fallbackSchema;
  }

  /**
   * Get specific schema
   */
  async getSchema(type) {
    const methodName = `load${type.charAt(0).toUpperCase() + type.slice(1)}Schema`;
    if (typeof this[methodName] === 'function') {
      return await this[methodName]();
    }
    throw new Error(`Unknown schema type: ${type}`);
  }

  /**
   * Validate schema version compatibility
   */
  validateSchemaCompatibility(schema, minVersion) {
    if (!schema.version) return false;

    const current = this.parseVersion(schema.version);
    const minimum = this.parseVersion(minVersion);

    return current.major >= minimum.major &&
           (current.major > minimum.major || current.minor >= minimum.minor);
  }

  /**
   * Parse version string
   */
  parseVersion(version) {
    const parts = version.split('.');
    return {
      major: parseInt(parts[0] || 0),
      minor: parseInt(parts[1] || 0),
      patch: parseInt(parts[2] || 0),
    };
  }

  /**
   * Check for schema updates
   */
  async checkForUpdates() {
    try {
      const response = await fetch('/api/schemas/versions');
      if (response.ok) {
        const serverVersions = await response.json();
        const updates = {};

        for (const [schemaType, serverVersion] of Object.entries(serverVersions)) {
          const currentVersion = this.schemaVersions.get(schemaType);
          if (currentVersion && serverVersion !== currentVersion) {
            updates[schemaType] = {
              current: currentVersion,
              server: serverVersion,
            };
          }
        }

        return updates;
      }
    } catch (error) {
      console.warn('Could not check for schema updates:', error);
    }

    return {};
  }

  /**
   * Get component configuration by name
   */
  getComponentConfig(componentName, schema = null) {
    const uiSchema = schema || this.loadedSchemas.get('ui');
    return uiSchema?.components?.[componentName];
  }

  /**
   * Get parameter configuration by name
   */
  getParameterConfig(parameterName, schema = null) {
    const paramSchema = schema || this.loadedSchemas.get('parameters');
    return paramSchema?.parameters?.find(p => p.name === parameterName);
  }

  /**
   * Get theme configuration
   */
  getThemeConfig(themeName = 'default', schema = null) {
    const uiSchema = schema || this.loadedSchemas.get('ui');
    return uiSchema?.themes?.[themeName] || uiSchema?.themes?.default;
  }

  /**
   * Create default configuration
   */
  createDefaultConfig() {
    return {
      ui: this.loadedSchemas.get('ui'),
      parameters: this.loadedSchemas.get('parameters'),
      components: this.loadedSchemas.get('components'),
      layouts: this.loadedSchemas.get('layouts'),
      metadata: {
        loaded_at: new Date().toISOString(),
        versions: Object.fromEntries(this.schemaVersions),
      },
    };
  }

  /**
   * Merge configurations
   */
  mergeConfigs(baseConfig, overrideConfig) {
    const merged = { ...baseConfig };

    // Deep merge objects
    for (const [key, value] of Object.entries(overrideConfig)) {
      if (value && typeof value === 'object' && !Array.isArray(value)) {
        merged[key] = { ...merged[key], ...value };
      } else {
        merged[key] = value;
      }
    }

    return merged;
  }

  /**
   * Clear loaded schemas (for testing or reset)
   */
  clearSchemas() {
    this.loadedSchemas.clear();
    this.schemaVersions.clear();
  }
}

// Export singleton instance
export const schemaLoader = new SchemaLoader();
export default schemaLoader;