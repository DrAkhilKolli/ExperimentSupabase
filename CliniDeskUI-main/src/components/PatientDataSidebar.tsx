import { useState } from 'react';
import { usePatient } from '../contexts/PatientContext';
import {
  SidebarGroup,
  SidebarGroupLabel,
  SidebarGroupContent,
  SidebarMenu,
  SidebarMenuItem,
  SidebarMenuButton,
} from './ui/sidebar';
import {
  User,
  Pill,
  Heart,
  AlertCircle,
  Activity,
  FileText,
  TestTube,
  Syringe,
  Stethoscope,
  CalendarClock,
  FileCheck,
  Clock,
  MessageSquare,
  Building2,
  Users,
  Clipboard,
} from 'lucide-react';
import { Separator } from './ui/separator';
import { Badge } from './ui/badge';

interface PatientDataSidebarProps {
  onToolSelect?: (tool: string) => void;
}

// Patient Data Tools (Quick Access)
const patientDataTools = [
  { id: 'patient-info', label: 'Patient Info', icon: User },
  { id: 'medications', label: 'Medications', icon: Pill },
  { id: 'conditions', label: 'Conditions', icon: Heart },
  { id: 'allergies', label: 'Allergies', icon: AlertCircle },
  { id: 'observations', label: 'Observations', icon: Activity },
  { id: 'lab-results', label: 'Lab Results', icon: TestTube },
  { id: 'immunizations', label: 'Immunizations', icon: Syringe },
  { id: 'procedures', label: 'Procedures', icon: Stethoscope },
  { id: 'care-plans', label: 'Care Plans', icon: FileCheck },
  { id: 'encounters', label: 'Encounters', icon: CalendarClock },
  { id: 'documents', label: 'Documents', icon: FileText },
  { id: 'care-team', label: 'Care Team', icon: Users },
  { id: 'organizations', label: 'Organizations', icon: Building2 },
];

// Mock sessions data (this would come from your backend/context in a real app)
const mockPatientSessions = [
  {
    id: 'session-001',
    encounterType: 'General Consultation',
    date: '2024-01-15',
    duration: '45 min',
    messageCount: 12,
  },
  {
    id: 'session-002',
    encounterType: 'Follow-up Visit',
    date: '2024-01-10',
    duration: '30 min',
    messageCount: 8,
  },
  {
    id: 'session-003',
    encounterType: 'Annual Checkup',
    date: '2024-01-05',
    duration: '60 min',
    messageCount: 15,
  },
];

export function PatientDataSidebar({ onToolSelect }: PatientDataSidebarProps) {
  const { selectedPatient, currentSession, sessions, queryPatientData } = usePatient();
  const [selectedTool, setSelectedTool] = useState<string | null>(null);

  const handleToolClick = (toolId: string) => {
    setSelectedTool(toolId);
    onToolSelect?.(toolId);
    
    // Trigger the query to fetch and display patient data in chat
    queryPatientData(toolId);
  };

  if (!selectedPatient) {
    return null;
  }

  return (
    <>
      {/* Patient Data Section */}
      <SidebarGroup>
        <SidebarGroupLabel>Patient Data</SidebarGroupLabel>
        <SidebarGroupContent>
          <SidebarMenu>
            {patientDataTools.map((tool) => {
              const IconComponent = tool.icon;
              return (
                <SidebarMenuItem key={tool.id}>
                  <SidebarMenuButton
                    isActive={selectedTool === tool.id}
                    onClick={() => handleToolClick(tool.id)}
                    tooltip={tool.label}
                  >
                    <IconComponent className="h-4 w-4" />
                    <span>{tool.label}</span>
                  </SidebarMenuButton>
                </SidebarMenuItem>
              );
            })}
          </SidebarMenu>
        </SidebarGroupContent>
      </SidebarGroup>

      <Separator />

      {/* Sessions (Encounters) Section */}
      <SidebarGroup>
        <div className="flex items-center justify-between px-2">
          <SidebarGroupLabel>Sessions (Encounters)</SidebarGroupLabel>
          <Badge variant="secondary" className="rounded-full h-5 w-5 p-0 flex items-center justify-center text-xs">
            {sessions.length}
          </Badge>
        </div>
        <SidebarGroupContent>
          <SidebarMenu>
            {sessions.length > 0 ? (
              sessions.slice(0, 10).map((session) => (
                <SidebarMenuItem key={session.id}>
                  <SidebarMenuButton
                    isActive={currentSession?.id === session.id}
                    tooltip={`${session.encounterType} - ${new Date(session.startTime).toLocaleDateString()}`}
                    className="h-auto py-3"
                  >
                    <MessageSquare className="h-4 w-4 shrink-0" />
                    <div className="flex-1 min-w-0 text-left">
                      <div className="truncate">{session.encounterType}</div>
                      <div className="text-xs text-muted-foreground truncate">
                        {new Date(session.startTime).toLocaleDateString()}
                      </div>
                      <div className="flex items-center gap-2 text-xs text-muted-foreground mt-1">
                        <div className="flex items-center gap-1">
                          <Clock className="h-3 w-3" />
                          {calculateDuration(session.startTime)}
                        </div>
                      </div>
                    </div>
                  </SidebarMenuButton>
                </SidebarMenuItem>
              ))
            ) : (
              <div className="px-2 py-4 text-center">
                <p className="text-xs text-muted-foreground">
                  No previous sessions
                </p>
              </div>
            )}
          </SidebarMenu>
        </SidebarGroupContent>
      </SidebarGroup>
    </>
  );
}

// Helper function to calculate duration
function calculateDuration(startTime: string): string {
  const start = new Date(startTime);
  const now = new Date();
  const diffMs = now.getTime() - start.getTime();
  const diffMins = Math.floor(diffMs / 60000);
  
  if (diffMins < 60) {
    return `${diffMins} min`;
  } else {
    const hours = Math.floor(diffMins / 60);
    const mins = diffMins % 60;
    return `${hours}h ${mins}m`;
  }
}
