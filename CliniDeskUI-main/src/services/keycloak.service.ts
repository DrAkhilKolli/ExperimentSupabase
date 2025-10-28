/**
 * Keycloak Authentication Service
 * 
 * Manages OIDC authentication flow with Keycloak server.
 * Handles token management, refresh, and user profile.
 * 
 * @module services/keycloak
 */

import Keycloak, { KeycloakConfig, KeycloakInitOptions, KeycloakProfile } from 'keycloak-js';
import { jwtDecode } from 'jwt-decode';

/**
 * JWT Token payload interface
 */
interface TokenPayload {
  exp: number;
  iat: number;
  sub: string;
  email?: string;
  preferred_username?: string;
  given_name?: string;
  family_name?: string;
  realm_access?: {
    roles: string[];
  };
  resource_access?: {
    [key: string]: {
      roles: string[];
    };
  };
}

/**
 * User information from Keycloak token and profile
 */
export interface KeycloakUser {
  id: string;
  username: string;
  email?: string;
  firstName?: string;
  lastName?: string;
  fullName?: string;
  roles: string[];
  clientRoles: string[];
}

/**
 * Keycloak authentication service class
 */
class KeycloakService {
  private keycloak: Keycloak | null = null;
  private refreshInterval: NodeJS.Timeout | null = null;
  private readonly TOKEN_REFRESH_INTERVAL = 60000; // Check every 60 seconds
  private readonly TOKEN_MIN_VALIDITY = 70; // Refresh if token expires in less than 70 seconds

  /**
   * Initialize Keycloak instance with configuration
   */
  public async init(): Promise<boolean> {
    const config: KeycloakConfig = {
      url: import.meta.env.VITE_KEYCLOAK_URL || 'https://devsecure.docsteth.com/',
      realm: import.meta.env.VITE_KEYCLOAK_REALM || 'DocSteth',
      clientId: import.meta.env.VITE_KEYCLOAK_CLIENT_ID || 'CD',
    };

    const initOptions: KeycloakInitOptions = {
      onLoad: 'login-required', // Require login immediately
      checkLoginIframe: false, // Disable iframe to avoid CORS issues in development
      pkceMethod: 'S256', // Use PKCE for enhanced security
      redirectUri: window.location.origin + window.location.pathname,
    };

    try {
      this.keycloak = new Keycloak(config);
      
      const authenticated = await this.keycloak.init(initOptions);
      
      if (authenticated) {
        console.log('✅ Keycloak authentication successful');
        this.startTokenRefresh();
        this.setupTokenExpiredHandler();
      } else {
        console.log('ℹ️ User not authenticated');
      }
      
      return authenticated;
    } catch (error) {
      console.error('❌ Keycloak initialization failed:', error);
      throw error;
    }
  }

  /**
   * Login user through Keycloak
   */
  public async login(): Promise<void> {
    if (!this.keycloak) {
      throw new Error('Keycloak not initialized');
    }

    try {
      await this.keycloak.login({
        redirectUri: window.location.href,
      });
    } catch (error) {
      console.error('❌ Login failed:', error);
      throw error;
    }
  }

  /**
   * Logout user from Keycloak
   */
  public async logout(): Promise<void> {
    if (!this.keycloak) {
      throw new Error('Keycloak not initialized');
    }

    this.stopTokenRefresh();

    try {
      await this.keycloak.logout({
        redirectUri: window.location.origin,
      });
    } catch (error) {
      console.error('❌ Logout failed:', error);
      throw error;
    }
  }

  /**
   * Check if user is authenticated
   */
  public isAuthenticated(): boolean {
    return this.keycloak?.authenticated ?? false;
  }

  /**
   * Get access token
   */
  public getToken(): string | undefined {
    return this.keycloak?.token;
  }

  /**
   * Get refresh token
   */
  public getRefreshToken(): string | undefined {
    return this.keycloak?.refreshToken;
  }

  /**
   * Get ID token
   */
  public getIdToken(): string | undefined {
    return this.keycloak?.idToken;
  }

  /**
   * Get decoded token payload
   */
  public getTokenPayload(): TokenPayload | null {
    const token = this.getToken();
    if (!token) return null;

    try {
      return jwtDecode<TokenPayload>(token);
    } catch (error) {
      console.error('Failed to decode token:', error);
      return null;
    }
  }

  /**
   * Check if token is expired
   */
  public isTokenExpired(): boolean {
    if (!this.keycloak?.token) return true;
    return this.keycloak.isTokenExpired(0);
  }

  /**
   * Manually refresh token
   */
  public async refreshToken(): Promise<boolean> {
    if (!this.keycloak) {
      throw new Error('Keycloak not initialized');
    }

    try {
      const refreshed = await this.keycloak.updateToken(this.TOKEN_MIN_VALIDITY);
      if (refreshed) {
        console.log('✅ Token refreshed successfully');
      }
      return refreshed;
    } catch (error) {
      console.error('❌ Token refresh failed:', error);
      // Force re-login if refresh fails
      await this.login();
      return false;
    }
  }

  /**
   * Get user profile from Keycloak
   */
  public async loadUserProfile(): Promise<KeycloakProfile | null> {
    if (!this.keycloak || !this.isAuthenticated()) {
      return null;
    }

    try {
      const profile = await this.keycloak.loadUserProfile();
      return profile;
    } catch (error) {
      console.error('Failed to load user profile:', error);
      return null;
    }
  }

  /**
   * Get complete user information (token + profile)
   */
  public async getUserInfo(): Promise<KeycloakUser | null> {
    if (!this.isAuthenticated()) {
      return null;
    }

    const tokenPayload = this.getTokenPayload();
    if (!tokenPayload) {
      return null;
    }

    const profile = await this.loadUserProfile();

    // Extract realm roles
    const realmRoles = tokenPayload.realm_access?.roles || [];

    // Extract client-specific roles
    const clientId = import.meta.env.VITE_KEYCLOAK_CLIENT_ID || 'CD';
    const clientRoles = tokenPayload.resource_access?.[clientId]?.roles || [];

    const user: KeycloakUser = {
      id: tokenPayload.sub,
      username: tokenPayload.preferred_username || profile?.username || 'Unknown',
      email: tokenPayload.email || profile?.email,
      firstName: profile?.firstName,
      lastName: profile?.lastName,
      fullName: profile?.firstName && profile?.lastName 
        ? `${profile.firstName} ${profile.lastName}` 
        : undefined,
      roles: realmRoles,
      clientRoles: clientRoles,
    };

    return user;
  }

  /**
   * Check if user has a specific role (realm or client)
   */
  public hasRole(role: string): boolean {
    if (!this.keycloak || !this.isAuthenticated()) {
      return false;
    }

    const clientId = import.meta.env.VITE_KEYCLOAK_CLIENT_ID || 'CD';
    
    // Check both realm roles and client roles
    return this.keycloak.hasRealmRole(role) || this.keycloak.hasResourceRole(role, clientId);
  }

  /**
   * Check if user has any of the specified roles
   */
  public hasAnyRole(roles: string[]): boolean {
    return roles.some(role => this.hasRole(role));
  }

  /**
   * Check if user has all of the specified roles
   */
  public hasAllRoles(roles: string[]): boolean {
    return roles.every(role => this.hasRole(role));
  }

  /**
   * Start automatic token refresh
   */
  private startTokenRefresh(): void {
    if (this.refreshInterval) {
      clearInterval(this.refreshInterval);
    }

    this.refreshInterval = setInterval(async () => {
      try {
        await this.refreshToken();
      } catch (error) {
        console.error('Token refresh in interval failed:', error);
      }
    }, this.TOKEN_REFRESH_INTERVAL);
  }

  /**
   * Stop automatic token refresh
   */
  private stopTokenRefresh(): void {
    if (this.refreshInterval) {
      clearInterval(this.refreshInterval);
      this.refreshInterval = null;
    }
  }

  /**
   * Setup handler for token expiration
   */
  private setupTokenExpiredHandler(): void {
    if (!this.keycloak) return;

    this.keycloak.onTokenExpired = () => {
      console.warn('⚠️ Token expired, refreshing...');
      this.refreshToken().catch(error => {
        console.error('Failed to refresh expired token:', error);
      });
    };

    this.keycloak.onAuthError = (error) => {
      console.error('❌ Authentication error:', error);
      // Clear tokens and redirect to login
      this.logout();
    };

    this.keycloak.onAuthRefreshError = () => {
      console.error('❌ Token refresh error, redirecting to login...');
      this.logout();
    };
  }

  /**
   * Get account management URL
   */
  public getAccountUrl(): string | undefined {
    return this.keycloak?.createAccountUrl();
  }

  /**
   * Update user profile in Keycloak
   */
  public async updateProfile(): Promise<void> {
    const accountUrl = this.getAccountUrl();
    if (accountUrl) {
      window.location.href = accountUrl;
    }
  }

  /**
   * Get Keycloak instance (for advanced usage)
   */
  public getInstance(): Keycloak | null {
    return this.keycloak;
  }
}

// Export singleton instance
export const keycloakService = new KeycloakService();
export default keycloakService;
