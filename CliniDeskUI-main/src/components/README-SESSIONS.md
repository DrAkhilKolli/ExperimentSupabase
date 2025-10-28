# Patient Sessions Architecture

## Overview
This document explains how the different patient-related views work and their isolation.

## Three Distinct Views

### 1. PatientsTab (Main Patient List)
- **Location**: `/components/tabs/PatientsTab.tsx`
- **Access**: Default view when clicking "Patients" tab
- **Purpose**: Browse and search all patients
- **Behavior**: 
  - Shows table of all patients
  - Static view unaffected by sessions
  - Clicking "Open Chart" on a patient opens PatientChatPage
- **My Assistant**: Opens DashboardAIChat in read-only mode for queries

### 2. PatientChatPage (Individual Patient Chat)
- **Location**: `/components/PatientChatPage.tsx`
- **Access**: Click "Open Chart" on any patient in PatientsTab
- **Purpose**: Chat interface for individual patient with FHIR data
- **Behavior**:
  - All prompts and interactions only affect THIS patient's page
  - Has canvas editor for FHIR resources (medications, conditions, etc.)
  - Completely isolated from other patients and sessions
  - Each patient has their own conversation history
- **My Assistant**: Patient-specific AI assistant with FHIR context

### 3. Patient Assistant Sessions (Analytics & Lists)
- **Location**: `/components/PatientAssistantSession.tsx`
- **Access**: 
  - Sidebar → "My Sessions" button (shows sessions panel)
  - Sidebar → "New Session" button (creates new session)
  - My Assistant Tools in Patients tab (creates new session)
- **Purpose**: Create filtered patient lists, charts, tables, and analytics
- **Behavior**:
  - **Each session is completely isolated**
  - Widgets in one session don't affect other sessions
  - Tools available: Create List, Create Table, Create Cards, Create Chart
  - Sessions can be shared, renamed, archived, or deleted
  - All data auto-saves per session

## Data Flow

```
Patients Tab (Main List)
├── My Assistant → Creates NEW session
├── Open Chart → Opens PatientChatPage (isolated per patient)
└── Static patient list (unaffected by sessions)

My Sessions (Sidebar)
├── Shows all sessions
├── Each session is isolated
├── Create/Share/Rename/Archive/Delete
└── Widgets belong to specific session

PatientChatPage
├── Patient-specific chat
├── FHIR resource canvas
├── Isolated from other patients
└── Own conversation history
```

## Key Points

1. **Isolation is Critical**:
   - PatientsTab = Static view
   - PatientChatPage = Per-patient isolation
   - Patient Assistant Sessions = Per-session isolation

2. **When to Create New Session**:
   - Using Tools in My Assistant (Patients tab context)
   - Clicking "New Session" in sidebar
   - Want to create new analytics view

3. **Session Management**:
   - Context: `/contexts/PatientAssistantContext.tsx`
   - Storage: localStorage (auto-save)
   - Operations: CRUD + Share + Archive

4. **Sessions Panel**:
   - Left sidebar when in sessions view
   - Shows Active/Archived tabs
   - Click session to open it
   - Three-dot menu for actions

## Usage Examples

### Example 1: Analyze ICU Patients
1. Click "My Sessions" in sidebar
2. Click "New Session"
3. Select "Create List" tool
4. Enter query: "Show ICU patients with critical status"
5. Generate → Creates isolated list in this session
6. Can create more widgets in same session
7. Rename session to "ICU Monitoring"

### Example 2: Individual Patient Care
1. From PatientsTab, click patient "John Doe"
2. Opens PatientChatPage with John's FHIR data
3. Chat with AI about John's medications
4. Edit John's condition in canvas
5. All changes only affect John's page
6. Other patients unaffected

### Example 3: Multiple Analytics Sessions
1. Session 1: "Diabetes Patients" - List + Chart
2. Session 2: "Monthly Admissions" - Table + Chart  
3. Session 3: "Lab Results Pending" - Table
4. Each maintains own data and widgets
5. Can share Session 1 with colleague
6. Archive Session 2 when done

## Component Hierarchy

```
App.tsx
├── PatientAssistantProvider (Context)
├── HomePage
│   ├── PatientsTab (when activeTab === 'patients' && no session)
│   ├── PatientAssistantSessionsPanel (when showSessionsPanel)
│   └── PatientAssistantSession (when showPatientAssistant)
└── PatientChatPage (when individual patient selected)
```
