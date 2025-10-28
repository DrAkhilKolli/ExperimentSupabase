# API Documentation

This document outlines the API structure and interfaces for CliniDeskUI. Currently, the application uses mock data, but this documentation serves as a blueprint for future backend integration.

## Overview

CliniDeskUI is designed to integrate with healthcare backend systems following FHIR (Fast Healthcare Interoperability Resources) standards where applicable.

## Authentication API

### Login
```typescript
POST /api/auth/login
Content-Type: application/json

{
  "email": "doctor@example.com",
  "password": "securepassword"
}

Response:
{
  "success": true,
  "data": {
    "token": "jwt_token_here",
    "practitioner": {
      "id": "prac-001",
      "name": "Dr. Sarah Johnson",
      "role": "General Practitioner",
      "email": "doctor@example.com"
    }
  }
}
```

### Logout
```typescript
POST /api/auth/logout
Authorization: Bearer {token}

Response:
{
  "success": true,
  "message": "Logged out successfully"
}
```

## Patient Management API

### Get Patients
```typescript
GET /api/patients?page=1&limit=10&search=query
Authorization: Bearer {token}

Response:
{
  "success": true,
  "data": {
    "patients": [
      {
        "id": "pat-001",
        "name": "John Doe",
        "age": 35,
        "gender": "Male",
        "dateOfBirth": "1988-05-15",
        "contactInfo": {
          "phone": "+1234567890",
          "email": "john.doe@example.com"
        },
        "medicalHistory": [...],
        "currentConditions": [...],
        "allergies": [...],
        "medications": [...]
      }
    ],
    "pagination": {
      "currentPage": 1,
      "totalPages": 5,
      "totalCount": 50
    }
  }
}
```

### Get Patient by ID
```typescript
GET /api/patients/{patientId}
Authorization: Bearer {token}

Response:
{
  "success": true,
  "data": {
    "id": "pat-001",
    "name": "John Doe",
    "age": 35,
    "gender": "Male",
    "dateOfBirth": "1988-05-15",
    "contactInfo": {...},
    "medicalHistory": [...],
    "currentConditions": [...],
    "allergies": [...],
    "medications": [...],
    "appointments": [...],
    "consultationHistory": [...]
  }
}
```

### Create Patient
```typescript
POST /api/patients
Authorization: Bearer {token}
Content-Type: application/json

{
  "name": "Jane Smith",
  "dateOfBirth": "1990-03-20",
  "gender": "Female",
  "contactInfo": {
    "phone": "+1234567891",
    "email": "jane.smith@example.com"
  },
  "emergencyContact": {...},
  "insurance": {...}
}

Response:
{
  "success": true,
  "data": {
    "id": "pat-002",
    "name": "Jane Smith",
    ...
  }
}
```

## Dashboard Widgets API

### Get Dashboard Layout
```typescript
GET /api/dashboard/layout
Authorization: Bearer {token}

Response:
{
  "success": true,
  "data": {
    "layout": {
      "lg": [
        {"i": "widget-1", "x": 0, "y": 0, "w": 6, "h": 3},
        {"i": "widget-2", "x": 6, "y": 0, "w": 6, "h": 3}
      ]
    },
    "widgets": [
      {
        "id": "widget-1",
        "type": "stats",
        "title": "Quick Stats",
        "data": {...}
      }
    ]
  }
}
```

### Save Dashboard Layout
```typescript
POST /api/dashboard/layout
Authorization: Bearer {token}
Content-Type: application/json

{
  "layout": {...},
  "widgets": [...]
}

Response:
{
  "success": true,
  "message": "Layout saved successfully"
}
```

### Create AI Widget
```typescript
POST /api/dashboard/widgets/generate
Authorization: Bearer {token}
Content-Type: application/json

{
  "prompt": "Create a chart showing patient demographics",
  "type": "chart",
  "context": "dashboard"
}

Response:
{
  "success": true,
  "data": {
    "id": "widget-ai-001",
    "type": "chart",
    "title": "Patient Demographics",
    "data": {
      "chartType": "bar",
      "categories": ["0-18", "19-35", "36-50", "51-65", "65+"],
      "series": [...]
    }
  }
}
```

## AI Assistant API

### Chat with AI
```typescript
POST /api/ai/chat
Authorization: Bearer {token}
Content-Type: application/json

{
  "message": "Show me today's patient appointments",
  "sessionId": "session-001",
  "context": {
    "currentTab": "dashboard",
    "patientId": "pat-001" // optional
  }
}

Response:
{
  "success": true,
  "data": {
    "message": "Here are today's appointments:",
    "type": "text",
    "component": null, // or widget data if AI generates a component
    "actions": [
      {
        "type": "navigate",
        "target": "calendar"
      }
    ]
  }
}
```

### Get AI Sessions
```typescript
GET /api/ai/sessions
Authorization: Bearer {token}

Response:
{
  "success": true,
  "data": {
    "sessions": [
      {
        "id": "session-001",
        "name": "General Consultation",
        "patientId": "pat-001",
        "createdAt": "2025-10-27T10:30:00Z",
        "lastActivity": "2025-10-27T11:15:00Z",
        "messageCount": 15
      }
    ]
  }
}
```

## Calendar API

### Get Appointments
```typescript
GET /api/appointments?startDate=2025-10-27&endDate=2025-11-03
Authorization: Bearer {token}

Response:
{
  "success": true,
  "data": {
    "appointments": [
      {
        "id": "apt-001",
        "patientId": "pat-001",
        "patientName": "John Doe",
        "date": "2025-10-27",
        "time": "09:00",
        "duration": 30,
        "type": "consultation",
        "status": "scheduled",
        "notes": "Regular checkup"
      }
    ]
  }
}
```

### Create Appointment
```typescript
POST /api/appointments
Authorization: Bearer {token}
Content-Type: application/json

{
  "patientId": "pat-001",
  "date": "2025-10-28",
  "time": "14:00",
  "duration": 30,
  "type": "consultation",
  "notes": "Follow-up appointment"
}

Response:
{
  "success": true,
  "data": {
    "id": "apt-002",
    "patientId": "pat-001",
    ...
  }
}
```

## Workflow API

### Get Workflows
```typescript
GET /api/workflows
Authorization: Bearer {token}

Response:
{
  "success": true,
  "data": {
    "workflows": [
      {
        "id": "wf-001",
        "name": "Patient Admission",
        "description": "Streamlined patient admission process",
        "status": "active",
        "steps": [
          {
            "id": "step-1",
            "name": "Patient Registration",
            "type": "form",
            "required": true
          }
        ],
        "metrics": {
          "completionRate": 95,
          "avgDuration": "15 min"
        }
      }
    ]
  }
}
```

## Analytics API

### Get Dashboard Metrics
```typescript
GET /api/analytics/metrics?period=week
Authorization: Bearer {token}

Response:
{
  "success": true,
  "data": {
    "metrics": [
      {
        "name": "activePatients",
        "value": 150,
        "change": "+5%",
        "period": "week"
      },
      {
        "name": "appointments",
        "value": 85,
        "change": "+12%",
        "period": "week"
      }
    ],
    "charts": [
      {
        "type": "line",
        "title": "Patient Visits Trend",
        "data": [...]
      }
    ]
  }
}
```

## Error Handling

All API endpoints follow a consistent error response format:

```typescript
{
  "success": false,
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Invalid input data",
    "details": {
      "field": "email",
      "issue": "Invalid email format"
    }
  }
}
```

### Common Error Codes
- `AUTHENTICATION_ERROR`: Invalid or expired token
- `AUTHORIZATION_ERROR`: Insufficient permissions
- `VALIDATION_ERROR`: Invalid input data
- `NOT_FOUND`: Resource not found
- `RATE_LIMIT_EXCEEDED`: Too many requests
- `INTERNAL_ERROR`: Server error

## Rate Limiting

API endpoints are rate-limited to ensure system stability:
- Authentication endpoints: 5 requests per minute
- Data retrieval endpoints: 100 requests per minute
- Data modification endpoints: 50 requests per minute
- AI chat endpoints: 20 requests per minute

## WebSocket Events

For real-time updates:

```typescript
// Connect to WebSocket
const ws = new WebSocket('wss://api.clinideskui.com/ws?token=jwt_token');

// Listen for events
ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  switch (data.type) {
    case 'NEW_APPOINTMENT':
      // Handle new appointment
      break;
    case 'PATIENT_UPDATE':
      // Handle patient data update
      break;
    case 'AI_RESPONSE':
      // Handle AI assistant response
      break;
  }
};
```

## Data Models

### Patient
```typescript
interface Patient {
  id: string;
  name: string;
  dateOfBirth: string;
  gender: 'Male' | 'Female' | 'Other';
  contactInfo: {
    phone: string;
    email: string;
    address: Address;
  };
  emergencyContact: EmergencyContact;
  insurance: InsuranceInfo;
  medicalHistory: MedicalHistory[];
  allergies: Allergy[];
  medications: Medication[];
  currentConditions: Condition[];
}
```

### Appointment
```typescript
interface Appointment {
  id: string;
  patientId: string;
  practitionerId: string;
  date: string;
  time: string;
  duration: number;
  type: 'consultation' | 'procedure' | 'followup' | 'emergency';
  status: 'scheduled' | 'confirmed' | 'cancelled' | 'completed';
  notes?: string;
  location?: string;
}
```

### Dashboard Widget
```typescript
interface DashboardWidget {
  id: string;
  type: 'chart' | 'table' | 'stats' | 'list' | 'card';
  title: string;
  data: any;
  position: {
    x: number;
    y: number;
    width: number;
    height: number;
  };
  isPinned: boolean;
  createdAt: string;
  updatedAt: string;
}
```

## Security

### Authentication
- JWT tokens with 24-hour expiration
- Refresh token mechanism for seamless user experience
- Secure token storage recommendations

### Authorization
- Role-based access control (RBAC)
- Fine-grained permissions for different healthcare roles
- API endpoint protection based on user roles

### Data Protection
- All patient data encrypted at rest and in transit
- HIPAA-compliant data handling
- Audit logging for all data access and modifications
- Data retention and deletion policies

This API documentation will evolve as the backend implementation develops. For the current mock implementation, refer to the context files in `src/contexts/` for data structures and expected behaviors.