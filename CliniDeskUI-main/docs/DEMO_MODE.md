# Demo Mode Documentation

## Overview

Demo Mode allows developers to access all CliniDeskUI features and pages **without requiring Keycloak authentication**. This is essential for UI development, testing, and demonstrations when backend services are not available.

## Purpose

- ✅ **UI Development** - Build and test frontend components without authentication barriers
- ✅ **Testing** - Test all features and workflows without Keycloak setup
- ✅ **Demonstrations** - Showcase the application to stakeholders
- ✅ **Local Development** - Rapid iteration without backend dependencies

## How It Works

### Architecture

Demo mode uses a **parallel authentication context** that bypasses Keycloak:

```
Production Mode          Demo Mode
─────────────────        ─────────────────
AuthContext              DemoAuthContext
  ↓                        ↓
Keycloak OIDC            Mock Authentication
  ↓                        ↓
JWT Tokens               Always Authenticated
  ↓                        ↓
Protected Routes         All Routes Accessible
```

### Key Features

1. **Always Authenticated** - User is automatically logged in as demo user
2. **All Roles Granted** - Demo user has all permissions (admin, doctor, patient_access, etc.)
3. **No Backend Required** - No Keycloak, FHIR, MCP, or AI services needed
4. **Full UI Access** - All pages, tabs, and features are accessible
5. **Same Components** - Uses the same UI components as production mode

## Enabling Demo Mode

### Step 1: Configure Environment

Copy the demo environment file:

```bash
cp .env.local.demo .env.local
```

Or manually set in `.env.local`:

```bash
# Enable Demo Mode
VITE_DEMO_MODE=true
```

### Step 2: Start Development Server

```bash
npm run dev
```

### Step 3: Access Application

Open browser to `http://localhost:3000` (or the port shown in terminal).

You'll be automatically logged in as the demo user.

## Demo User Details

### User Information

```typescript
{
  id: 'demo-user-1',
  email: 'demo@clinidesk.com',
  fullName: 'Dr. Demo User',
  username: 'demo',
  firstName: 'Demo',
  lastName: 'User',
  emailVerified: true,
  roles: [
    'admin',
    'doctor',
    'patient_access',
    'billing_access',
    'workflow_access',
    'user_management'
  ]
}
```

### Practitioner Information

```typescript
{
  id: 'demo-practitioner-1',
  name: 'Dr. Demo User',
  specialty: 'General Practice',
  license: 'DEMO-12345',
  email: 'demo@clinidesk.com',
  phone: '+1-555-DEMO',
  department: 'Internal Medicine'
}
```

## What's Accessible in Demo Mode

### ✅ All Pages

- Dashboard
- Patients Management
- Calendar & Scheduling
- Billing & Payments
- Workflows
- Custom Pages
- Patient Assistant Chat

### ✅ All Features

- Patient search and management
- Appointment scheduling
- AI chat assistant
- Custom page creation
- Workflow management
- Billing operations
- All UI components and dialogs

### ❌ Backend Features (Not Available)

- Real Keycloak authentication
- IBM FHIR server data
- MCP session management
- LangChain AI agent responses
- Actual patient data retrieval

**Note:** You can still build UI that *calls* these services - the API client is available, but responses will fail gracefully in demo mode.

## Switching Between Modes

### Switch to Demo Mode

```bash
cp .env.local.demo .env.local
npm run dev
```

### Switch to Production Mode

```bash
# Edit .env.local
VITE_DEMO_MODE=false

# Add Keycloak configuration
VITE_KEYCLOAK_URL=https://devsecure.docsteth.com/
VITE_KEYCLOAK_REALM=DocSteth
VITE_KEYCLOAK_CLIENT_ID=CD

npm run dev
```

## Implementation Details

### File Structure

```
src/
├── App.tsx                       # Mode switcher
├── AppMain.tsx                   # Main app (used by demo mode)
├── contexts/
│   ├── AuthContext.tsx           # Production auth (Keycloak)
│   └── DemoAuthContext.tsx       # Demo auth (mock)
```

### App.tsx Logic

```typescript
const isDemoMode = import.meta.env.VITE_DEMO_MODE === 'true';

export default function App() {
  if (isDemoMode) {
    // Demo mode: Use DemoAuthProvider
    return (
      <DemoAuthProvider>
        <PatientProvider>
          <PatientAssistantProvider>
            <CustomPagesProvider>
              <AppMain />
            </CustomPagesProvider>
          </PatientAssistantProvider>
        </PatientProvider>
      </DemoAuthProvider>
    );
  }

  // Production mode: Use Keycloak AuthProvider
  return (
    <AuthProvider>
      <PatientProvider>
        <PatientAssistantProvider>
          <CustomPagesProvider>
            <MainApp />
          </CustomPagesProvider>
        </PatientAssistantProvider>
      </PatientProvider>
    </AuthProvider>
  );
}
```

### DemoAuthContext API

The `DemoAuthContext` provides the same API as `AuthContext`:

```typescript
const {
  isAuthenticated,  // always true
  isLoading,        // always false
  user,             // demo user object
  practitioner,     // demo practitioner object
  login,            // no-op function
  logout,           // reloads page
  hasRole,          // always true (has all roles)
  hasAnyRole,       // always true
  hasAllRoles,      // always true
  getToken,         // returns 'demo-token-not-used'
  refreshToken      // returns Promise<true>
} = useAuth();
```

## Console Logging

Demo mode adds console logs to help identify the current mode:

```
🎭 Demo Mode: true
📦 VITE_DEMO_MODE: true
✅ Loading Demo Mode App
🎭 Demo Mode Active - Authentication bypassed
```

Check browser console to verify demo mode is active.

## Development Workflow

### Typical Workflow

1. **Start in Demo Mode** - Develop UI without backend
2. **Build Components** - Create and style all UI elements
3. **Add Mock Data** - Use mock patient data for testing
4. **Test Interactions** - Verify all user interactions work
5. **Switch to Production** - Test with real Keycloak and backend
6. **Integration Testing** - Verify backend integration works

### Best Practices

✅ **DO:**
- Use demo mode for initial UI development
- Create mock data for testing components
- Test all user flows and interactions
- Switch to production mode before final testing
- Document which features require backend

❌ **DON'T:**
- Use demo mode in production
- Assume demo mode behavior matches production
- Skip integration testing with real backend
- Commit `.env.local` to git (it's in .gitignore)

## Troubleshooting

### Demo Mode Not Activating

**Problem:** App still shows login screen

**Solution:**
```bash
# Check environment variable
cat .env.local | grep VITE_DEMO_MODE

# Ensure it says:
VITE_DEMO_MODE=true

# Restart dev server
npm run dev
```

### Still Getting Authentication Errors

**Problem:** Components trying to use Keycloak

**Solution:**
- Ensure `DemoAuthContext` is being used
- Check console logs for mode confirmation
- Clear browser cache and reload

### Backend API Calls Failing

**Expected Behavior:** In demo mode, backend APIs will fail since services aren't running.

**Solution:**
- This is normal - focus on UI development
- Use mock data in components
- Add error handling for failed API calls
- Test with real backend in production mode

## Environment File Reference

### .env.local.demo (Demo Mode)

```bash
# Enable Demo Mode
VITE_DEMO_MODE=true

# Optional
VITE_ENABLE_MOCK_DATA=true
VITE_DEBUG_MODE=true
VITE_ENCRYPTION_KEY=demo-mode-key-not-used-in-demo-32chars
```

### .env.local (Production Mode)

```bash
# Disable Demo Mode
VITE_DEMO_MODE=false

# Keycloak Configuration
VITE_KEYCLOAK_URL=https://devsecure.docsteth.com/
VITE_KEYCLOAK_REALM=DocSteth
VITE_KEYCLOAK_CLIENT_ID=CD

# Backend APIs
VITE_FHIR_API_URL=https://api.docsteth.com/fhir
VITE_MCP_API_URL=https://api.docsteth.com/mcp
VITE_AI_API_URL=https://api.docsteth.com/ai

# Security
VITE_ENCRYPTION_KEY=your-production-key-min-32-chars
```

## Security Considerations

### Demo Mode Security

- ❌ **Never use in production** - Demo mode bypasses all authentication
- ❌ **No real patient data** - Do not use with actual PHI
- ❌ **All users are admin** - No role restrictions
- ✅ **Development only** - Only for local development

### Production Mode Security

- ✅ **Keycloak authentication** - Enterprise-grade security
- ✅ **Role-based access** - Granular permissions
- ✅ **JWT tokens** - Secure API authentication
- ✅ **PHI protection** - HIPAA-compliant data handling

## Testing Checklist

Use this checklist when testing in demo mode:

- [ ] Application loads without login screen
- [ ] Dashboard displays correctly
- [ ] All tabs are accessible (Patients, Calendar, Billing, Workflows)
- [ ] Patient management UI works
- [ ] Calendar UI renders
- [ ] Billing tab displays
- [ ] Workflows tab accessible
- [ ] Custom page creation works
- [ ] Patient assistant chat opens
- [ ] Sidebar navigation works
- [ ] All dialogs open correctly
- [ ] Console shows demo mode confirmation

## FAQ

### Q: Can I use demo mode with real backend APIs?

**A:** Yes, but it's not recommended. Demo mode bypasses authentication, so API calls won't have valid JWT tokens and will fail authorization.

### Q: How do I add more demo users?

**A:** Edit `src/contexts/DemoAuthContext.tsx` and modify the `DEMO_USER` constant.

### Q: Can I deploy demo mode to a server?

**A:** Technically yes, but **strongly discouraged**. Demo mode has no security and should only be used locally.

### Q: Does demo mode affect build output?

**A:** No. The `VITE_DEMO_MODE` variable is checked at runtime. Production builds can support both modes based on environment configuration.

### Q: How do I test role-based access in demo mode?

**A:** Modify `DEMO_USER.roles` array in `DemoAuthContext.tsx` to test different role combinations.

## Summary

Demo Mode provides a **secure, efficient way to develop and test CliniDeskUI** without requiring complex backend infrastructure:

✅ **Fast Development** - No authentication delays  
✅ **Full Access** - All features and pages available  
✅ **Easy Setup** - One environment variable  
✅ **Safe Testing** - No backend required  
✅ **Production Ready** - Switch modes seamlessly  

**Use demo mode for development, switch to production mode for integration testing!**

---

**Document Version:** 1.0  
**Last Updated:** October 27, 2025  
**Maintainer:** Development Team
