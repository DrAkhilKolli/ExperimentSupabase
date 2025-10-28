/**
 * Secure API Client
 * 
 * Axios-based HTTP client with automatic JWT token injection,
 * token refresh, and PHI protection.
 * 
 * @module services/api
 */

import axios, { AxiosInstance, AxiosRequestConfig, AxiosResponse, AxiosError } from 'axios';
import keycloakService from './keycloak.service';
import { hipaaCompliance } from '../utils/security';
import { captureError } from '../utils/monitoring';

/**
 * API Error response interface
 */
export interface ApiError {
  message: string;
  status?: number;
  code?: string;
  details?: any;
}

/**
 * API response wrapper
 */
export interface ApiResponse<T = any> {
  data: T;
  status: number;
  message?: string;
}

/**
 * Request interceptor configuration
 */
interface RequestInterceptorConfig extends AxiosRequestConfig {
  _retry?: boolean;
}

/**
 * Secure API Client class
 */
class ApiClient {
  private axiosInstance: AxiosInstance;
  private isRefreshing = false;
  private failedQueue: Array<{
    resolve: (value?: any) => void;
    reject: (reason?: any) => void;
  }> = [];

  constructor(baseURL: string) {
    this.axiosInstance = axios.create({
      baseURL,
      timeout: 30000, // 30 seconds
      headers: {
        'Content-Type': 'application/json',
      },
    });

    this.setupInterceptors();
  }

  /**
   * Setup request and response interceptors
   */
  private setupInterceptors(): void {
    // Request interceptor - Add JWT token
    this.axiosInstance.interceptors.request.use(
      async (config) => {
        // Add JWT token to request
        const token = keycloakService.getToken();
        if (token) {
          config.headers.Authorization = `Bearer ${token}`;
        }

        // Log API access for HIPAA compliance
        const userId = keycloakService.getTokenPayload()?.sub || 'anonymous';
        const method = config.method?.toUpperCase() || 'GET';
        const resource = config.url || 'unknown';
        hipaaCompliance.logAccess(method, resource, userId);

        return config;
      },
      (error) => {
        console.error('Request interceptor error:', error);
        return Promise.reject(error);
      }
    );

    // Response interceptor - Handle token refresh and errors
    this.axiosInstance.interceptors.response.use(
      (response) => {
        // Successful response
        return response;
      },
      async (error: AxiosError) => {
        const originalRequest = error.config as RequestInterceptorConfig;

        // Handle 401 Unauthorized - Token expired
        if (error.response?.status === 401 && originalRequest && !originalRequest._retry) {
          if (this.isRefreshing) {
            // Queue requests while refreshing token
            return new Promise((resolve, reject) => {
              this.failedQueue.push({ resolve, reject });
            })
              .then((token) => {
                originalRequest.headers!.Authorization = `Bearer ${token}`;
                return this.axiosInstance(originalRequest);
              })
              .catch((err) => {
                return Promise.reject(err);
              });
          }

          originalRequest._retry = true;
          this.isRefreshing = true;

          try {
            // Attempt to refresh token
            await keycloakService.refreshToken();
            const newToken = keycloakService.getToken();

            if (newToken) {
              // Process queued requests with new token
              this.processQueue(null, newToken);

              // Retry original request with new token
              originalRequest.headers!.Authorization = `Bearer ${newToken}`;
              return this.axiosInstance(originalRequest);
            } else {
              throw new Error('Token refresh failed');
            }
          } catch (refreshError) {
            // Token refresh failed, process queue with error
            this.processQueue(refreshError, null);

            // Redirect to login
            await keycloakService.logout();
            return Promise.reject(refreshError);
          } finally {
            this.isRefreshing = false;
          }
        }

        // Handle other errors
        return Promise.reject(this.handleError(error));
      }
    );
  }

  /**
   * Process queued requests after token refresh
   */
  private processQueue(error: any, token: string | null = null): void {
    this.failedQueue.forEach((promise) => {
      if (error) {
        promise.reject(error);
      } else {
        promise.resolve(token);
      }
    });

    this.failedQueue = [];
  }

  /**
   * Handle and format API errors
   */
  private handleError(error: AxiosError): ApiError {
    const apiError: ApiError = {
      message: 'An unexpected error occurred',
      status: error.response?.status,
    };

    if (error.response) {
      // Server responded with error status
      apiError.message = (error.response.data as any)?.message || error.message;
      apiError.status = error.response.status;
      apiError.code = (error.response.data as any)?.code;
      apiError.details = error.response.data;
    } else if (error.request) {
      // Request made but no response
      apiError.message = 'No response from server. Please check your connection.';
    } else {
      // Error setting up request
      apiError.message = error.message;
    }

    // Mask PHI in error message before logging
    const maskedMessage = hipaaCompliance.maskPHI(apiError.message);
    console.error('API Error:', maskedMessage, apiError.status);

    // Capture error for monitoring (PHI automatically sanitized)
    captureError(error, {
      context: 'API Request',
      status: apiError.status,
      url: error.config?.url,
    });

    return apiError;
  }

  /**
   * GET request
   */
  public async get<T = any>(url: string, config?: AxiosRequestConfig): Promise<ApiResponse<T>> {
    try {
      const response: AxiosResponse<T> = await this.axiosInstance.get(url, config);
      return {
        data: response.data,
        status: response.status,
      };
    } catch (error) {
      throw error;
    }
  }

  /**
   * POST request
   */
  public async post<T = any>(
    url: string,
    data?: any,
    config?: AxiosRequestConfig
  ): Promise<ApiResponse<T>> {
    try {
      const response: AxiosResponse<T> = await this.axiosInstance.post(url, data, config);
      return {
        data: response.data,
        status: response.status,
      };
    } catch (error) {
      throw error;
    }
  }

  /**
   * PUT request
   */
  public async put<T = any>(
    url: string,
    data?: any,
    config?: AxiosRequestConfig
  ): Promise<ApiResponse<T>> {
    try {
      const response: AxiosResponse<T> = await this.axiosInstance.put(url, data, config);
      return {
        data: response.data,
        status: response.status,
      };
    } catch (error) {
      throw error;
    }
  }

  /**
   * PATCH request
   */
  public async patch<T = any>(
    url: string,
    data?: any,
    config?: AxiosRequestConfig
  ): Promise<ApiResponse<T>> {
    try {
      const response: AxiosResponse<T> = await this.axiosInstance.patch(url, data, config);
      return {
        data: response.data,
        status: response.status,
      };
    } catch (error) {
      throw error;
    }
  }

  /**
   * DELETE request
   */
  public async delete<T = any>(url: string, config?: AxiosRequestConfig): Promise<ApiResponse<T>> {
    try {
      const response: AxiosResponse<T> = await this.axiosInstance.delete(url, config);
      return {
        data: response.data,
        status: response.status,
      };
    } catch (error) {
      throw error;
    }
  }

  /**
   * Get axios instance for advanced usage
   */
  public getInstance(): AxiosInstance {
    return this.axiosInstance;
  }
}

// Create API client instances for different services
export const fhirApiClient = new ApiClient(
  import.meta.env.VITE_FHIR_API_URL || 'https://api.docsteth.com/fhir'
);

export const mcpApiClient = new ApiClient(
  import.meta.env.VITE_MCP_API_URL || 'https://api.docsteth.com/mcp'
);

export const aiApiClient = new ApiClient(
  import.meta.env.VITE_AI_API_URL || 'https://api.docsteth.com/ai'
);

// Export base client for custom endpoints
export { ApiClient };
export default fhirApiClient;
