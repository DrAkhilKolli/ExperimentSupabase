# Security Training Materials for CliniDeskUI

## 🎓 Training Program Overview

This comprehensive training program is designed for all team members working on CliniDeskUI, a HIPAA-compliant healthcare dashboard application.

**Target Audience**: Developers, QA Engineers, DevOps, Product Managers  
**Duration**: 8 hours (can be split into modules)  
**Frequency**: Quarterly + onboarding for new team members  
**Format**: Interactive workshops with hands-on labs  

---

## Module 1: Healthcare Security Fundamentals (90 minutes)

### 1.1 Introduction to Healthcare Data Protection

#### What is PHI (Protected Health Information)?

PHI includes any information that can identify a patient:
- **Demographic data**: Name, address, birth date, phone, email, SSN
- **Medical data**: Diagnosis, treatment, medications, test results
- **Financial data**: Insurance, billing, payment information
- **Unique identifiers**: Medical record numbers, account numbers

**Example**: Patient record in CliniDeskUI
```typescript
// ❌ CONTAINS PHI
const patient = {
  name: "John Doe",
  ssn: "123-45-6789",
  dob: "1985-05-15",
  diagnosis: "Type 2 Diabetes",
  email: "john.doe@email.com"
};
```

#### HIPAA Overview

**What is HIPAA?**
- Health Insurance Portability and Accountability Act (1996)
- Protects patient privacy and health information
- Applies to healthcare providers, insurers, and their technology partners

**Key HIPAA Rules**:
1. **Privacy Rule** - Controls use and disclosure of PHI
2. **Security Rule** - Protects electronic PHI (ePHI)
3. **Breach Notification Rule** - Requires notification of breaches

**HIPAA Penalties** (Important to understand):
| Violation Tier | Fine Per Violation | Annual Maximum |
|----------------|-------------------|----------------|
| Unknowing | $100 - $50,000 | $1.5 million |
| Reasonable Cause | $1,000 - $50,000 | $1.5 million |
| Willful Neglect (Corrected) | $10,000 - $50,000 | $1.5 million |
| Willful Neglect (Not Corrected) | $50,000 | $1.5 million |

#### HIPAA Technical Safeguards

1. **Access Control** (164.312(a)(1))
   - Unique user IDs
   - Emergency access procedure
   - Automatic logoff
   - Encryption and decryption

2. **Audit Controls** (164.312(b))
   - Record and examine system activity
   - Log PHI access

3. **Integrity** (164.312(c)(1))
   - Protect ePHI from improper alteration/destruction
   - Electronic signatures

4. **Person/Entity Authentication** (164.312(d))
   - Verify identity before granting access

5. **Transmission Security** (164.312(e)(1))
   - Guard against unauthorized access
   - Encrypt transmitted ePHI

### 1.2 Hands-on Lab: Identifying PHI

**Exercise**: Review the following code snippets and identify PHI elements:

```typescript
// Snippet 1
const user = {
  id: "USR_12345",
  username: "dr_smith",
  role: "physician",
  lastLogin: "2025-01-15T10:30:00Z"
};

// Snippet 2
const appointment = {
  patientName: "Sarah Johnson",
  doctorName: "Dr. Smith",
  time: "2025-01-20T14:00:00Z",
  reason: "Annual checkup",
  insuranceId: "INS-789456"
};

// Snippet 3
const analytics = {
  totalPatients: 1250,
  averageAge: 42.5,
  commonDiagnoses: ["Hypertension", "Diabetes"],
  regionDistribution: {
    "Northeast": 320,
    "South": 450
  }
};
```

**Answer Key**:
- **Snippet 1**: ✅ No PHI (user account info without patient identifiers)
- **Snippet 2**: ❌ Contains PHI (patientName, insuranceId)
- **Snippet 3**: ✅ No PHI (aggregated, de-identified data)

---

## Module 2: Secure Coding for Healthcare Applications (2 hours)

### 2.1 Input Validation & Sanitization

#### Why It Matters
Unvalidated input is the #1 cause of security vulnerabilities:
- Cross-Site Scripting (XSS)
- SQL Injection
- Command Injection
- Path Traversal

#### CliniDeskUI Implementation

**Using our security utilities**:

```typescript
import { sanitizeInput, isValidEmail, validatePasswordStrength } from '@/utils/security';

// ✅ CORRECT: Always sanitize user input
function handlePatientSearch(searchTerm: string) {
  const sanitized = sanitizeInput(searchTerm);
  // Use sanitized input for search
  searchPatients(sanitized);
}

// ❌ WRONG: Using raw input
function handlePatientSearch(searchTerm: string) {
  // Direct use of unsanitized input
  searchPatients(searchTerm); // Vulnerable to XSS!
}

// ✅ CORRECT: Validate email before storing
function handleUserRegistration(email: string) {
  if (!isValidEmail(email)) {
    throw new Error('Invalid email format');
  }
  // Proceed with registration
}

// ✅ CORRECT: Enforce strong passwords
function handlePasswordChange(newPassword: string) {
  const validation = validatePasswordStrength(newPassword);
  if (!validation.isValid) {
    return { success: false, errors: validation.errors };
  }
  // Proceed with password change
}
```

#### Common XSS Vulnerabilities

```typescript
// ❌ DANGEROUS: Rendering unsanitized HTML
function PatientNotes({ note }: { note: string }) {
  return <div dangerouslySetInnerHTML={{ __html: note }} />;
}

// ✅ SAFE: React automatically escapes content
function PatientNotes({ note }: { note: string }) {
  return <div>{note}</div>;
}

// ✅ SAFE: Sanitize before rendering if HTML needed
import { sanitizeInput } from '@/utils/security';

function PatientNotes({ note }: { note: string }) {
  const sanitized = sanitizeInput(note);
  return <div>{sanitized}</div>;
}
```

### 2.2 Authentication & Authorization

#### Authentication Best Practices

```typescript
// ✅ CORRECT: Check authentication before rendering
function DashboardPage() {
  const { user, isAuthenticated } = useAuth();
  
  if (!isAuthenticated) {
    return <Navigate to="/login" />;
  }
  
  return <Dashboard user={user} />;
}

// ✅ CORRECT: Protected routes
function ProtectedRoute({ children, requiredRole }: ProtectedRouteProps) {
  const { user, isAuthenticated } = useAuth();
  
  if (!isAuthenticated) {
    return <Navigate to="/login" />;
  }
  
  if (requiredRole && user.role !== requiredRole) {
    return <Navigate to="/unauthorized" />;
  }
  
  return <>{children}</>;
}
```

#### Session Management

```typescript
import { secureStorage } from '@/utils/security';

// ✅ CORRECT: Store sensitive session data encrypted
function storeSession(sessionData: SessionData) {
  secureStorage.setPHI('user_session', sessionData, 'session_key');
}

// ✅ CORRECT: Retrieve encrypted session data
function getSession(): SessionData | null {
  return secureStorage.getPHI('user_session', 'session_key');
}

// ✅ CORRECT: Clear session on logout
function logout() {
  secureStorage.removePHI('user_session');
  localStorage.removeItem('auth_token');
  // Redirect to login
}
```

### 2.3 Encryption & Secure Storage

#### When to Encrypt

**Always encrypt**:
- PHI in localStorage/sessionStorage
- Passwords (before transmission)
- Credit card information
- API keys in environment variables

**CliniDeskUI encryption usage**:

```typescript
import { encryption, secureStorage } from '@/utils/security';

// ✅ CORRECT: Encrypt sensitive patient data
function savePatientData(patientId: string, data: PatientData) {
  // Automatic encryption using secureStorage
  secureStorage.setPHI(`patient_${patientId}`, data, 'patient_data');
}

// ✅ CORRECT: Manual encryption if needed
function encryptForTransmission(data: any): string {
  const encryptionKey = import.meta.env.VITE_ENCRYPTION_KEY;
  return encryption.encrypt(data, encryptionKey);
}

// ❌ WRONG: Storing PHI unencrypted
function savePatientData(data: PatientData) {
  localStorage.setItem('patient', JSON.stringify(data)); // HIPAA violation!
}
```

#### Password Security

```typescript
import { validatePasswordStrength } from '@/utils/security';

// ✅ CORRECT: Enforce password requirements
function PasswordInput({ value, onChange }: PasswordInputProps) {
  const [validation, setValidation] = useState(validatePasswordStrength(''));
  
  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const newPassword = e.target.value;
    onChange(newPassword);
    setValidation(validatePasswordStrength(newPassword));
  };
  
  return (
    <div>
      <input type="password" value={value} onChange={handleChange} />
      {!validation.isValid && (
        <ul>
          {validation.errors.map(error => (
            <li key={error}>{error}</li>
          ))}
        </ul>
      )}
    </div>
  );
}
```

### 2.4 CSRF Protection

#### Understanding CSRF Attacks

**What is CSRF?**
Cross-Site Request Forgery tricks authenticated users into performing unwanted actions.

**Example attack**:
```html
<!-- Malicious website -->
<img src="https://clinidesk.com/api/delete-patient?id=123" />
```

**Protection in CliniDeskUI**:

```typescript
// ✅ CORRECT: Include CSRF token in API calls
async function updatePatientData(patientId: string, data: PatientData) {
  const csrfToken = document.querySelector('meta[name="csrf-token"]')?.getAttribute('content');
  
  const response = await fetch(`/api/patients/${patientId}`, {
    method: 'PUT',
    headers: {
      'Content-Type': 'application/json',
      'X-CSRF-Token': csrfToken || '',
    },
    body: JSON.stringify(data),
  });
  
  return response.json();
}

// ✅ CORRECT: Use POST/PUT/DELETE for state-changing operations
// ❌ WRONG: Using GET for state changes
// GET /api/delete-patient?id=123  // Vulnerable to CSRF!
// ✅ CORRECT:
// DELETE /api/patients/123  // Protected by CSRF token
```

### 2.5 Hands-on Lab: Secure Coding Challenge

**Exercise**: Fix the security vulnerabilities in this component:

```typescript
// VULNERABLE CODE - Fix all security issues
function PatientProfile({ patientId }: { patientId: string }) {
  const [patient, setPatient] = useState<any>(null);
  
  useEffect(() => {
    // Issue 1: No input validation
    const data = localStorage.getItem('patient_' + patientId);
    setPatient(JSON.parse(data));
  }, [patientId]);
  
  const handleNoteUpdate = (note: string) => {
    // Issue 2: No sanitization
    // Issue 3: Unencrypted PHI storage
    localStorage.setItem('note', note);
  };
  
  if (!patient) return null;
  
  return (
    <div>
      {/* Issue 4: Unsafe HTML rendering */}
      <div dangerouslySetInnerHTML={{ __html: patient.notes }} />
      
      <textarea onChange={(e) => handleNoteUpdate(e.target.value)} />
    </div>
  );
}
```

**Solution**:

```typescript
import { sanitizeInput, secureStorage } from '@/utils/security';
import { useAuth } from '@/contexts/AuthContext';

// SECURE VERSION
function PatientProfile({ patientId }: { patientId: string }) {
  const [patient, setPatient] = useState<PatientData | null>(null);
  const { isAuthenticated } = useAuth();
  
  useEffect(() => {
    // Fix 1: Check authentication
    if (!isAuthenticated) return;
    
    // Fix 2: Use secure storage with encryption
    const data = secureStorage.getPHI(`patient_${patientId}`, 'patient_data');
    setPatient(data);
  }, [patientId, isAuthenticated]);
  
  const handleNoteUpdate = (note: string) => {
    // Fix 3: Sanitize input
    const sanitizedNote = sanitizeInput(note);
    
    // Fix 4: Store encrypted
    if (patient) {
      const updatedPatient = { ...patient, notes: sanitizedNote };
      secureStorage.setPHI(`patient_${patientId}`, updatedPatient, 'patient_data');
      setPatient(updatedPatient);
    }
  };
  
  if (!isAuthenticated || !patient) return null;
  
  return (
    <div>
      {/* Fix 5: Safe rendering (React auto-escapes) */}
      <div>{patient.notes}</div>
      
      <textarea 
        onChange={(e) => handleNoteUpdate(e.target.value)}
        maxLength={5000} // Additional: Limit input length
      />
    </div>
  );
}
```

---

## Module 3: CliniDeskUI Security Features (90 minutes)

### 3.1 Security Utilities Overview

CliniDeskUI provides comprehensive security utilities in `src/utils/security.ts`:

#### Available Functions

| Function | Purpose | When to Use |
|----------|---------|-------------|
| `encryption.encrypt()` | AES-256 encryption | Encrypting data for storage/transmission |
| `encryption.decrypt()` | Decrypt AES-256 data | Reading encrypted data |
| `secureStorage.setPHI()` | Store encrypted PHI | Saving patient data to localStorage |
| `secureStorage.getPHI()` | Retrieve encrypted PHI | Reading patient data from localStorage |
| `sanitizeInput()` | Remove malicious content | Validating all user input |
| `isValidEmail()` | Email format validation | User registration, patient contact |
| `validatePasswordStrength()` | Password policy enforcement | User account creation |
| `hipaaCompliance.isPHI()` | Check if data contains PHI | Logging, analytics |
| `hipaaCompliance.maskPHI()` | Redact PHI from strings | Error messages, logs |
| `hipaaCompliance.logAccess()` | Audit log for PHI access | Compliance tracking |
| `rateLimiter.checkLimit()` | Prevent brute force | Login attempts, API calls |

### 3.2 Practical Examples

#### Example 1: Patient Registration Form

```typescript
import { 
  sanitizeInput, 
  isValidEmail, 
  validatePasswordStrength,
  secureStorage,
  hipaaCompliance 
} from '@/utils/security';

function PatientRegistration() {
  const [formData, setFormData] = useState({
    name: '',
    email: '',
    password: '',
    ssn: '',
  });
  const [errors, setErrors] = useState<string[]>([]);
  
  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    const newErrors: string[] = [];
    
    // Step 1: Sanitize all inputs
    const sanitizedData = {
      name: sanitizeInput(formData.name),
      email: sanitizeInput(formData.email),
      password: formData.password, // Don't sanitize passwords
      ssn: sanitizeInput(formData.ssn),
    };
    
    // Step 2: Validate email
    if (!isValidEmail(sanitizedData.email)) {
      newErrors.push('Invalid email format');
    }
    
    // Step 3: Validate password strength
    const passwordValidation = validatePasswordStrength(sanitizedData.password);
    if (!passwordValidation.isValid) {
      newErrors.push(...passwordValidation.errors);
    }
    
    if (newErrors.length > 0) {
      setErrors(newErrors);
      return;
    }
    
    // Step 4: Encrypt PHI before storage
    secureStorage.setPHI('registration_data', sanitizedData, 'temp_registration');
    
    // Step 5: Log PHI access for audit
    hipaaCompliance.logAccess(
      'user_123',
      'patient_registration',
      'CREATE',
      'Patient registration initiated'
    );
    
    // Proceed with registration...
  };
  
  return (
    <form onSubmit={handleSubmit}>
      {/* Form fields */}
      {errors.length > 0 && (
        <div className="errors">
          {errors.map(error => <div key={error}>{error}</div>)}
        </div>
      )}
    </form>
  );
}
```

#### Example 2: Rate Limiting Login Attempts

```typescript
import { rateLimiter, hipaaCompliance } from '@/utils/security';

function LoginForm() {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  
  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    
    // Step 1: Check rate limiting
    const rateLimitKey = `login_${email}`;
    if (!rateLimiter.checkLimit(rateLimitKey)) {
      setError('Too many login attempts. Please try again in 15 minutes.');
      
      // Step 2: Log suspicious activity
      hipaaCompliance.logAccess(
        email,
        'login_rate_limit',
        'BLOCKED',
        'Rate limit exceeded for login attempts'
      );
      
      return;
    }
    
    try {
      // Attempt login
      const response = await authenticateUser(email, password);
      
      if (response.success) {
        // Step 3: Reset rate limiter on success
        rateLimiter.checkLimit.length = 0; // Clear for this key
        
        // Step 4: Log successful access
        hipaaCompliance.logAccess(
          response.userId,
          'login',
          'SUCCESS',
          'User logged in successfully'
        );
      } else {
        setError('Invalid credentials');
      }
    } catch (error) {
      setError('Login failed');
    }
  };
  
  return <form onSubmit={handleLogin}>{/* Form fields */}</form>;
}
```

#### Example 3: Masking PHI in Error Messages

```typescript
import { hipaaCompliance } from '@/utils/security';

function PatientSearch() {
  const handleSearch = async (searchTerm: string) => {
    try {
      const results = await searchPatients(searchTerm);
      return results;
    } catch (error) {
      // ❌ WRONG: Exposing PHI in error message
      // console.error(`Search failed for patient: ${searchTerm}`);
      
      // ✅ CORRECT: Mask PHI before logging
      const maskedTerm = hipaaCompliance.maskPHI(searchTerm);
      console.error(`Search failed for patient: ${maskedTerm}`);
      
      // ✅ CORRECT: Check if error message contains PHI
      const errorMessage = error instanceof Error ? error.message : 'Unknown error';
      const safeMessage = hipaaCompliance.isPHI(errorMessage)
        ? 'An error occurred during patient search'
        : errorMessage;
      
      throw new Error(safeMessage);
    }
  };
}
```

### 3.3 Monitoring & Error Tracking

#### LogRocket Integration with PHI Protection

```typescript
import { captureError, trackEvent, identifyUser } from '@/utils/monitoring';

// ✅ CORRECT: Tracking events without PHI
function handlePatientView(patientId: string) {
  trackEvent('Patient Viewed', {
    patientId: patientId, // Only ID, not PHI
    timestamp: new Date().toISOString(),
  });
}

// ✅ CORRECT: Capturing errors with automatic PHI sanitization
function handlePatientUpdate(patientId: string, data: PatientData) {
  try {
    updatePatient(patientId, data);
  } catch (error) {
    // Automatically sanitizes PHI before sending to LogRocket
    captureError(error as Error, {
      context: 'Patient Update',
      patientId: patientId, // Only ID
      // ❌ Don't include: data (contains PHI)
    });
  }
}

// ✅ CORRECT: Identifying user without PHI
function handleUserLogin(user: User) {
  identifyUser(user.id, {
    role: user.role,
    department: user.department,
    // ❌ Don't include: name, email, phone
  });
}
```

### 3.4 Hands-on Lab: Implementing Security Features

**Exercise**: Implement a secure patient data viewer with all security features.

**Requirements**:
1. Authenticate user before showing data
2. Retrieve encrypted patient data
3. Log PHI access for audit
4. Mask PHI in error messages
5. Track user actions without exposing PHI

**Starter Code**:

```typescript
function PatientDataViewer({ patientId }: { patientId: string }) {
  // TODO: Implement secure patient data viewer
  return <div>Implement me!</div>;
}
```

**Solution**: See full implementation in training workshop materials.

---

## Module 4: Incident Response (60 minutes)

### 4.1 Recognizing Security Incidents

#### Common Indicators

| Indicator | Description | Action |
|-----------|-------------|--------|
| **Unauthorized Access** | Unknown logins, failed login spikes | Check logs, reset passwords |
| **Data Exfiltration** | Large data downloads, unusual API calls | Block IP, investigate user |
| **Malware** | Antivirus alerts, system slowdowns | Isolate system, scan |
| **Phishing** | Suspicious emails asking for credentials | Report to security team |
| **DDoS** | Service unavailable, high traffic | Enable DDoS protection |

#### Types of Healthcare Security Incidents

1. **HIPAA Breach** - Unauthorized PHI access/disclosure
2. **Ransomware** - System encryption demands
3. **Insider Threat** - Malicious employee actions
4. **Third-party Breach** - Vendor compromise
5. **Physical Breach** - Stolen devices with PHI

### 4.2 Incident Response Process

#### Step 1: Detection & Reporting

**How to report**:
1. Immediately notify security team: security@clinidesk.com
2. Document what you observed
3. Don't attempt to fix it yourself (preserve evidence)
4. Don't communicate about it publicly

**Incident Report Template**:
```
SECURITY INCIDENT REPORT

Reported By: [Your Name]
Date/Time: [YYYY-MM-DD HH:MM]
Incident Type: [Select one]
- Unauthorized Access
- Data Breach
- Malware
- Phishing
- Other

Description:
[Detailed description of what happened]

Systems Affected:
[List all affected systems]

Data Involved:
[Was PHI involved? If yes, estimate records affected]

Actions Taken:
[What did you do when you discovered it?]
```

#### Step 2: Containment

**Immediate actions** (Security Team):
1. Isolate affected systems
2. Preserve evidence (logs, screenshots)
3. Revoke compromised credentials
4. Block malicious IPs
5. Notify stakeholders

#### Step 3: Investigation

**What to investigate**:
- How did the breach occur?
- What data was accessed?
- Who was responsible?
- When did it start?
- What systems are affected?

**Evidence to collect**:
- System logs
- Access logs
- Network traffic
- User activity
- Database queries

#### Step 4: Remediation

**Fix the vulnerability**:
1. Patch security holes
2. Update credentials
3. Implement additional controls
4. Deploy fixes
5. Test thoroughly

#### Step 5: Recovery

**Restore normal operations**:
1. Verify systems are clean
2. Restore from backups if needed
3. Monitor for anomalies
4. Gradual return to service

#### Step 6: Post-Incident Review

**Lessons learned**:
1. What happened?
2. What worked well?
3. What could be improved?
4. Update incident response plan
5. Additional training needed?

### 4.3 HIPAA Breach Notification

#### When to Notify

**Breach threshold**: Unauthorized access to PHI affecting 500+ individuals

**Notification timeline**:
- **Individuals**: Within 60 days
- **HHS**: Within 60 days (if <500 records) or immediately (if 500+ records)
- **Media**: Within 60 days (if 500+ records)

#### Notification Content

Must include:
1. Brief description of breach
2. Types of PHI involved
3. Steps individuals should take
4. What organization is doing
5. Contact information

### 4.4 Hands-on Lab: Incident Response Simulation

**Scenario**: You discover that a developer accidentally committed an `.env` file with production database credentials to the public GitHub repository.

**Exercise**: Work through the incident response process:

1. **Detection**: How would you discover this?
2. **Reporting**: Who do you notify?
3. **Containment**: What immediate actions?
4. **Investigation**: What do you check?
5. **Remediation**: How do you fix it?
6. **Recovery**: How do you verify safety?
7. **Documentation**: What do you document?

**Discussion**: Review your responses with the group and compare with best practices.

---

## Module 5: Security Testing & QA (60 minutes)

### 5.1 Security Testing in Development

#### Pre-commit Checks

```bash
# Run these before every commit

# 1. Check for secrets
git diff --cached | grep -E "(password|secret|key|token)"

# 2. Run npm audit
npm audit

# 3. Run TypeScript checks
npm run type-check

# 4. Run tests
npm test
```

#### Code Review Checklist

When reviewing code, check for:

- [ ] All user input is sanitized
- [ ] PHI is encrypted in storage
- [ ] Authentication checks are present
- [ ] Authorization is enforced
- [ ] Passwords are validated
- [ ] No hardcoded secrets
- [ ] Error messages don't expose PHI
- [ ] Logging doesn't include PHI
- [ ] Rate limiting is implemented
- [ ] HTTPS is enforced

### 5.2 Automated Security Testing

#### CI/CD Security Pipeline

CliniDeskUI uses GitHub Actions for automated security testing:

```yaml
# .github/workflows/security.yml runs:
- npm audit (dependency vulnerabilities)
- Snyk scan (continuous monitoring)
- TruffleHog (secret scanning)
- HIPAA compliance checks
- Code quality analysis
```

**How to view results**:
1. Go to GitHub Actions tab
2. Check latest workflow run
3. Review security-audit job
4. Address any findings

### 5.3 Manual Security Testing

#### Testing Authentication

```typescript
// Test cases to verify
describe('Authentication Security', () => {
  it('should redirect unauthenticated users', () => {
    // Test that protected pages redirect to login
  });
  
  it('should enforce password strength', () => {
    // Test weak passwords are rejected
  });
  
  it('should rate limit login attempts', () => {
    // Test brute force protection
  });
  
  it('should clear session on logout', () => {
    // Test session data is removed
  });
});
```

#### Testing PHI Protection

```typescript
describe('PHI Protection', () => {
  it('should encrypt PHI in localStorage', () => {
    // Verify stored data is encrypted
    const stored = localStorage.getItem('patient_123');
    expect(stored).not.toContain('John Doe');
  });
  
  it('should mask PHI in error messages', () => {
    // Verify PHI is redacted in errors
  });
  
  it('should log PHI access', () => {
    // Verify audit logs are created
  });
});
```

### 5.4 Hands-on Lab: Security Testing

**Exercise**: Write security tests for a component:

```typescript
function PatientSearch({ onResult }: PatientSearchProps) {
  const [query, setQuery] = useState('');
  
  const handleSearch = () => {
    // Should sanitize input
    // Should rate limit searches
    // Should mask PHI in errors
    searchPatients(query).then(onResult);
  };
  
  return (
    <div>
      <input value={query} onChange={(e) => setQuery(e.target.value)} />
      <button onClick={handleSearch}>Search</button>
    </div>
  );
}
```

**Task**: Write tests to verify:
1. Input is sanitized before search
2. XSS attempts are blocked
3. Rate limiting works
4. PHI is masked in error messages

---

## Module 6: Common Vulnerabilities & Prevention (45 minutes)

### 6.1 OWASP Top 10 for Healthcare

#### 1. Broken Access Control
**Risk**: Users accessing PHI they shouldn't  
**Prevention**: Implement role-based access control, verify permissions on every request

```typescript
// ✅ CORRECT
function PatientDetails({ patientId }: Props) {
  const { user } = useAuth();
  
  // Verify user has permission to view this patient
  if (!canAccessPatient(user, patientId)) {
    return <AccessDenied />;
  }
  
  return <PatientData patientId={patientId} />;
}
```

#### 2. Cryptographic Failures
**Risk**: PHI exposed due to weak/missing encryption  
**Prevention**: Use AES-256, never store PHI unencrypted

```typescript
// ❌ WRONG
localStorage.setItem('patient', JSON.stringify(patientData));

// ✅ CORRECT
secureStorage.setPHI('patient', patientData, 'patient_key');
```

#### 3. Injection
**Risk**: Malicious code execution via user input  
**Prevention**: Sanitize all inputs, use parameterized queries

```typescript
// ❌ WRONG
const query = `SELECT * FROM patients WHERE name = '${userName}'`;

// ✅ CORRECT
const sanitizedName = sanitizeInput(userName);
const query = `SELECT * FROM patients WHERE name = ?`;
```

#### 4. Insecure Design
**Risk**: Security not considered in design phase  
**Prevention**: Security requirements in every user story, threat modeling

#### 5. Security Misconfiguration
**Risk**: Default passwords, exposed debug endpoints  
**Prevention**: Security hardening checklist, regular audits

#### 6. Vulnerable Components
**Risk**: Using libraries with known vulnerabilities  
**Prevention**: Regular `npm audit`, automated Snyk scans

#### 7. Authentication Failures
**Risk**: Weak passwords, no MFA, session hijacking  
**Prevention**: Password policies, rate limiting, secure session management

#### 8. Software and Data Integrity Failures
**Risk**: Untrusted code execution  
**Prevention**: Verify code signatures, use lock files

#### 9. Security Logging and Monitoring Failures
**Risk**: Breaches go undetected  
**Prevention**: Comprehensive logging, real-time monitoring, alerts

#### 10. Server-Side Request Forgery (SSRF)
**Risk**: Attacker causes server to make malicious requests  
**Prevention**: Validate URLs, whitelist allowed domains

### 6.2 Healthcare-Specific Vulnerabilities

#### Medical Device Integration
**Risk**: Compromised medical devices  
**Prevention**: Device authentication, encrypted communication

#### Legacy System Integration
**Risk**: Outdated systems with weak security  
**Prevention**: Network segmentation, API gateway with security controls

#### Third-party Integrations
**Risk**: Vendor breaches  
**Prevention**: Vendor security assessments, data minimization

### 6.3 Hands-on Lab: Vulnerability Hunt

**Exercise**: Review this code and identify vulnerabilities:

```typescript
function AdminPanel() {
  const [patients, setPatients] = useState([]);
  
  useEffect(() => {
    fetch('/api/patients')
      .then(res => res.json())
      .then(setPatients);
  }, []);
  
  const deletePatient = (id: string) => {
    fetch(`/api/patients/${id}`, { method: 'DELETE' });
  };
  
  return (
    <div>
      {patients.map(p => (
        <div key={p.id}>
          {p.name} - {p.ssn}
          <button onClick={() => deletePatient(p.id)}>Delete</button>
        </div>
      ))}
    </div>
  );
}
```

**Vulnerabilities** (find them all):
1. No authentication check
2. No authorization for admin panel
3. No error handling
4. No rate limiting on delete
5. Displaying PHI (name, SSN) without access control
6. No CSRF protection on delete
7. No confirmation before delete
8. No audit logging

---

## Module 7: Continuous Learning (30 minutes)

### 7.1 Security Resources

#### Recommended Reading
- OWASP Top 10: https://owasp.org/www-project-top-ten/
- HIPAA Security Rule: https://www.hhs.gov/hipaa/for-professionals/security/
- NIST Cybersecurity Framework: https://www.nist.gov/cyberframework

#### Online Courses
- OWASP Secure Coding Practices
- HIPAA Compliance Training
- Web Security Academy (PortSwigger)

#### Tools to Learn
- Burp Suite (web vulnerability scanner)
- OWASP ZAP (security testing)
- npm audit (dependency vulnerabilities)

### 7.2 Staying Updated

**Follow these sources**:
- OWASP Blog
- NIST Security Updates
- HHS HIPAA Updates
- GitHub Security Advisories
- npm Security Advisories

**Internal Resources**:
- Security team Slack channel: #security
- Monthly security newsletter
- Quarterly security workshops
- Incident response playbook

### 7.3 Certification Opportunities

Consider pursuing:
- **Certified Information Systems Security Professional (CISSP)**
- **Certified Ethical Hacker (CEH)**
- **HIPAA Security Officer Certification**
- **Healthcare IT Certifications (CHTS, CAHIMS)**

---

## Assessment & Certification

### Knowledge Check Questions

1. **True/False**: Patient names are considered PHI.
2. **Multiple Choice**: What encryption standard does CliniDeskUI use?
   - A) DES
   - B) AES-128
   - C) AES-256
   - D) RSA
3. **True/False**: It's okay to log PHI for debugging purposes.
4. **Short Answer**: What should you do if you discover unencrypted PHI in localStorage?
5. **Code Review**: Identify security issues in a code snippet.

### Practical Assessment

Complete a hands-on project:
1. Build a secure patient registration form
2. Implement encryption for PHI
3. Add authentication and authorization
4. Implement proper error handling
5. Add audit logging
6. Write security tests

### Certification

Upon completion:
- ✅ Pass written assessment (80% required)
- ✅ Complete practical project
- ✅ Participate in incident response drill
- ✅ Receive **CliniDeskUI Security Certification**

**Certificate valid for**: 1 year  
**Renewal**: Annual refresher training required

---

## Appendix

### A. Security Checklist

Print and use for every feature:

```markdown
## Feature Security Checklist

Feature Name: _______________________
Developer: _______________________
Date: _______________________

### Input Validation
- [ ] All user inputs are sanitized
- [ ] Email addresses are validated
- [ ] Passwords meet strength requirements
- [ ] Input length limits are enforced

### Data Protection
- [ ] PHI is encrypted in localStorage
- [ ] Sensitive data uses HTTPS
- [ ] No PHI in console logs
- [ ] No PHI in error messages

### Authentication & Authorization
- [ ] Authentication is required
- [ ] User permissions are checked
- [ ] Session management is secure
- [ ] Rate limiting is implemented

### Error Handling
- [ ] Errors don't expose sensitive info
- [ ] PHI is masked in error messages
- [ ] Errors are logged properly
- [ ] User-friendly error messages

### Compliance
- [ ] PHI access is logged for audit
- [ ] HIPAA requirements are met
- [ ] Privacy policy is followed
- [ ] Data retention policy is followed

### Testing
- [ ] Security tests are written
- [ ] Manual security testing completed
- [ ] Code review performed
- [ ] Penetration testing requested (if needed)

Approved By: _______________________
Date: _______________________
```

### B. Quick Reference: Security Utils

```typescript
// Import
import { 
  encryption, 
  secureStorage, 
  sanitizeInput, 
  isValidEmail, 
  validatePasswordStrength,
  hipaaCompliance,
  rateLimiter 
} from '@/utils/security';

// Encrypt/Decrypt
const encrypted = encryption.encrypt(data, key);
const decrypted = encryption.decrypt(encrypted, key);

// Secure Storage
secureStorage.setPHI('key', data, 'storageKey');
const data = secureStorage.getPHI('key', 'storageKey');
secureStorage.removePHI('key');

// Input Validation
const clean = sanitizeInput(userInput);
const valid = isValidEmail(email);
const { isValid, errors } = validatePasswordStrength(password);

// HIPAA Compliance
const containsPHI = hipaaCompliance.isPHI(text);
const masked = hipaaCompliance.maskPHI(text);
hipaaCompliance.logAccess(userId, resource, action, details);

// Rate Limiting
const allowed = rateLimiter.checkLimit(key, max, window);
```

### C. Incident Response Quick Reference

```
🚨 SECURITY INCIDENT?

1. STOP - Don't panic, don't touch anything
2. REPORT - Email security@clinidesk.com immediately
3. DOCUMENT - Write down what you saw
4. WAIT - Let security team investigate

Emergency Contact: security@clinidesk.com
Phone: 1-800-SECURITY (24/7)
```

---

**Training Program Version**: 1.0  
**Last Updated**: 2025-01-27  
**Next Review**: 2025-04-27  
**Questions?** Contact security@clinidesk.com
