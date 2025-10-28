import { useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { Button } from './ui/button';
import { Badge } from './ui/badge';
import { ScrollArea } from './ui/scroll-area';
import { Avatar, AvatarFallback, AvatarImage } from './ui/avatar';
import { 
  Clock, 
  User, 
  Calendar,
  MessageSquare,
  ChevronRight,
  Activity,
  AlertCircle,
  CheckCircle2,
} from 'lucide-react';
import { cn } from './ui/utils';

interface ActiveSession {
  id: string;
  encounterId: string;
  patientId: string;
  patientName: string;
  patientAvatar?: string;
  encounterType: string;
  startTime: string;
  duration: string;
  status: 'active' | 'waiting' | 'critical';
  lastActivity: string;
  messageCount: number;
  chiefComplaint?: string;
}

interface ActiveSessionsPanelProps {
  onResumeSession?: (sessionId: string, patientId: string) => void;
}

// Export mock sessions so DashboardTab can access patient data
export const mockSessions: ActiveSession[] = [
  {
    id: 'session-1',
    encounterId: 'ENC-2025-10251',
    patientId: 'pat-001',
    patientName: 'Narender Reddy K',
    patientAvatar: undefined,
    encounterType: 'Office Visit',
    startTime: '2025-10-25T09:00:00',
    duration: '45m',
    status: 'active',
    lastActivity: '2 minutes ago',
    messageCount: 12,
    chiefComplaint: 'Fever evaluation',
  },
  {
    id: 'session-2',
    encounterId: 'ENC-2025-10252',
    patientId: 'pat-002',
    patientName: 'Akhil Kolii',
    patientAvatar: undefined,
    encounterType: 'Walk-in',
    startTime: '2025-10-25T09:10:00',
    duration: '30m',
    status: 'waiting',
    lastActivity: '8 minutes ago',
    messageCount: 5,
    chiefComplaint: 'General consultation',
  },
  {
    id: 'session-3',
    encounterId: 'ENC-2025-10253',
    patientId: 'pat-003',
    patientName: 'Sandeep Reddy',
    patientAvatar: undefined,
    encounterType: 'Follow-up',
    startTime: '2025-10-25T09:15:00',
    duration: '25m',
    status: 'active',
    lastActivity: 'Just now',
    messageCount: 8,
    chiefComplaint: 'Post-treatment review',
  },
];

export function ActiveSessionsPanel({ onResumeSession }: ActiveSessionsPanelProps) {
  const [selectedSessionId, setSelectedSessionId] = useState<string | null>(null);

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'active':
        return <Activity className="h-3 w-3" />;
      case 'waiting':
        return <Clock className="h-3 w-3" />;
      case 'critical':
        return <AlertCircle className="h-3 w-3" />;
      default:
        return <CheckCircle2 className="h-3 w-3" />;
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'active':
        return 'bg-green-500/10 text-green-600 border-green-500/20';
      case 'waiting':
        return 'bg-yellow-500/10 text-yellow-600 border-yellow-500/20';
      case 'critical':
        return 'bg-red-500/10 text-red-600 border-red-500/20';
      default:
        return 'bg-gray-500/10 text-gray-600 border-gray-500/20';
    }
  };

  const getInitials = (name: string) => {
    return name
      .split(' ')
      .map(n => n[0])
      .join('')
      .toUpperCase();
  };

  const handleSessionClick = (session: ActiveSession) => {
    setSelectedSessionId(session.id);
    onResumeSession?.(session.id, session.patientId);
  };

  return (
    <Card className="lg:h-[calc(100vh-200px)] h-auto flex flex-col lg:sticky lg:top-6">
      <CardHeader className="pb-3">
        <div className="flex items-center justify-between">
          <CardTitle className="flex items-center gap-2">
            <Activity className="h-5 w-5 text-primary" />
            Active Sessions
          </CardTitle>
          <Badge variant="secondary" className="rounded-full">
            {mockSessions.length}
          </Badge>
        </div>
        <p className="text-xs text-muted-foreground mt-1">
          Ongoing patient encounters
        </p>
      </CardHeader>
      <CardContent className="flex-1 pt-0 pb-4 overflow-hidden">
        <ScrollArea className="h-full lg:h-full max-h-96 lg:max-h-none pr-4">
          <div className="space-y-3">
            {mockSessions.map((session) => (
              <button
                key={session.id}
                onClick={() => handleSessionClick(session)}
                className={cn(
                  "w-full text-left p-3 rounded-lg border transition-all duration-200",
                  "hover:shadow-md hover:border-primary/50",
                  "focus:outline-none focus:ring-2 focus:ring-ring focus:ring-offset-2",
                  selectedSessionId === session.id
                    ? "border-primary bg-primary/5"
                    : "border-border bg-card"
                )}
              >
                <div className="flex items-start gap-3">
                  <Avatar className="h-10 w-10 border-2 border-background">
                    {session.patientAvatar ? (
                      <AvatarImage src={session.patientAvatar} />
                    ) : null}
                    <AvatarFallback className="text-xs">
                      {getInitials(session.patientName)}
                    </AvatarFallback>
                  </Avatar>
                  
                  <div className="flex-1 min-w-0">
                    <div className="flex items-start justify-between gap-2 mb-1">
                      <div className="flex-1 min-w-0">
                        <h4 className="font-medium truncate">
                          {session.patientName}
                        </h4>
                        <p className="text-xs text-muted-foreground">
                          {session.encounterType}
                        </p>
                      </div>
                      <Badge 
                        variant="outline" 
                        className={cn("text-xs gap-1 capitalize", getStatusColor(session.status))}
                      >
                        {getStatusIcon(session.status)}
                        {session.status}
                      </Badge>
                    </div>
                    
                    {session.chiefComplaint && (
                      <p className="text-xs text-muted-foreground mb-2 line-clamp-1">
                        {session.chiefComplaint}
                      </p>
                    )}
                    
                    <div className="flex items-center gap-3 text-xs text-muted-foreground">
                      <div className="flex items-center gap-1">
                        <Clock className="h-3 w-3" />
                        <span>{session.duration}</span>
                      </div>
                      <div className="flex items-center gap-1">
                        <MessageSquare className="h-3 w-3" />
                        <span>{session.messageCount}</span>
                      </div>
                      <div className="flex items-center gap-1">
                        <Calendar className="h-3 w-3" />
                        <span>{session.lastActivity}</span>
                      </div>
                    </div>
                    
                    <div className="flex items-center justify-between mt-2 pt-2 border-t">
                      <span className="text-xs text-muted-foreground">
                        {session.encounterId}
                      </span>
                      <ChevronRight className="h-4 w-4 text-muted-foreground" />
                    </div>
                  </div>
                </div>
              </button>
            ))}
            
            {mockSessions.length === 0 && (
              <div className="text-center py-8">
                <Activity className="h-12 w-12 mx-auto text-muted-foreground/50 mb-3" />
                <p className="text-sm text-muted-foreground mb-1">
                  No active sessions
                </p>
                <p className="text-xs text-muted-foreground">
                  Start a new patient encounter to begin
                </p>
              </div>
            )}
          </div>
        </ScrollArea>
      </CardContent>
    </Card>
  );
}
