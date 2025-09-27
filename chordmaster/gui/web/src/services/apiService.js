import axios from 'axios';

// Create axios instance with default config
const apiClient = axios.create({
  baseURL: process.env.REACT_APP_API_BASE_URL || 'http://localhost:8000/api',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor for logging
apiClient.interceptors.request.use(
  (config) => {
    console.log('API Request:', config.method?.toUpperCase(), config.url);
    return config;
  },
  (error) => {
    console.error('API Request Error:', error);
    return Promise.reject(error);
  }
);

// Response interceptor for logging
apiClient.interceptors.response.use(
  (response) => {
    console.log('API Response:', response.status, response.config.url);
    return response;
  },
  (error) => {
    console.error('API Response Error:', error.response?.status, error.config?.url, error.message);
    return Promise.reject(error);
  }
);

export const apiService = {
  // Upload MIDI file
  async uploadMidiFile(file) {
    try {
      const formData = new FormData();
      formData.append('file', file);

      const response = await apiClient.post('/upload', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
        timeout: 60000, // Longer timeout for file uploads
      });

      return {
        id: response.data.id,
        name: file.name,
        size: file.size,
        uploadDate: new Date().toISOString(),
        ...response.data,
      };
    } catch (error) {
      console.error('Failed to upload MIDI file:', error);
      throw new Error(`Upload failed: ${error.response?.data?.message || error.message}`);
    }
  },

  // Search for similar progressions
  async searchSimilarProgressions(fileId, parameters) {
    try {
      const response = await apiClient.post('/search', {
        file_id: fileId,
        parameters: parameters,
      });

      return response.data.results.map((result, index) => ({
        id: result.id || `result_${index}`,
        name: result.name || `Similar Progression ${index + 1}`,
        similarity_score: result.similarity_score || result.score || 0,
        description: result.description || 'Chord progression match',
        duration: result.duration || 0,
        chord_count: result.chord_count || 0,
        key: result.key || 'C',
        source: result.source || 'database',
        ...result,
      }));
    } catch (error) {
      console.error('Failed to search similar progressions:', error);
      throw new Error(`Search failed: ${error.response?.data?.message || error.message}`);
    }
  },

  // Export results
  async exportResults(selectedIds, format) {
    try {
      const response = await apiClient.post('/export', {
        result_ids: selectedIds,
        format: format,
      }, {
        responseType: 'blob',
        timeout: 120000, // Longer timeout for exports
      });

      // Create download link
      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement('a');
      link.href = url;

      const timestamp = new Date().toISOString().slice(0, 19).replace(/:/g, '-');
      link.setAttribute('download', `chordmaster_export_${timestamp}.${format}`);

      document.body.appendChild(link);
      link.click();
      link.remove();
      window.URL.revokeObjectURL(url);

      return { success: true };
    } catch (error) {
      console.error('Failed to export results:', error);
      throw new Error(`Export failed: ${error.response?.data?.message || error.message}`);
    }
  },

  // Get system health/status
  async getHealthStatus() {
    try {
      const response = await apiClient.get('/health');
      return response.data;
    } catch (error) {
      console.error('Failed to get health status:', error);
      return { status: 'unhealthy', error: error.message };
    }
  },

  // Get available parameters schema
  async getParametersSchema() {
    try {
      const response = await apiClient.get('/parameters/schema');
      return response.data;
    } catch (error) {
      console.error('Failed to get parameters schema:', error);
      // Return default schema if API fails
      return {
        parameters: [
          {
            name: 'similarity_threshold',
            type: 'slider',
            label: 'Similarity Threshold',
            description: 'Minimum similarity score (0.0 to 1.0)',
            validation: { min: 0, max: 1, step: 0.1, default: 0.5 }
          }
        ]
      };
    }
  }
};