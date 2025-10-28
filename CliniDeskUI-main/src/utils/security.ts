/**
 * Security Configuration for CliniDeskUI
 * 
 * This file contains security-related constants and utilities
 * to ensure HIPAA compliance and data protection.
 */

import CryptoJS from 'crypto-js';

// Encryption key - In production, this should come from environment variables
const ENCRYPTION_KEY = import.meta.env.VITE_ENCRYPTION_KEY || 'clinidesk-default-key-change-in-production';

// Content Security Policy
export const CSP_DIRECTIVES = {
  'default-src': ["'self'"],
  'script-src': ["'self'", "'unsafe-inline'", "'unsafe-eval'"], // Needed for Vite HMR in dev
  'style-src': ["'self'", "'unsafe-inline'"], // Needed for dynamic styles
  'img-src': ["'self'", 'data:', 'https:'],
  'font-src': ["'self'", 'data:'],
  'connect-src': ["'self'"],
  'frame-ancestors': ["'none'"],
  'base-uri': ["'self'"],
  'form-action': ["'self'"],
};

// Security Headers
export const SECURITY_HEADERS = {
  'X-Frame-Options': 'DENY',
  'X-Content-Type-Options': 'nosniff',
  'X-XSS-Protection': '1; mode=block',
  'Referrer-Policy': 'strict-origin-when-cross-origin',
  'Permissions-Policy': 'geolocation=(), microphone=(), camera=()',
};

// Input Sanitization Patterns
export const SANITIZATION_PATTERNS = {
  email: /^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$/,
  phone: /^\+?[\d\s\-\(\)]{10,}$/,
  alphanumeric: /^[a-zA-Z0-9\s\-_]+$/,
  noSpecialChars: /^[a-zA-Z0-9\s]+$/,
};

// Allowed file types for uploads (for future implementation)
export const ALLOWED_FILE_TYPES = {
  images: ['image/jpeg', 'image/png', 'image/gif', 'image/webp'],
  documents: ['application/pdf', 'text/plain'],
  medical: ['application/dicom', 'application/hl7-v2'],
};

// Maximum file sizes (in bytes)
export const MAX_FILE_SIZES = {
  image: 5 * 1024 * 1024, // 5MB
  document: 10 * 1024 * 1024, // 10MB
  medical: 50 * 1024 * 1024, // 50MB
};

/**
 * Sanitize user input to prevent XSS attacks
 */
export function sanitizeInput(input: string): string {
  if (!input) return '';
  
  return input
    .replace(/[<>]/g, '') // Remove angle brackets
    .replace(/javascript:/gi, '') // Remove javascript: protocol
    .replace(/on\w+\s*=/gi, '') // Remove event handlers
    .trim();
}

/**
 * Validate email format
 */
export function isValidEmail(email: string): boolean {
  return SANITIZATION_PATTERNS.email.test(email);
}

/**
 * Validate phone number format
 */
export function isValidPhone(phone: string): boolean {
  return SANITIZATION_PATTERNS.phone.test(phone);
}

/**
 * Sanitize HTML content (for displaying user-generated content)
 */
export function sanitizeHTML(html: string): string {
  const div = document.createElement('div');
  div.textContent = html;
  return div.innerHTML;
}

/**
 * Generate secure random string (for IDs, tokens, etc.)
 */
export function generateSecureId(length: number = 16): string {
  const array = new Uint8Array(length);
  crypto.getRandomValues(array);
  return Array.from(array, byte => byte.toString(16).padStart(2, '0')).join('');
}

/**
 * Rate limiting helper (in-memory for demo, use proper solution in production)
 */
class RateLimiter {
  private attempts: Map<string, { count: number; resetAt: number }> = new Map();

  check(identifier: string, maxAttempts: number = 5, windowMs: number = 60000): boolean {
    const now = Date.now();
    const record = this.attempts.get(identifier);

    if (!record || now > record.resetAt) {
      this.attempts.set(identifier, {
        count: 1,
        resetAt: now + windowMs,
      });
      return true;
    }

    if (record.count >= maxAttempts) {
      return false;
    }

    record.count++;
    return true;
  }

  reset(identifier: string): void {
    this.attempts.delete(identifier);
  }
}

export const rateLimiter = new RateLimiter();

/**
 * Session timeout configuration (in milliseconds)
 */
export const SESSION_CONFIG = {
  timeout: 30 * 60 * 1000, // 30 minutes
  warningTime: 5 * 60 * 1000, // 5 minutes before timeout
  checkInterval: 60 * 1000, // Check every minute
};

/**
 * Password strength validator
 */
export function validatePasswordStrength(password: string): {
  isStrong: boolean;
  errors: string[];
} {
  const errors: string[] = [];

  if (password.length < 12) {
    errors.push('Password must be at least 12 characters long');
  }
  if (!/[a-z]/.test(password)) {
    errors.push('Password must contain at least one lowercase letter');
  }
  if (!/[A-Z]/.test(password)) {
    errors.push('Password must contain at least one uppercase letter');
  }
  if (!/\d/.test(password)) {
    errors.push('Password must contain at least one number');
  }
  if (!/[!@#$%^&*()_+\-=\[\]{};':"\\|,.<>\/?]/.test(password)) {
    errors.push('Password must contain at least one special character');
  }

  return {
    isStrong: errors.length === 0,
    errors,
  };
}

/**
 * Encryption utilities for sensitive data
 */
export const encryption = {
  /**
   * Encrypt data using AES encryption
   */
  encrypt: (data: string): string => {
    try {
      return CryptoJS.AES.encrypt(data, ENCRYPTION_KEY).toString();
    } catch (error) {
      console.error('Encryption error:', error);
      throw new Error('Failed to encrypt data');
    }
  },

  /**
   * Decrypt data using AES encryption
   */
  decrypt: (encryptedData: string): string => {
    try {
      const bytes = CryptoJS.AES.decrypt(encryptedData, ENCRYPTION_KEY);
      return bytes.toString(CryptoJS.enc.Utf8);
    } catch (error) {
      console.error('Decryption error:', error);
      throw new Error('Failed to decrypt data');
    }
  },

  /**
   * Hash data using SHA-256 (one-way, for passwords, etc.)
   */
  hash: (data: string): string => {
    return CryptoJS.SHA256(data).toString();
  },

  /**
   * Generate a cryptographically secure random key
   */
  generateKey: (length: number = 32): string => {
    return CryptoJS.lib.WordArray.random(length).toString();
  },
};

/**
 * Secure local storage wrapper with encryption
 * Automatically encrypts sensitive data before storing
 */
export const secureStorage = {
  /**
   * Store data with optional encryption
   */
  set: (key: string, value: any, encrypt: boolean = false): void => {
    try {
      const serialized = JSON.stringify(value);
      const dataToStore = encrypt ? encryption.encrypt(serialized) : serialized;
      localStorage.setItem(key, dataToStore);
      
      // Store metadata about encryption
      if (encrypt) {
        localStorage.setItem(`${key}:encrypted`, 'true');
      }
    } catch (error) {
      console.error('Error saving to storage:', error);
    }
  },

  /**
   * Get data with automatic decryption if needed
   */
  get: (key: string): any => {
    try {
      const item = localStorage.getItem(key);
      if (!item) return null;

      const isEncrypted = localStorage.getItem(`${key}:encrypted`) === 'true';
      
      const decrypted = isEncrypted ? encryption.decrypt(item) : item;
      return JSON.parse(decrypted);
    } catch (error) {
      console.error('Error reading from storage:', error);
      return null;
    }
  },

  /**
   * Remove item and its metadata
   */
  remove: (key: string): void => {
    try {
      localStorage.removeItem(key);
      localStorage.removeItem(`${key}:encrypted`);
    } catch (error) {
      console.error('Error removing from storage:', error);
    }
  },

  /**
   * Clear all storage
   */
  clear: (): void => {
    try {
      localStorage.clear();
    } catch (error) {
      console.error('Error clearing storage:', error);
    }
  },

  /**
   * Store sensitive PHI data (always encrypted)
   */
  setPHI: (key: string, value: any): void => {
    secureStorage.set(key, value, true);
  },

  /**
   * Get sensitive PHI data
   */
  getPHI: (key: string): any => {
    return secureStorage.get(key);
  },
};

/**
 * HIPAA Compliance Utilities
 */
export const hipaaCompliance = {
  /**
   * Check if a field contains PHI (Protected Health Information)
   */
  isPHI: (fieldName: string): boolean => {
    const phiFields = [
      'ssn', 'social', 'medicaid', 'medicare',
      'dob', 'dateOfBirth', 'birthdate',
      'medicalRecord', 'mrn',
      'diagnosis', 'condition',
      'medication', 'prescription',
      'insurance', 'policy',
    ];
    return phiFields.some(field => 
      fieldName.toLowerCase().includes(field.toLowerCase())
    );
  },

  /**
   * Mask sensitive data for display
   */
  maskPHI: (value: string, type: 'ssn' | 'card' | 'phone' | 'email' = 'card'): string => {
    if (!value) return '';

    switch (type) {
      case 'ssn':
        return `***-**-${value.slice(-4)}`;
      case 'card':
        return `****-****-****-${value.slice(-4)}`;
      case 'phone':
        return `(***) ***-${value.slice(-4)}`;
      case 'email':
        const [username, domain] = value.split('@');
        return `${username.charAt(0)}***@${domain}`;
      default:
        return `***${value.slice(-4)}`;
    }
  },

  /**
   * Audit log entry (for production, send to secure logging service)
   */
  logAccess: (action: string, resource: string, userId: string): void => {
    const logEntry = {
      timestamp: new Date().toISOString(),
      action,
      resource,
      userId,
      ipAddress: 'client-side', // In production, get from server
    };
    
    // In production, send to secure audit logging service
    if (process.env.NODE_ENV === 'development') {
      console.log('AUDIT:', logEntry);
    }
  },
};

export default {
  CSP_DIRECTIVES,
  SECURITY_HEADERS,
  SANITIZATION_PATTERNS,
  ALLOWED_FILE_TYPES,
  MAX_FILE_SIZES,
  sanitizeInput,
  isValidEmail,
  isValidPhone,
  sanitizeHTML,
  generateSecureId,
  rateLimiter,
  SESSION_CONFIG,
  validatePasswordStrength,
  encryption,
  secureStorage,
  hipaaCompliance,
};
