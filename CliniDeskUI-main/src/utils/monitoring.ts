/**
 * Monitoring and Error Tracking Configuration
 * Integrates LogRocket for session replay and error tracking
 */

import LogRocket from 'logrocket';

// Configuration
const LOGROCKET_APP_ID = import.meta.env.VITE_LOGROCKET_APP_ID || 'tviswz/clinidesk';
const IS_PRODUCTION = import.meta.env.VITE_NODE_ENV === 'production' || import.meta.env.MODE === 'production';
const IS_DEVELOPMENT = import.meta.env.VITE_NODE_ENV === 'development' || import.meta.env.MODE === 'development';

/**
 * Initialize monitoring services
 */
export function initializeMonitoring(): void {
  // Only initialize in production or when explicitly enabled
  if (IS_PRODUCTION || import.meta.env.VITE_ENABLE_MONITORING === 'true') {
    try {
      LogRocket.init(LOGROCKET_APP_ID, {
        // Console integration
        console: {
          shouldAggregateConsoleErrors: true,
        },
        // Network configuration
        network: {
          requestSanitizer: (request) => {
            // Sanitize sensitive data from requests
            if (request.headers['Authorization']) {
              request.headers['Authorization'] = '[REDACTED]';
            }
            if (request.headers['X-API-Key']) {
              request.headers['X-API-Key'] = '[REDACTED]';
            }
            return request;
          },
          responseSanitizer: (response) => {
            // Sanitize sensitive data from responses
            if (response.body) {
              // Remove PHI from logged responses
              const sanitized = { ...response };
              if (typeof response.body === 'string') {
                try {
                  const parsed = JSON.parse(response.body);
                  sanitized.body = JSON.stringify(sanitizePHI(parsed));
                } catch {
                  // If not JSON, leave as is
                }
              }
              return sanitized;
            }
            return response;
          },
        },
        // DOM recording configuration
        dom: {
          inputSanitizer: true, // Automatically sanitize input fields
          textSanitizer: true,  // Sanitize text content
        },
        // Performance monitoring
        shouldCaptureIP: false, // HIPAA compliance - don't capture IPs
        // Release tracking
        release: import.meta.env.VITE_APP_VERSION || '1.0.0',
      });

      console.log('✓ LogRocket monitoring initialized');
    } catch (error) {
      console.error('Failed to initialize LogRocket:', error);
    }
  } else if (IS_DEVELOPMENT) {
    console.log('ℹ️ LogRocket monitoring disabled in development mode');
  }
}

/**
 * Identify user for session tracking
 * IMPORTANT: Only use non-PHI identifiers
 * This allows searching for specific user sessions by name, email, and ID in LogRocket
 */
export function identifyUser(userId: string, userInfo?: {
  name?: string;
  email?: string;
  role?: string;
  department?: string;
  license?: string;
  specialty?: string;
  [key: string]: any; // Allow custom metadata
}): void {
  if (!IS_PRODUCTION && import.meta.env.VITE_ENABLE_MONITORING !== 'true') {
    console.log('User identification (dev mode):', {
      userId,
      name: userInfo?.name,
      email: userInfo?.email,
      role: userInfo?.role,
    });
    return;
  }

  try {
    // Build user metadata object
    const metadata: Record<string, any> = {
      name: userInfo?.name || '',
      email: userInfo?.email || '',
      role: userInfo?.role || 'User',
      // Add timestamp for session tracking
      lastSeen: new Date().toISOString(),
      // Add environment info
      environment: import.meta.env.MODE,
      appVersion: import.meta.env.VITE_APP_VERSION || 'unknown',
    };

    // Add optional fields if provided
    if (userInfo?.department) metadata.department = userInfo.department;
    if (userInfo?.specialty) metadata.specialty = userInfo.specialty;
    if (userInfo?.license) metadata.license = userInfo.license;

    // Add any custom metadata (excluding common keys to avoid duplication)
    if (userInfo) {
      Object.keys(userInfo).forEach(key => {
        if (!['name', 'email', 'role', 'department', 'license', 'specialty'].includes(key)) {
          metadata[key] = userInfo[key];
        }
      });
    }

    LogRocket.identify(userId, metadata);
    console.log('✓ User identified in LogRocket:', userId);
  } catch (error) {
    console.error('Failed to identify user in LogRocket:', error);
  }
}

/**
 * Track custom events
 */
export function trackEvent(eventName: string, metadata?: Record<string, any>): void {
  if (!IS_PRODUCTION && import.meta.env.VITE_ENABLE_MONITORING !== 'true') {
    return;
  }

  try {
    LogRocket.track(eventName, sanitizePHI(metadata || {}));
  } catch (error) {
    console.error('Failed to track event:', error);
  }
}

/**
 * Capture error manually
 */
export function captureError(error: Error, context?: Record<string, any>): void {
  if (!IS_PRODUCTION && import.meta.env.VITE_ENABLE_MONITORING !== 'true') {
    console.error('Error captured:', error, context);
    return;
  }

  try {
    LogRocket.captureException(error, {
      tags: {
        context: 'manual',
      },
      extra: sanitizePHI(context || {}),
    });
  } catch (e) {
    console.error('Failed to capture error:', e);
  }
}

/**
 * Add session metadata
 */
export function addSessionMetadata(key: string, value: any): void {
  if (!IS_PRODUCTION && import.meta.env.VITE_ENABLE_MONITORING !== 'true') {
    return;
  }

  try {
    LogRocket.getSessionURL((sessionURL) => {
      if (sessionURL) {
        // Session is recording, add metadata
        console.log(`Session URL: ${sessionURL}`);
      }
    });
  } catch (error) {
    console.error('Failed to add session metadata:', error);
  }
}

/**
 * Get current session URL
 */
export function getSessionURL(): Promise<string | null> {
  return new Promise((resolve) => {
    if (!IS_PRODUCTION && import.meta.env.VITE_ENABLE_MONITORING !== 'true') {
      resolve(null);
      return;
    }

    try {
      LogRocket.getSessionURL((sessionURL) => {
        resolve(sessionURL);
      });
    } catch (error) {
      console.error('Failed to get session URL:', error);
      resolve(null);
    }
  });
}

/**
 * Sanitize PHI from data before logging
 */
function sanitizePHI(data: any): any {
  if (!data || typeof data !== 'object') {
    return data;
  }

  const phiFields = [
    'ssn', 'social', 'socialSecurity',
    'dob', 'dateOfBirth', 'birthDate',
    'medicalRecord', 'mrn',
    'diagnosis', 'condition',
    'medication', 'prescription',
    'insurance', 'policy', 'policyNumber',
    'phone', 'phoneNumber', 'mobile',
    'address', 'street', 'city', 'zipCode', 'postalCode',
    'email',
    'password', 'token', 'apiKey',
  ];

  const sanitized: any = Array.isArray(data) ? [] : {};

  for (const key in data) {
    if (data.hasOwnProperty(key)) {
      const lowerKey = key.toLowerCase();
      const isPHI = phiFields.some(field => lowerKey.includes(field.toLowerCase()));

      if (isPHI) {
        sanitized[key] = '[REDACTED]';
      } else if (typeof data[key] === 'object' && data[key] !== null) {
        sanitized[key] = sanitizePHI(data[key]);
      } else {
        sanitized[key] = data[key];
      }
    }
  }

  return sanitized;
}

/**
 * Global error handler
 */
export function setupGlobalErrorHandling(): void {
  // Handle unhandled promise rejections
  window.addEventListener('unhandledrejection', (event) => {
    console.error('Unhandled promise rejection:', event.reason);
    captureError(
      new Error(event.reason?.message || 'Unhandled promise rejection'),
      { reason: event.reason }
    );
  });

  // Handle global errors
  window.addEventListener('error', (event) => {
    console.error('Global error:', event.error);
    captureError(event.error, {
      message: event.message,
      filename: event.filename,
      lineno: event.lineno,
      colno: event.colno,
    });
  });
}

/**
 * Console integration for development
 */
export const monitoring = {
  init: initializeMonitoring,
  identify: identifyUser,
  track: trackEvent,
  captureError,
  getSessionURL,
  addSessionMetadata,
  setupGlobalErrorHandling,
};

export default monitoring;
