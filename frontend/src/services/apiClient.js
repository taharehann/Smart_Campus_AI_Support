/**
 * Central HTTP client for CampusAI frontend.
 * Adds authentication header (X-User-Id), parses standard error envelopes, and handles network states.
 */

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api';

export class ApiError extends Error {
  constructor(message, status, code = 'API_ERROR', details = []) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
    this.code = code;
    this.details = details;
  }
}

/**
 * Perform an authenticated API request to the backend.
 * 
 * @param {string} endpoint - API path (e.g., '/health', '/users')
 * @param {Object} options - Request options
 * @param {string} [options.method='GET'] - HTTP method
 * @param {Object} [options.body] - Request body object
 * @param {string} [options.userId='u_ali'] - Simulated demo user ID for X-User-Id header
 * @returns {Promise<any>} Response JSON data
 */
export async function apiRequest(endpoint, { method = 'GET', body, userId = 'u_ali' } = {}) {
  const url = `${API_BASE_URL}${endpoint.startsWith('/') ? endpoint : `/${endpoint}`}`;

  const headers = {
    'Content-Type': 'application/json',
    'X-User-Id': userId,
  };

  const config = {
    method,
    headers,
  };

  if (body && (method === 'POST' || method === 'PUT' || method === 'PATCH')) {
    config.body = JSON.stringify(body);
  }

  try {
    const response = await fetch(url, config);
    const data = await response.json().catch(() => null);

    if (!response.ok) {
      const errInfo = data?.error || {};
      throw new ApiError(
        errInfo.message || `Request failed with status ${response.status}`,
        response.status,
        errInfo.code || 'HTTP_ERROR',
        errInfo.details || []
      );
    }

    return data;
  } catch (err) {
    if (err instanceof ApiError) {
      throw err;
    }
    throw new ApiError(
      err.message || 'Network connection to backend server failed',
      0,
      'NETWORK_ERROR'
    );
  }
}

/**
 * Fetch health status of backend API.
 */
export async function checkApiHealth() {
  return apiRequest('/health');
}

