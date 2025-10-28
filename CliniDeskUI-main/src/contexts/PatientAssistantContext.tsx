import { createContext, useContext, useState, ReactNode, useEffect } from 'react';

export interface AssistantSession {
  id: string;
  name: string;
  createdAt: string;
  updatedAt: string;
  isArchived: boolean;
  widgets: any[];
}

interface PatientAssistantContextType {
  sessions: AssistantSession[];
  currentSessionId: string | null;
  createSession: (name?: string) => AssistantSession;
  deleteSession: (id: string) => void;
  archiveSession: (id: string) => void;
  renameSession: (id: string, newName: string) => void;
  selectSession: (id: string) => void;
  getCurrentSession: () => AssistantSession | null;
  updateSessionWidgets: (id: string, widgets: any[]) => void;
  closeSession: () => void;
}

const PatientAssistantContext = createContext<PatientAssistantContextType | undefined>(undefined);

const STORAGE_KEY = 'patient-assistant-sessions';

export function PatientAssistantProvider({ children }: { children: ReactNode }) {
  const [sessions, setSessions] = useState<AssistantSession[]>(() => {
    try {
      const saved = localStorage.getItem(STORAGE_KEY);
      return saved ? JSON.parse(saved) : [];
    } catch {
      return [];
    }
  });
  const [currentSessionId, setCurrentSessionId] = useState<string | null>(null);

  // Auto-save sessions
  useEffect(() => {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(sessions));
    } catch (error) {
      console.error('Failed to save sessions:', error);
    }
  }, [sessions]);

  const createSession = (name?: string): AssistantSession => {
    const newSession: AssistantSession = {
      id: `session-${Date.now()}`,
      name: name || `New Session ${sessions.length + 1}`,
      createdAt: new Date().toISOString(),
      updatedAt: new Date().toISOString(),
      isArchived: false,
      widgets: [],
    };
    
    setSessions(prev => [newSession, ...prev]);
    setCurrentSessionId(newSession.id);
    return newSession;
  };

  const deleteSession = (id: string) => {
    setSessions(prev => prev.filter(s => s.id !== id));
    if (currentSessionId === id) {
      setCurrentSessionId(null);
    }
  };

  const archiveSession = (id: string) => {
    setSessions(prev =>
      prev.map(s => s.id === id ? { ...s, isArchived: !s.isArchived, updatedAt: new Date().toISOString() } : s)
    );
  };

  const renameSession = (id: string, newName: string) => {
    setSessions(prev =>
      prev.map(s => s.id === id ? { ...s, name: newName, updatedAt: new Date().toISOString() } : s)
    );
  };

  const selectSession = (id: string) => {
    setCurrentSessionId(id);
  };

  const getCurrentSession = (): AssistantSession | null => {
    return sessions.find(s => s.id === currentSessionId) || null;
  };

  const updateSessionWidgets = (id: string, widgets: any[]) => {
    setSessions(prev =>
      prev.map(s => s.id === id ? { ...s, widgets, updatedAt: new Date().toISOString() } : s)
    );
  };

  const closeSession = () => {
    setCurrentSessionId(null);
  };

  return (
    <PatientAssistantContext.Provider
      value={{
        sessions,
        currentSessionId,
        createSession,
        deleteSession,
        archiveSession,
        renameSession,
        selectSession,
        getCurrentSession,
        updateSessionWidgets,
        closeSession,
      }}
    >
      {children}
    </PatientAssistantContext.Provider>
  );
}

export function usePatientAssistant() {
  const context = useContext(PatientAssistantContext);
  if (!context) {
    throw new Error('usePatientAssistant must be used within PatientAssistantProvider');
  }
  return context;
}
