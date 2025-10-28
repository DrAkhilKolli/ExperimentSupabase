# CliniDesk AI - Healthcare Agentic AI Chat Interface

A ChatGPT-style conversational interface for healthcare practitioners, integrated with FHIR-MCP server supporting 140+ FHIR resources and real-time WebSocket updates.

## Architecture

### Chat-First Design
- **Home Interface**: ChatGPT-style conversational UI where practitioners interact with AI
- **Patient Sessions**: Dedicated chat sessions for patient-specific FHIR data
- **Embedded Components**: Dashboard widgets appear as interactive cards within chat responses

### Key Features

#### 🤖 AI Chat Interface
- Natural language interaction for all healthcare tasks
- Embedded dashboard components in chat responses
- Suggested prompts for quick access to common tasks
- Tools menu for FHIR resources, MCP server, and clinical decision support

#### 🏥 Patient Management
- Patient selection launches isolated sessions
- Each encounter becomes a separate chat session
- Access to patient-specific FHIR data in conversation
- Inline editing of FHIR resources via Canvas editor

#### 📊 Dynamic Components
Chat responses can include:
- **Dashboard**: Active cases, tasks, appointments, messages
- **Patient List**: Search and select patients
- **Calendar**: Appointments and schedule
- **Workflows**: Clinical tasks and protocols
- **Billing**: Claims and billing information

#### 🔌 MCP Server Integration
- **FHIR-MCP Server**: 140+ FHIR resources
- **WebSocket**: Real-time updates
- **Terminology Services**: SNOMED CT, LOINC, RxNorm
- **Status Monitoring**: Live connection status in header

#### ✏️ Canvas Editor
ChatGPT-style inline editing for FHIR resources:
- Medications
- Conditions
- Observations
- Care Plans
- And more...

## Components

### Main Components
- `HomePage.tsx` - ChatGPT-style main interface
- `PatientChatPage.tsx` - Patient-specific chat sessions
- `AppSidebar.tsx` - Collapsible sidebar with sessions
- `CanvasEditor.tsx` - Inline FHIR resource editor

### Supporting Components
- `ToolsMenu.tsx` - Quick access to dashboard features
- `MCPStatus.tsx` - MCP server and WebSocket status
- `ChatMessage.tsx` - Individual chat messages with FHIR resources

### Tab Components (Embedded)
- `DashboardTab.tsx` - Overview widgets
- `PatientsTab.tsx` - Patient search and management
- `CalendarTab.tsx` - Appointments and schedule
- `WorkflowsTab.tsx` - Clinical workflows
- `BillingTab.tsx` - Billing information

## User Flow

1. **Login** → Practitioner authentication
2. **Home Chat** → AI assistant for general queries
3. **Select Patient** → Launch patient-specific session
4. **Chat with Context** → AI with access to patient FHIR data
5. **Edit Resources** → Canvas editor for inline modifications
6. **Close Session** → Return to home chat

## Status Management

### Practitioner Availability
- **Check-in/Checkout Toggle** in sidebar footer
- Online (green) / Offline (red) indicator
- One-click status updates

### MCP Server Status
- FHIR-MCP Server connection
- WebSocket real-time updates
- Terminology service availability
- Resource count display

## Technology Stack

- **React** + **TypeScript**
- **Tailwind CSS** for styling
- **shadcn/ui** component library
- **FHIR-MCP Server** for healthcare data
- **WebSocket** for real-time updates
- **Context API** for state management

## Chat Capabilities

The AI assistant can:
- Show dashboard overview
- Search and display patients
- View calendar and appointments
- Manage clinical workflows
- Review billing information
- Search FHIR resources
- Access clinical decision support
- Check MCP server status
- And more via natural language

## Next Steps

- [ ] Connect to real FHIR-MCP server
- [ ] Implement WebSocket real-time updates
- [ ] Add voice input (microphone button)
- [ ] Add file attachments for medical documents
- [ ] Implement conversation history
- [ ] Add multi-modal support (images, PDFs)
- [ ] Integrate clinical decision support tools
- [ ] Add FHIR resource validation
- [ ] Implement audit logging
- [ ] Add conversation export functionality

---

**Note**: This is a prototype interface. Verify all clinical information and do not use for production healthcare without proper validation, security, and compliance measures.
