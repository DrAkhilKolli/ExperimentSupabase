import React, { createContext, useContext, useState, ReactNode } from 'react';

export interface Patient {
  id: string;
  name: string;
  dateOfBirth: string;
  gender: string;
  mrn: string;
  photoUrl?: string;
}

export interface Session {
  id: string;
  patientId: string;
  patientName: string;
  startTime: string;
  encounterType: string;
}

export interface ChatMessage {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: string;
  resources?: FHIRResource[];
}

export interface FHIRResource {
  resourceType: 'Medication' | 'Condition' | 'Observation';
  id: string;
  data: any;
}

interface PatientContextType {
  selectedPatient: Patient | null;
  currentSession: Session | null;
  chatMessages: ChatMessage[];
  sessions: Session[];
  selectPatient: (patient: Patient) => void;
  startNewSession: (encounterType: string) => void;
  resumeSession: (sessionId: string, patient: Patient, encounterType?: string) => void;
  closeSession: () => void;
  addMessage: (message: ChatMessage) => void;
  updateResource: (resourceId: string, data: any) => void;
  queryPatientData: (dataType: string) => void;
}

const PatientContext = createContext<PatientContextType | undefined>(undefined);

export function PatientProvider({ children }: { children: ReactNode }) {
  const [selectedPatient, setSelectedPatient] = useState<Patient | null>(null);
  const [currentSession, setCurrentSession] = useState<Session | null>(null);
  const [chatMessages, setChatMessages] = useState<ChatMessage[]>([]);
  const [sessions, setSessions] = useState<Session[]>([]);
  // Store chat messages per session
  const [sessionMessages, setSessionMessages] = useState<Record<string, ChatMessage[]>>({});

  const selectPatient = (patient: Patient) => {
    setSelectedPatient(patient);
  };

  const startNewSession = (encounterType: string) => {
    if (!selectedPatient) return;
    
    const newSession: Session = {
      id: `session-${Date.now()}`,
      patientId: selectedPatient.id,
      patientName: selectedPatient.name,
      startTime: new Date().toISOString(),
      encounterType,
    };
    
    setCurrentSession(newSession);
    setSessions(prev => [newSession, ...prev]);
    setChatMessages([]);
    // Initialize empty messages for new session
    setSessionMessages(prev => ({ ...prev, [newSession.id]: [] }));
  };

  const resumeSession = (sessionId: string, patient: Patient, encounterType?: string) => {
    // Find the session in existing sessions
    const existingSession = sessions.find(s => s.id === sessionId);
    
    if (existingSession) {
      // Resume existing session from our state
      setSelectedPatient(patient);
      setCurrentSession(existingSession);
      setChatMessages(sessionMessages[sessionId] || []);
    } else {
      // This is a session from the Active Sessions list (mock data)
      // Create it as a new session in our state
      const newSession: Session = {
        id: sessionId,
        patientId: patient.id,
        patientName: patient.name,
        startTime: new Date().toISOString(),
        encounterType: encounterType || 'Active Session',
      };
      
      setSelectedPatient(patient);
      setCurrentSession(newSession);
      setSessions(prev => [newSession, ...prev]);
      
      // Load any existing messages for this session (or start empty)
      const messages = sessionMessages[sessionId] || [];
      setChatMessages(messages);
      setSessionMessages(prev => ({ ...prev, [sessionId]: messages }));
    }
  };

  const closeSession = () => {
    setCurrentSession(null);
    setSelectedPatient(null);
    setChatMessages([]);
  };

  const addMessage = (message: ChatMessage) => {
    setChatMessages(prev => [...prev, message]);
    // Also store in session-specific messages
    if (currentSession) {
      setSessionMessages(prev => ({
        ...prev,
        [currentSession.id]: [...(prev[currentSession.id] || []), message]
      }));
    }
  };

  const updateResource = (resourceId: string, data: any) => {
    setChatMessages(prev => prev.map(msg => ({
      ...msg,
      resources: msg.resources?.map(res => 
        res.id === resourceId ? { ...res, data } : res
      ),
    })));
  };

  const queryPatientData = (dataType: string) => {
    if (!selectedPatient || !currentSession) return;

    // Map data types to user-friendly query text
    const queryMap: Record<string, string> = {
      'patient-info': 'Show me the patient information',
      'medications': 'Show me all medications',
      'conditions': 'Show me all conditions and diagnoses',
      'allergies': 'Show me all allergies',
      'observations': 'Show me recent observations and vitals',
      'lab-results': 'Show me lab results',
      'immunizations': 'Show me immunization history',
      'procedures': 'Show me procedures',
      'care-plans': 'Show me care plans',
      'encounters': 'Show me encounter history',
      'documents': 'Show me clinical documents',
      'care-team': 'Show me the care team',
      'organizations': 'Show me associated organizations',
    };

    const queryText = queryMap[dataType] || `Show me ${dataType}`;
    
    // Create a user message
    const userMessage: ChatMessage = {
      id: `msg-${Date.now()}`,
      role: 'user',
      content: queryText,
      timestamp: new Date().toISOString(),
    };

    addMessage(userMessage);
  };

  return (
    <PatientContext.Provider value={{
      selectedPatient,
      currentSession,
      chatMessages,
      sessions,
      selectPatient,
      startNewSession,
      resumeSession,
      closeSession,
      addMessage,
      updateResource,
      queryPatientData,
    }}>
      {children}
    </PatientContext.Provider>
  );
}

export function usePatient() {
  const context = useContext(PatientContext);
  if (context === undefined) {
    throw new Error('usePatient must be used within a PatientProvider');
  }
  return context;
}
