import React, { createContext, useContext, useState, useEffect, ReactNode } from 'react';
import keycloakService, { KeycloakUser } from '../services/keycloak.service';
import { identifyUser } from '../utils/monitoring';

interface Practitioner {
  id: string;
  name: string;
  role: string;
  email: string;
  username: string;
  roles: string[];
  clientRoles: string[];
}

interface AuthContextType {
  practitioner: Practitioner | null;
  user: KeycloakUser | null;
  login: () => Promise<void>;
  logout: () => Promise<void>;
  isAuthenticated: boolean;
  isLoading: boolean;
  authError: string | null;
  hasRole: (role: string) => boolean;
  hasAnyRole: (roles: string[]) => boolean;
  hasAllRoles: (roles: string[]) => boolean;
  refreshToken: () => Promise<boolean>;
  getToken: () => string | undefined;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [practitioner, setPractitioner] = useState<Practitioner | null>(null);
  const [user, setUser] = useState<KeycloakUser | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [authError, setAuthError] = useState<string | null>(null);

  useEffect(() => {
    initializeAuth();
  }, []);

  const initializeAuth = async () => {
    try {
      setIsLoading(true);
      setAuthError(null);
      const authenticated = await keycloakService.init();

      if (authenticated) {
        await loadUserProfile();
      }
    } catch (error) {
      const errorMessage = error instanceof Error ? error.message : 'Unknown error';
      setAuthError(errorMessage);
      console.error('Authentication initialization failed:', error);
      console.error('⚠️ Cannot connect to Keycloak server. Please check:');
      console.error('   1. Keycloak server is running at:', import.meta.env.VITE_KEYCLOAK_URL);
      console.error('   2. CORS is configured to allow:', window.location.origin);
      console.error('   3. Realm "DocSteth" exists and is accessible');
      console.error('   💡 Tip: Use demo mode for development without Keycloak');
      console.error('   Run: cp .env.local.demo .env.local && npm run dev');
    } finally {
      setIsLoading(false);
    }
  };

  const loadUserProfile = async () => {
    try {
      const userInfo = await keycloakService.getUserInfo();
      if (userInfo) {
        setUser(userInfo);
        const practitionerData = {
          id: userInfo.id,
          name: userInfo.fullName || userInfo.username,
          role: userInfo.clientRoles[0] || userInfo.roles[0] || 'User',
          email: userInfo.email || '',
          username: userInfo.username,
          roles: userInfo.roles,
          clientRoles: userInfo.clientRoles,
        };
        setPractitioner(practitionerData);
        
        // Identify user in LogRocket for session tracking
        identifyUser(userInfo.id, {
          name: userInfo.fullName || userInfo.username,
          email: userInfo.email || '',
          role: practitionerData.role,
        });
      }
    } catch (error) {
      console.error('Failed to load user profile:', error);
    }
  };

  const login = async () => {
    try {
      await keycloakService.login();
      // After successful login, Keycloak will redirect back
      // and the user will be loaded in the init process
    } catch (error) {
      console.error('Login failed:', error);
      throw error;
    }
  };

  const logout = async () => {
    try {
      setPractitioner(null);
      setUser(null);
      await keycloakService.logout();
    } catch (error) {
      console.error('Logout failed:', error);
      throw error;
    }
  };

  const hasRole = (role: string): boolean => {
    return keycloakService.hasRole(role);
  };

  const hasAnyRole = (roles: string[]): boolean => {
    return keycloakService.hasAnyRole(roles);
  };

  const hasAllRoles = (roles: string[]): boolean => {
    return keycloakService.hasAllRoles(roles);
  };

  const refreshToken = async (): Promise<boolean> => {
    try {
      return await keycloakService.refreshToken();
    } catch (error) {
      console.error('Token refresh failed:', error);
      return false;
    }
  };

  const getToken = (): string | undefined => {
    return keycloakService.getToken();
  };

  return (
    <AuthContext.Provider
      value={{
        practitioner,
        user,
        login,
        logout,
        isAuthenticated: keycloakService.isAuthenticated(),
        isLoading,
        authError,
        hasRole,
        hasAnyRole,
        hasAllRoles,
        refreshToken,
        getToken,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
}
