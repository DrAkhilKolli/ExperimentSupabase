import { useState } from 'react';
import { useDemoAuth as useAuth } from './contexts/DemoAuthContext';
import { usePatient } from './contexts/PatientContext';
import { useCustomPages } from './contexts/CustomPagesContext';
import { useResponsive } from './hooks/useResponsive';
import { CreatePageDialog } from './components/CreatePageDialog';
import { LoginPage } from './components/LoginPage';
import { HomePage } from './components/HomePage';
import { PatientChatPage } from './components/PatientChatPage';
import { AppSidebar } from './components/AppSidebar';
import { MobileBottomNav } from './components/MobileBottomNav';
import { FloatingAssistantButton } from './components/FloatingAssistantButton';
import { SidebarProvider, SidebarInset } from './components/ui/sidebar';
import { Toaster } from './components/ui/sonner';
import { Sheet, SheetContent } from './components/ui/sheet';

export default function AppMain() {
  const { isAuthenticated } = useAuth();
  const { currentSession } = usePatient();
  const { createPage } = useCustomPages();
  const { isMobile, isTablet } = useResponsive();
  const [activeTab, setActiveTab] = useState('dashboard');
  const [parentTab, setParentTab] = useState('dashboard');
  const [shouldNavigateToPatientAssistant, setShouldNavigateToPatientAssistant] = useState(false);
  const [createPageDialogOpen, setCreatePageDialogOpen] = useState(false);
  const [customPageAssistantOpen, setCustomPageAssistantOpen] = useState(false);
  const [sidebarOpen, setSidebarOpen] = useState(false);

  const handleNavigateToPatientAssistant = () => {
    setActiveTab('patients');
    setParentTab('patients');
    setShouldNavigateToPatientAssistant(true);
    if (isMobile || isTablet) {
      setSidebarOpen(false);
    }
  };

  const handleOpenCustomPageDialog = () => {
    setCreatePageDialogOpen(true);
  };

  const handleOpenCustomPageAssistant = () => {
    setCustomPageAssistantOpen(true);
    if (isMobile || isTablet) {
      setSidebarOpen(false);
    }
  };

  const handleCreateCustomPage = (name: string, icon: string) => {
    if (parentTab !== 'patients') {
      return;
    }
    const newPage = createPage(name, icon);
    setActiveTab(`custom-${newPage.id}`);
  };

  const handleTabChange = (tab: string) => {
    setActiveTab(tab);
    if (!tab.startsWith('custom-')) {
      setParentTab(tab);
    }
    if (isMobile || isTablet) {
      setSidebarOpen(false);
    }
  };

  if (!isAuthenticated) {
    return <LoginPage />;
  }

  const showMobileNav = isMobile;
  const showFloatingAssistant = isMobile || isTablet;

  return (
    <SidebarProvider defaultOpen={false}>
      <div className="flex h-screen w-full">
        {/* Desktop Sidebar */}
        {!isMobile && !isTablet && (
          <AppSidebar 
            activeTab={activeTab}
            parentTab={parentTab}
            onNavigateToPatientAssistant={handleNavigateToPatientAssistant}
            onTabChange={handleTabChange}
            onCreateNewPage={handleOpenCustomPageDialog}
            onOpenCustomPageAssistant={handleOpenCustomPageAssistant}
          />
        )}

        {/* Tablet/Mobile Drawer Sidebar */}
        {(isMobile || isTablet) && (
          <Sheet open={sidebarOpen} onOpenChange={setSidebarOpen}>
            <SheetContent side="left" className="p-0 w-[280px]">
              <AppSidebar 
                activeTab={activeTab}
                parentTab={parentTab}
                onNavigateToPatientAssistant={handleNavigateToPatientAssistant}
                onTabChange={handleTabChange}
                onCreateNewPage={handleOpenCustomPageDialog}
                onOpenCustomPageAssistant={handleOpenCustomPageAssistant}
              />
            </SheetContent>
          </Sheet>
        )}

        <SidebarInset className={`flex-1 ${showMobileNav ? 'pb-16' : ''}`}>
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

      {/* Mobile Bottom Navigation */}
      {showMobileNav && (
        <MobileBottomNav 
          activeTab={activeTab}
          onTabChange={handleTabChange}
          onOpenAssistant={handleOpenCustomPageAssistant}
        />
      )}

      {/* Floating AI Assistant Button for Mobile/Tablet */}
      {showFloatingAssistant && !currentSession && (
        <FloatingAssistantButton 
          onClick={handleOpenCustomPageAssistant}
        />
      )}

      <CreatePageDialog 
        open={createPageDialogOpen}
        onOpenChange={setCreatePageDialogOpen}
        onCreatePage={handleCreateCustomPage}
      />
      <Toaster />
    </SidebarProvider>
  );
}
