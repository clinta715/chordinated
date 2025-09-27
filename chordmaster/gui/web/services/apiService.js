/**
 * API Service for ChordMaster GUI
 * Handles all backend API communication
 */

const API_BASE_URL = process.env.REACT_APP_API_BASE_URL || 'http://localhost:8000/api';

class ApiService {
  constructor() {
    this.baseURL = API_BASE_URL;
    this.defaultHeaders = {
      'Content-Type': 'application/json',
    };
  }

  /**
   * Make HTTP request with error handling
   */
  async makeRequest(url, options = {}) {
    const config = {
      headers: {
        ...this.defaultHeaders,
        ...options.headers,
      },
      ...options,
    };

    // Add auth token if available
    const token = localStorage.getItem('chordmaster_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }

    try {
      const response = await fetch(`${this.baseURL}${url}`, config);

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(errorData.message || `HTTP error! status: ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.error('API request failed:', error);
      throw error;
    }
  }

  /**
   * Upload MIDI file for analysis
   */
  async uploadMidiFile(file, onProgress = null) {
    const formData = new FormData();
    formData.append('file', file);

    const xhr = new XMLHttpRequest();

    return new Promise((resolve, reject) => {
      xhr.upload.addEventListener('progress', (e) => {
        if (e.lengthComputable && onProgress) {
          const percentComplete = (e.loaded / e.total) * 100;
          onProgress(percentComplete);
        }
      });

      xhr.addEventListener('load', () => {
        if (xhr.status >= 200 && xhr.status < 300) {
          try {
            const response = JSON.parse(xhr.responseText);
            resolve(response);
          } catch (error) {
            reject(new Error('Invalid JSON response'));
          }
        } else {
          try {
            const error = JSON.parse(xhr.responseText);
            reject(new Error(error.message || 'Upload failed'));
          } catch {
            reject(new Error(`Upload failed with status ${xhr.status}`));
          }
        }
      });

      xhr.addEventListener('error', () => {
        reject(new Error('Network error during upload'));
      });

      xhr.addEventListener('abort', () => {
        reject(new Error('Upload cancelled'));
      });

      xhr.open('POST', `${this.baseURL}/upload`);
      xhr.send(formData);
    });
  }

  /**
   * Search for similar chord progressions
   */
  async searchSimilarProgressions(queryFileId, parameters = {}, onProgress = null) {
    const requestData = {
      query_file_id: queryFileId,
      parameters: parameters,
      limit: 50,
      threshold: parameters.similarity_threshold || 0.3,
    };

    return this.makeRequest('/search', {
      method: 'POST',
      body: JSON.stringify(requestData),
    });
  }

  /**
   * Get similarity analysis between multiple files
   */
  async analyzeSimilarity(fileIds, parameters = {}) {
    const requestData = {
      file_ids: fileIds,
      parameters: parameters,
    };

    return this.makeRequest('/analyze-similarity', {
      method: 'POST',
      body: JSON.stringify(requestData),
    });
  }

  /**
   * Generate new chord progression
   */
  async generateProgression(parameters) {
    return this.makeRequest('/generate', {
      method: 'POST',
      body: JSON.stringify(parameters),
    });
  }

  /**
   * Get file information
   */
  async getFileInfo(fileId) {
    return this.makeRequest(`/files/${fileId}`);
  }

  /**
   * Delete uploaded file
   */
  async deleteFile(fileId) {
    return this.makeRequest(`/files/${fileId}`, {
      method: 'DELETE',
    });
  }

  /**
   * Get vector database status
   */
  async getDatabaseStatus() {
    return this.makeRequest('/database/status');
  }

  /**
   * Export results in specified format
   */
  async exportResults(resultIds, format, options = {}) {
    const requestData = {
      result_ids: resultIds,
      format: format,
      options: options,
    };

    const response = await this.makeRequest('/export', {
      method: 'POST',
      body: JSON.stringify(requestData),
    });

    // For binary formats like MIDI or PDF, return the blob
    if (['midi', 'pdf', 'zip'].includes(format)) {
      const blob = new Blob([response.data], {
        type: this.getMimeType(format)
      });
      return blob;
    }

    return response;
  }

  /**
   * Get export formats and options
   */
  async getExportOptions() {
    return this.makeRequest('/export/options');
  }

  /**
   * Get system configuration and capabilities
   */
  async getSystemConfig() {
    return this.makeRequest('/system/config');
  }

  /**
   * Get available MIDI devices
   */
  async getMidiDevices() {
    return this.makeRequest('/midi/devices');
  }

  /**
   * Send MIDI data to device
   */
  async sendMidiData(deviceId, midiData) {
    return this.makeRequest(`/midi/devices/${deviceId}/send`, {
      method: 'POST',
      body: JSON.stringify({ data: midiData }),
    });
  }

  /**
   * Get parameter validation rules
   */
  async getParameterSchema() {
    return this.makeRequest('/parameters/schema');
  }

  /**
   * Validate parameter values
   */
  async validateParameters(parameters) {
    return this.makeRequest('/parameters/validate', {
      method: 'POST',
      body: JSON.stringify(parameters),
    });
  }

  /**
   * Save parameter preset
   */
  async saveParameterPreset(name, parameters) {
    return this.makeRequest('/presets', {
      method: 'POST',
      body: JSON.stringify({ name, parameters }),
    });
  }

  /**
   * Load parameter preset
   */
  async loadParameterPreset(presetId) {
    return this.makeRequest(`/presets/${presetId}`);
  }

  /**
   * Get all parameter presets
   */
  async getParameterPresets() {
    return this.makeRequest('/presets');
  }

  /**
   * Delete parameter preset
   */
  async deleteParameterPreset(presetId) {
    return this.makeRequest(`/presets/${presetId}`, {
      method: 'DELETE',
    });
  }

  /**
   * Get user preferences
   */
  async getUserPreferences() {
    return this.makeRequest('/user/preferences');
  }

  /**
   * Save user preferences
   */
  async saveUserPreferences(preferences) {
    return this.makeRequest('/user/preferences', {
      method: 'POST',
      body: JSON.stringify(preferences),
    });
  }

  /**
   * Get application statistics
   */
  async getStatistics() {
    return this.makeRequest('/statistics');
  }

  /**
   * Health check
   */
  async healthCheck() {
    try {
      return await this.makeRequest('/health');
    } catch (error) {
      return { status: 'error', message: error.message };
    }
  }

  /**
   * Get MIME type for export format
   */
  getMimeType(format) {
    const mimeTypes = {
      midi: 'audio/midi',
      pdf: 'application/pdf',
      csv: 'text/csv',
      json: 'application/json',
      xml: 'application/xml',
      zip: 'application/zip',
      png: 'image/png',
      svg: 'image/svg+xml',
    };
    return mimeTypes[format] || 'application/octet-stream';
  }

  /**
   * Download file from blob
   */
  downloadBlob(blob, filename) {
    const url = window.URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = filename;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    window.URL.revokeObjectURL(url);
  }

  /**
   * Batch process multiple files
   */
  async batchProcess(files, operation, parameters = {}, onProgress = null) {
    const results = [];
    let completed = 0;

    for (const file of files) {
      try {
        let result;
        switch (operation) {
          case 'upload':
            result = await this.uploadMidiFile(file, onProgress);
            break;
          case 'analyze':
            result = await this.analyzeSimilarity([file.id], parameters);
            break;
          case 'generate':
            result = await this.generateProgression({ ...parameters, seed_file: file.id });
            break;
          default:
            throw new Error(`Unknown operation: ${operation}`);
        }

        results.push({ file: file.name, success: true, result });
      } catch (error) {
        results.push({ file: file.name, success: false, error: error.message });
      }

      completed++;
      if (onProgress) {
        onProgress((completed / files.length) * 100);
      }
    }

    return results;
  }
}

// Export singleton instance
export const apiService = new ApiService();
export default apiService;