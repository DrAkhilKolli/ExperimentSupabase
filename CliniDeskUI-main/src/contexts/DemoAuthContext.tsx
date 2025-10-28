import { createContext, useContext, useState, useEffect, ReactNode } from 'react';
import { identifyUser } from '../utils/monitoring';

// Demo user data
const DEMO_USER = {
  id: 'demo-user-1',
  email: 'demo@clinidesk.com',
  fullName: 'Dr. Demo User',
  roles: ['admin', 'doctor', 'patient_access', 'billing_access', 'workflow_access', 'user_management'],
  username: 'demo',
  firstName: 'Demo',
  lastName: 'User',
  emailVerified: true
};

const DEMO_PRACTITIONER = {
  id: 'demo-practitioner-1',
  name: 'Dr. Demo User',
  specialty: 'General Practice',
  role: 'Doctor',
  license: 'DEMO-12345',
  email: 'demo@clinidesk.com',
  phone: '+1-555-DEMO',
  department: 'Internal Medicine'
};

interface DemoAuthContextType {
  isAuthenticated: boolean;
  isLoading: boolean;
  user: typeof DEMO_USER | null;
  practitioner: typeof DEMO_PRACTITIONER | null;
  login: () => Promise<void>;
  logout: () => Promise<void>;
  hasRole: (role: string) => boolean;
  hasAnyRole: (roles: string[]) => boolean;
  hasAllRoles: (roles: string[]) => boolean;
  getToken: () => string | undefined;
  refreshToken: () => Promise<boolean>;
}

const DemoAuthContext = createContext<DemoAuthContextType | undefined>(undefined);

export function DemoAuthProvider({ children }: { children: ReactNode }) {
  const [isAuthenticated, setIsAuthenticated] = useState(true); // Always authenticated in demo mode
  const [isLoading, setIsLoading] = useState(false);
  const [user] = useState(DEMO_USER);
  const [practitioner] = useState(DEMO_PRACTITIONER);

  useEffect(() => {
    console.log('🎭 Demo Mode Active - Authentication bypassed');
    
    // Identify demo user in LogRocket with comprehensive metadata
    identifyUser(DEMO_USER.id, {
      name: DEMO_USER.fullName,
      email: DEMO_USER.email,
      role: DEMO_PRACTITIONER.role,
      department: DEMO_PRACTITIONER.department,
      specialty: DEMO_PRACTITIONER.specialty,
      license: DEMO_PRACTITIONER.license,
      accountType: 'demo',
      emailVerified: DEMO_USER.emailVerified,
    });
  }, []);

  const login = async () => {
    console.log('🎭 Demo login - always succeeds');
    setIsAuthenticated(true);
  };

  const logout = async () => {
    console.log('🎭 Demo logout - refreshing page');
    window.location.href = '/';
  };

  const hasRole = (role: string): boolean => {
    return user?.roles.includes(role) || false;
  };

  const hasAnyRole = (roles: string[]): boolean => {
    return roles.some(role => hasRole(role));
  };

  const hasAllRoles = (roles: string[]): boolean => {
    return roles.every(role => hasRole(role));
  };

  const getToken = (): string | undefined => {
    return 'demo-token-not-used';
  };

  const refreshToken = async (): Promise<boolean> => {
    return true;
  };

  const value: DemoAuthContextType = {
    isAuthenticated,
    isLoading,
    user,
    practitioner,
    login,
    logout,
    hasRole,
    hasAnyRole,
    hasAllRoles,
    getToken,
    refreshToken
  };

  return (
    <DemoAuthContext.Provider value={value}>
      {children}
    </DemoAuthContext.Provider>
  );
}

export function useDemoAuth() {
  const context = useContext(DemoAuthContext);
  if (context === undefined) {
    throw new Error('useDemoAuth must be used within a DemoAuthProvider');
  }
  return context;
}
