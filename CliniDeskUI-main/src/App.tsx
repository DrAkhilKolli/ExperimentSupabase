import { useState } from 'react';
import { AuthProvider, useAuth } from './contexts/AuthContext';
import { PatientProvider, usePatient } from './contexts/PatientContext';
import { PatientAssistantProvider } from './contexts/PatientAssistantContext';
import { CustomPagesProvider, useCustomPages } from './contexts/CustomPagesContext';
import { CreatePageDialog } from './components/CreatePageDialog';
import { LoginPage } from './components/LoginPage';
import { HomePage } from './components/HomePage';
import { PatientChatPage } from './components/PatientChatPage';
import { AppSidebar } from './components/AppSidebar';
import { SidebarProvider, SidebarInset } from './components/ui/sidebar';
import { Toaster } from './components/ui/sonner';
import { DemoAuthProvider } from './contexts/DemoAuthContext';
import AppMain from './AppMain';
import { KeycloakErrorPage } from './components/KeycloakErrorPage';

// Check if demo mode is enabled via environment variable
const isDemoMode = import.meta.env.VITE_DEMO_MODE === 'true';

console.log('🎭 Demo Mode:', isDemoMode);
console.log('📦 VITE_DEMO_MODE:', import.meta.env.VITE_DEMO_MODE);

function MainApp() {
  const { isAuthenticated, authError, isLoading } = useAuth();
  const { currentSession } = usePatient();
  const { createPage, selectPage } = useCustomPages();
  const [activeTab, setActiveTab] = useState('dashboard');
  const [parentTab, setParentTab] = useState('dashboard'); // Track the main tab context
  const [shouldNavigateToPatientAssistant, setShouldNavigateToPatientAssistant] = useState(false);
  const [createPageDialogOpen, setCreatePageDialogOpen] = useState(false);
  const [customPageAssistantOpen, setCustomPageAssistantOpen] = useState(false);

  const handleNavigateToPatientAssistant = () => {
    // Switch to patients tab and trigger navigation
    setActiveTab('patients');
    setParentTab('patients');
    setShouldNavigateToPatientAssistant(true);
  };

  const handleOpenCustomPageDialog = () => {
    setCreatePageDialogOpen(true);
  };

  const handleOpenCustomPageAssistant = () => {
    setCustomPageAssistantOpen(true);
  };

  const handleCreateCustomPage = (name: string, icon: string) => {
    // Only allow creating custom pages from Patients tab
    if (parentTab !== 'patients') {
      return;
    }
    const newPage = createPage(name, icon);
    setActiveTab(`custom-${newPage.id}`);
    // parentTab remains 'patients' for custom pages
  };

  const handleTabChange = (tab: string) => {
    setActiveTab(tab);
    // Update parentTab if switching to a main tab (not a custom page)
    if (!tab.startsWith('custom-')) {
      setParentTab(tab);
    }
  };

  // Show error page if Keycloak connection failed
  if (authError && !isLoading) {
    return <KeycloakErrorPage error={authError} onRetry={() => window.location.reload()} />;
  }

  if (!isAuthenticated) {
    return <LoginPage />;
  }

  return (
    <SidebarProvider defaultOpen={false}>
      <div className="flex h-screen w-full">
        <AppSidebar 
          activeTab={activeTab}
          parentTab={parentTab}
          onNavigateToPatientAssistant={handleNavigateToPatientAssistant}
          onTabChange={handleTabChange}
          onCreateNewPage={handleOpenCustomPageDialog}
          onOpenCustomPageAssistant={handleOpenCustomPageAssistant}
        />
        <SidebarInset className="flex-1">
          {currentSession ? (
            <PatientChatPage />
          ) : (
            <HomePage 
              activeTab={activeTab} 
              onTabChange={handleTabChange}
              shouldNavigateToPatientAssistant={shouldNavigateToPatientAssistant}
              onNavigateComplete={() => setShouldNavigateToPatientAssistant(false)}
              onOpenCustomPageDialog={handleOpenCustomPageDialog}
              customPageAssistantOpen={customPageAssistantOpen}
              onCustomPageAssistantToggle={setCustomPageAssistantOpen}
            />
          )}
        </SidebarInset>
      </div>
      <CreatePageDialog 
        open={createPageDialogOpen}
        onOpenChange={setCreatePageDialogOpen}
        onCreatePage={handleCreateCustomPage}
      />
      <Toaster />
    </SidebarProvider>
  );
}

export default function App() {
  if (isDemoMode) {
    console.log('✅ Loading Demo Mode App');
    // Demo mode: No authentication required
    return (
      <DemoAuthProvider>
        <PatientProvider>
          <PatientAssistantProvider>
            <CustomPagesProvider>
              <AppMain />
            </CustomPagesProvider>
          </PatientAssistantProvider>
        </PatientProvider>
      </DemoAuthProvider>
    );
  }

  // Production mode: Full Keycloak authentication
  return (
    <AuthProvider>
      <PatientProvider>
        <PatientAssistantProvider>
          <CustomPagesProvider>
            <MainApp />
          </CustomPagesProvider>
        </PatientAssistantProvider>
      </PatientProvider>
    </AuthProvider>
  );
}
