import { useState, useEffect, useRef } from 'react';
import { Button } from './ui/button';
import { 
  LayoutGrid,
  Users,
  Calendar as CalendarIcon,
  Workflow,
  CreditCard,
  Mail,
  Bell,
  Sparkles,
  ChevronLeft,
} from 'lucide-react';
import { NavigationTabs } from './NavigationTabs';
import { Tabs, TabsList, TabsTrigger } from './ui/tabs';
import { DashboardTab } from './tabs/DashboardTab';
import { PatientsTab } from './tabs/PatientsTab';
import { CalendarTab } from './tabs/CalendarTab';
import { WorkflowsTab } from './tabs/WorkflowsTab';
import { BillingTab } from './tabs/BillingTab';
import { MCPStatus } from './MCPStatus';
import { DashboardAIChat, DashboardComponent } from './DashboardAIChat';
import { PatientAssistantSession } from './PatientAssistantSession';
import { usePatientAssistant } from '../contexts/PatientAssistantContext';
import { useCustomPages } from '../contexts/CustomPagesContext';
import { CustomPageView } from './CustomPageView';
import { useResponsive } from '../hooks/useResponsive';

const STORAGE_KEY = 'healthcare-dashboard-components';

interface HomePageProps {
  activeTab: string;
  onTabChange: (tab: string) => void;
  shouldNavigateToPatientAssistant?: boolean;
  onNavigateComplete?: () => void;
  onOpenCustomPageDialog?: () => void;
  customPageAssistantOpen?: boolean;
  onCustomPageAssistantToggle?: (open: boolean) => void;
}

export function HomePage({ 
  activeTab, 
  onTabChange, 
  shouldNavigateToPatientAssistant, 
  onNavigateComplete,
  onOpenCustomPageDialog,
  customPageAssistantOpen = false,
  onCustomPageAssistantToggle 
}: HomePageProps) {
  // Handle navigation trigger from parent
  useEffect(() => {
    if (shouldNavigateToPatientAssistant && activeTab === 'patients') {
      handleNavigateToPatientAssistant();
      onNavigateComplete?.();
    }
  }, [shouldNavigateToPatientAssistant, activeTab]);

  const [isAIChatOpen, setIsAIChatOpen] = useState(false);
  const [showPatientAssistant, setShowPatientAssistant] = useState(false);
  const [dashboardComponents, setDashboardComponents] = useState<DashboardComponent[]>(() => {
    // Load from localStorage on initial mount
    try {
      const saved = localStorage.getItem(STORAGE_KEY);
      return saved ? JSON.parse(saved) : [];
    } catch {
      return [];
    }
  });
  const widgetsSectionRef = useRef<HTMLDivElement>(null);
  const { createSession, currentSessionId, getCurrentSession } = usePatientAssistant();
  const { getCurrentPage, updatePage } = useCustomPages();
  const { isMobile, isTablet } = useResponsive();
  
  const currentCustomPage = getCurrentPage();
  const isCustomPage = activeTab.startsWith('custom-');

  // Auto-save to localStorage whenever components change
  useEffect(() => {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(dashboardComponents));
    } catch (error) {
      console.error('Failed to save dashboard state:', error);
    }
  }, [dashboardComponents]);

  const handleAddComponent = (component: DashboardComponent) => {
    setDashboardComponents(prev => [...prev, component]);
  };

  const handleRemoveComponent = (componentId: string) => {
    setDashboardComponents(prev => prev.filter(c => c.id !== componentId));
  };

  const handleUpdateComponent = (componentId: string, updates: Partial<DashboardComponent>) => {
    setDashboardComponents(prev =>
      prev.map(c => c.id === componentId ? { ...c, ...updates } : c)
    );
  };

  const handlePinComponent = (componentId: string) => {
    setDashboardComponents(prev =>
      prev.map(c => c.id === componentId ? { ...c, isPinned: !c.isPinned } : c)
    );
  };

  const handleRefreshComponent = (componentId: string) => {
    // Trigger refresh logic - in real app, this would refetch data
    console.log('Refreshing component:', componentId);
  };

  const handleScrollToWidgets = () => {
    if (widgetsSectionRef.current) {
      widgetsSectionRef.current.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  };

  const handleNavigateToPatientAssistant = () => {
    // Always create a new session when navigating from "New Session" button
    createSession();
    setShowPatientAssistant(true);
  };

  const handleBackFromPatientAssistant = () => {
    setShowPatientAssistant(false);
  };

  const handleCreatePatientSession = () => {
    // Create a new session when triggered from AI chat or other sources
    createSession();
    setShowPatientAssistant(true);
  };

  const handleGenerateCustomPageContent = (toolType: 'list' | 'table' | 'cards', prompt: string) => {
    if (!currentCustomPage) return;

    // Generate mock data based on tool type
    let data: any;
    if (toolType === 'table') {
      data = {
        columns: ['Patient Name', 'MRN', 'Condition', 'Status', 'Last Visit'],
        rows: [
          ['John Doe', 'MRN-12345', 'Hypertension', 'Active', '2025-10-20'],
          ['Jane Smith', 'MRN-12346', 'Diabetes Type 2', 'Active', '2025-10-19'],
          ['Robert Johnson', 'MRN-12347', 'COPD', 'Monitoring', '2025-10-18'],
          ['Mary Williams', 'MRN-12348', 'Arthritis', 'Active', '2025-10-22'],
          ['James Brown', 'MRN-12349', 'Hypertension', 'Stable', '2025-10-21'],
        ],
      };
    } else if (toolType === 'list') {
      data = {
        items: [
          { title: 'John Doe - MRN-12345', description: 'Hypertension | Last visit: 2025-10-20', badge: 'Active' },
          { title: 'Jane Smith - MRN-12346', description: 'Diabetes Type 2 | Last visit: 2025-10-19', badge: 'Active' },
          { title: 'Robert Johnson - MRN-12347', description: 'COPD | Last visit: 2025-10-18', badge: 'Monitoring' },
          { title: 'Mary Williams - MRN-12348', description: 'Arthritis | Last visit: 2025-10-22', badge: 'Active' },
          { title: 'James Brown - MRN-12349', description: 'Hypertension | Last visit: 2025-10-21', badge: 'Stable' },
        ],
      };
    } else if (toolType === 'cards') {
      data = {
        cards: [
          {
            title: 'John Doe',
            fields: [
              { label: 'MRN', value: 'MRN-12345' },
              { label: 'Condition', value: 'Hypertension' },
              { label: 'Status', value: 'Active' },
              { label: 'Last Visit', value: '2025-10-20' },
            ],
          },
          {
            title: 'Jane Smith',
            fields: [
              { label: 'MRN', value: 'MRN-12346' },
              { label: 'Condition', value: 'Diabetes Type 2' },
              { label: 'Status', value: 'Active' },
              { label: 'Last Visit', value: '2025-10-19' },
            ],
          },
          {
            title: 'Robert Johnson',
            fields: [
              { label: 'MRN', value: 'MRN-12347' },
              { label: 'Condition', value: 'COPD' },
              { label: 'Status', value: 'Monitoring' },
              { label: 'Last Visit', value: '2025-10-18' },
            ],
          },
          {
            title: 'Mary Williams',
            fields: [
              { label: 'MRN', value: 'MRN-12348' },
              { label: 'Condition', value: 'Arthritis' },
              { label: 'Status', value: 'Active' },
              { label: 'Last Visit', value: '2025-10-22' },
            ],
          },
        ],
      };
    }

    updatePage(currentCustomPage.id, {
      toolType,
      prompt,
      data,
    });

    setIsAIChatOpen(false);
  };

  // If showing patient assistant session, render it instead
  if (showPatientAssistant && activeTab === 'patients') {
    return (
      <div className="flex-1 overflow-hidden bg-background">
        <PatientAssistantSession onBack={handleBackFromPatientAssistant} />
      </div>
    );
  }

  return (
    <div 
      className="flex-1 overflow-auto bg-background transition-all duration-300" 
      id="main-content"
      style={{ marginRight: isAIChatOpen && !isMobile && !isTablet ? '500px' : '0' }}
    >
      {/* Top Navigation */}
      <div className="border-b bg-background sticky top-0 z-10">
        <div className={`px-4 md:px-6 py-3 ${isMobile ? 'pb-2' : ''}`}>
          <div className="flex items-center justify-between">
            {!isMobile && <NavigationTabs activeTab={activeTab} onTabChange={onTabChange} />}
            {isMobile && (
              <h1 className="text-lg font-semibold capitalize">
                {activeTab.replace('-', ' ')}
              </h1>
            )}

            <div className="flex items-center gap-2">
              <MCPStatus />
              {!isMobile && (
                <Button 
                  variant="ghost" 
                  size="sm" 
                  className="gap-2 h-9 px-3"
                  onClick={() => setIsAIChatOpen(!isAIChatOpen)}
                >
                  <Sparkles className="h-4 w-4" />
                  My Assistant
                </Button>
              )}
              {!isMobile && (
                <>
                  <Button variant="ghost" size="icon" className="rounded-lg">
                    <Mail className="h-5 w-5" />
                  </Button>
                  <Button variant="ghost" size="icon" className="rounded-lg">
                    <Bell className="h-5 w-5" />
                  </Button>
                </>
              )}
              {isMobile && (
                <Button 
                  variant="ghost" 
                  size="icon" 
                  className="rounded-lg"
                  onClick={() => setIsAIChatOpen(!isAIChatOpen)}
                >
                  <Sparkles className="h-5 w-5" />
                </Button>
              )}
            </div>
          </div>
        </div>
      </div>

      {/* Tab Content */}
      <div className="p-6">
        {activeTab === 'dashboard' && (
          <DashboardTab 
            aiComponents={dashboardComponents}
            onRemoveComponent={handleRemoveComponent}
            onUpdateComponent={handleUpdateComponent}
            onPinComponent={handlePinComponent}
            onRefreshComponent={handleRefreshComponent}
            widgetsSectionRef={widgetsSectionRef}
          />
        )}
        {activeTab === 'patients' && !showPatientAssistant && (
          <PatientsTab 
            onNavigateToAssistant={handleNavigateToPatientAssistant}
          />
        )}
        {activeTab === 'calendar' && <CalendarTab />}
        {activeTab === 'workflows' && <WorkflowsTab />}
        {activeTab === 'billing' && <BillingTab />}
        {isCustomPage && currentCustomPage && (
          <CustomPageView 
            onOpenAssistant={() => onCustomPageAssistantToggle?.(true)}
            assistantOpen={customPageAssistantOpen}
            onAssistantToggle={onCustomPageAssistantToggle}
            onGenerateCustomPageContent={handleGenerateCustomPageContent}
          />
        )}
      </div>

      {/* AI Chat Panel */}
      <DashboardAIChat 
        isOpen={isAIChatOpen}
        onClose={() => setIsAIChatOpen(false)}
        onAddComponent={handleAddComponent}
        activeTab={isCustomPage ? 'patients' : activeTab}
        onScrollToWidgets={handleScrollToWidgets}
        onCreatePatientSession={handleCreatePatientSession}
        onGenerateCustomPageContent={isCustomPage ? handleGenerateCustomPageContent : undefined}
        isCustomPage={isCustomPage}
      />
    </div>
  );
}
