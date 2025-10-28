/**
 * Protected Route Components
 * 
 * Route guards with role-based access control using Keycloak.
 * 
 * @module components/ProtectedRoute
 */

import React, { ReactNode } from 'react';
import { Navigate, useLocation } from 'react-router-dom';
import { useAppAuth } from '../hooks/useAppAuth';
import { Alert, AlertDescription, AlertTitle } from './ui/alert';
import { AlertCircle } from 'lucide-react';

/**
 * Protected Route Props
 */
interface ProtectedRouteProps {
  children: ReactNode;
  requiredRole?: string;
  requiredRoles?: string[];
  requireAllRoles?: boolean;
  fallbackPath?: string;
}

/**
 * Protected Route Component
 * 
 * Requires authentication and optionally specific roles.
 */
export function ProtectedRoute({
  children,
  requiredRole,
  requiredRoles,
  requireAllRoles = false,
  fallbackPath = '/login',
}: ProtectedRouteProps) {
  const { isAuthenticated, isLoading, hasRole, hasAnyRole, hasAllRoles } = useAppAuth();
  const location = useLocation();

  // Show loading state while checking authentication
  if (isLoading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary"></div>
      </div>
    );
  }

  // Check authentication
  if (!isAuthenticated) {
    return <Navigate to={fallbackPath} state={{ from: location }} replace />;
  }

  // Check role requirements if specified
  const roles = requiredRoles || (requiredRole ? [requiredRole] : []);
  
  if (roles.length > 0) {
    const hasRequiredRoles = requireAllRoles
      ? hasAllRoles(roles)
      : hasAnyRole(roles);

    if (!hasRequiredRoles) {
      return <Unauthorized />;
    }
  }

  return <>{children}</>;
}

/**
 * Public Only Route Component
 * 
 * Only accessible when not authenticated (e.g., login page).
 */
export function PublicOnlyRoute({
  children,
  redirectPath = '/',
}: {
  children: ReactNode;
  redirectPath?: string;
}) {
  const { isAuthenticated, isLoading } = useAppAuth();

  if (isLoading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary"></div>
      </div>
    );
  }

  if (isAuthenticated) {
    return <Navigate to={redirectPath} replace />;
  }

  return <>{children}</>;
}

/**
 * Role Guard Component
 * 
 * Conditionally renders children based on user roles.
 */
export function RoleGuard({
  children,
  requiredRole,
  requiredRoles,
  requireAllRoles = false,
  fallback = null,
}: {
  children: ReactNode;
  requiredRole?: string;
  requiredRoles?: string[];
  requireAllRoles?: boolean;
  fallback?: ReactNode;
}) {
  const { hasRole, hasAnyRole, hasAllRoles } = useAppAuth();

  const roles = requiredRoles || (requiredRole ? [requiredRole] : []);

  if (roles.length === 0) {
    return <>{children}</>;
  }

  const hasRequiredRoles = requireAllRoles
    ? hasAllRoles(roles)
    : hasAnyRole(roles);

  return hasRequiredRoles ? <>{children}</> : <>{fallback}</>;
}

/**
 * Unauthorized Access Component
 */
function Unauthorized() {
  return (
    <div className="flex items-center justify-center min-h-screen p-4">
      <div className="max-w-md w-full">
        <Alert variant="destructive">
          <AlertCircle className="h-4 w-4" />
          <AlertTitle>Access Denied</AlertTitle>
          <AlertDescription>
            You don't have permission to access this page. Please contact your administrator if
            you believe this is an error.
          </AlertDescription>
        </Alert>
        <div className="mt-4 text-center">
          <a
            href="/"
            className="text-sm text-primary hover:underline"
          >
            Return to Home
          </a>
        </div>
      </div>
    </div>
  );
}

/**
 * Role-based conditional rendering hook
 */
export function useRoleCheck() {
  const { hasRole, hasAnyRole, hasAllRoles } = useAppAuth();

  return {
    hasRole,
    hasAnyRole,
    hasAllRoles,
    canAccessPatients: hasRole('patient_access') || hasRole('admin'),
    canAccessBilling: hasRole('billing_access') || hasRole('admin'),
    canAccessWorkflows: hasRole('workflow_access') || hasRole('admin'),
    canManageUsers: hasRole('user_management') || hasRole('admin'),
    isAdmin: hasRole('admin'),
    isDoctor: hasRole('doctor') || hasRole('physician'),
    isNurse: hasRole('nurse'),
    isReceptionist: hasRole('receptionist'),
  };
}

export default ProtectedRoute;
