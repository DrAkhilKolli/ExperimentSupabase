/**
 * Unified Auth Hook
 * 
 * This hook provides a unified interface for authentication
 * that works in both demo mode and production mode.
 * 
 * It automatically detects which mode we're in and uses the appropriate hook.
 */

import { useAuth } from '../contexts/AuthContext';
import { useDemoAuth } from '../contexts/DemoAuthContext';

// Check which mode we're in
const isDemoMode = import.meta.env.VITE_DEMO_MODE === 'true';

export function useAppAuth() {
  // This will only be called in the mode that's active
  // TypeScript will throw an error if we try to use the wrong one
  if (isDemoMode) {
    // eslint-disable-next-line react-hooks/rules-of-hooks
    return useDemoAuth();
  }
  // eslint-disable-next-line react-hooks/rules-of-hooks
  return useAuth();
}
