# LogRocket User Identification Guide

## Overview

LogRocket user identification allows you to search for specific user sessions by name, email, and ID. This makes it easier to debug issues reported by specific users and track their experience throughout the application.

## Automatic User Identification

User identification is **automatically configured** in both production and demo modes:

### Production Mode (Keycloak Authentication)
- User is identified when they log in via Keycloak
- Located in: `src/contexts/AuthContext.tsx`
- Triggered after successful authentication

### Demo Mode
- Demo user is identified on application load
- Located in: `src/contexts/DemoAuthContext.tsx`
- Useful for testing and development

## User Metadata

The following metadata is automatically captured:

### Required Fields
- **userId**: Unique identifier from Keycloak or demo user ID
- **name**: Full name of the user
- **email**: User's email address
- **role**: Primary role (Doctor, Admin, etc.)

### Optional Fields
- **department**: User's department (e.g., "Internal Medicine")
- **specialty**: Medical specialty (e.g., "Cardiology")
- **license**: Professional license number
- **accountType**: Type of account ("demo", "production")
- **emailVerified**: Whether email is verified
- **environment**: Current environment (development, production)
- **appVersion**: Application version number
- **lastSeen**: Timestamp of identification

## Implementation Details

### In AuthContext.tsx (Production)

```typescript
import { identifyUser } from '../utils/monitoring';

const loadUserProfile = async () => {
  const userInfo = await keycloakService.getUserInfo();
  if (userInfo) {
    // Identify user in LogRocket for session tracking
    identifyUser(userInfo.id, {
      name: userInfo.fullName || userInfo.username,
      email: userInfo.email || '',
      role: practitionerData.role,
    });
  }
};
```

### In DemoAuthContext.tsx (Demo Mode)

```typescript
import { identifyUser } from '../utils/monitoring';

useEffect(() => {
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
```

## Using LogRocket Dashboard

### Searching for Users

1. **By Name**: Search "name: Dr. John Doe"
2. **By Email**: Search "email: john@example.com"
3. **By Role**: Filter by "role: Doctor"
4. **By Department**: Filter by "department: Cardiology"
5. **By User ID**: Search by unique identifier

### Session Analysis

Once you find a user's session:
- Watch the session replay to see exactly what they experienced
- View console logs and network requests
- Identify errors and warnings
- See user actions and interactions
- Export session data for further analysis

## Custom Metadata

You can add custom metadata when identifying users:

```typescript
identifyUser(userId, {
  name: 'Dr. John Doe',
  email: 'john@example.com',
  role: 'Doctor',
  // Custom fields
  subscriptionType: 'pro',
  clinicName: 'Main Street Clinic',
  yearsExperience: 15,
  preferredLanguage: 'en',
});
```

## PHI Protection

⚠️ **IMPORTANT**: Never include PHI (Protected Health Information) in user identification:

### ❌ DO NOT Include:
- Patient names
- Patient medical record numbers
- Patient diagnoses
- Treatment details
- Social security numbers
- Personal health information

### ✅ Safe to Include:
- Practitioner name
- Practitioner email
- Practitioner role
- Practitioner department
- Application metadata
- Session metadata
- Non-PHI preferences

## Privacy Considerations

### HIPAA Compliance
- All data sent to LogRocket is automatically sanitized
- PHI detection and masking is enabled
- Sensitive fields are redacted before transmission
- See `src/utils/security.ts` for PHI protection logic

### User Consent
- Ensure users are aware of session tracking
- Include in privacy policy
- Provide opt-out mechanism if required by regulations

## Development Mode

In development mode (when `VITE_ENABLE_MONITORING !== 'true'`):
- User identification is logged to console
- No data is sent to LogRocket servers
- Useful for testing identification logic

```typescript
// Console output in dev mode:
User identification (dev mode): {
  userId: "demo-user-1",
  name: "Dr. Demo User",
  email: "demo@clinidesk.com",
  role: "Doctor"
}
```

## Configuration

### Environment Variables

```bash
# .env.production
VITE_LOGROCKET_APP_ID=your-app-id
VITE_ENABLE_MONITORING=true
```

### LogRocket Dashboard Setup

1. Log in to LogRocket dashboard
2. Navigate to Settings → User Identification
3. Verify metadata fields are appearing
4. Set up custom filters and saved searches
5. Configure alerts for specific user patterns

## Troubleshooting

### User Not Identified

**Problem**: User sessions appear as "Anonymous"

**Solutions**:
1. Check that LogRocket is initialized before user identification
2. Verify `VITE_ENABLE_MONITORING=true` in production
3. Check console for error messages
4. Ensure user info is available when `identifyUser()` is called

### Missing Metadata

**Problem**: Some user metadata fields are not showing

**Solutions**:
1. Verify fields are passed to `identifyUser()`
2. Check for undefined or null values
3. Ensure field names match LogRocket requirements
4. Review console logs for identification details

### Development Testing

To test user identification in development:

```bash
# Enable monitoring in development
VITE_ENABLE_MONITORING=true npm run dev
```

Then check the console for confirmation:
```
✓ User identified in LogRocket: demo-user-1
```

## Best Practices

1. **Identify Early**: Call `identifyUser()` as soon as authentication completes
2. **Use Meaningful IDs**: Use stable user IDs from your authentication system
3. **Include Role**: Always include user role for access control debugging
4. **Add Context**: Include department, specialty, or other context that helps debugging
5. **Test Regularly**: Verify identification works in staging before production
6. **Monitor Usage**: Check LogRocket dashboard regularly for data quality
7. **Update Documentation**: Keep user metadata fields documented

## Example Queries

### Find All Admin Sessions
```
role:Admin
```

### Find Specific User by Email
```
email:john.doe@example.com
```

### Find Recent Sessions (Last 7 Days)
```
lastSeen:>7d
```

### Find Users in Specific Department
```
department:"Internal Medicine"
```

### Find Demo Sessions
```
accountType:demo
```

## Support

For issues with LogRocket integration:
1. Check LogRocket documentation: https://docs.logrocket.com
2. Review error logs in browser console
3. Verify environment configuration
4. Contact LogRocket support with session ID

## Related Documentation

- [Security Implementation](./SECURITY_IMPLEMENTATION_SUMMARY.md)
- [PHI Protection](./SECURITY_TRAINING.md#logrocket-integration-with-phi-protection)
- [Monitoring Setup](../src/utils/monitoring.ts)
