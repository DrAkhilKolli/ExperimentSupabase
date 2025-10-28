import { useState } from 'react';
import { useAppAuth } from '../hooks/useAppAuth';
import { usePatient, Patient } from '../contexts/PatientContext';
import { useCustomPages } from '../contexts/CustomPagesContext';
import { RenamePageDialog } from './RenamePageDialog';
import { SharePageDialog } from './SharePageDialog';
import { DeletePageDialog } from './DeletePageDialog';
import { mockSessions } from './ActiveSessionsPanel';
import { PatientDataSidebar } from './PatientDataSidebar';
import { toast } from 'sonner';
import {
  Sidebar,
  SidebarContent,
  SidebarHeader,
  SidebarFooter,
  SidebarMenu,
  SidebarMenuItem,
  SidebarMenuButton,
  SidebarGroup,
  SidebarGroupLabel,
  SidebarGroupContent,
  SidebarTrigger,
  useSidebar,
} from './ui/sidebar';
import {
  Collapsible,
  CollapsibleContent,
  CollapsibleTrigger,
} from './ui/collapsible';
import { Avatar, AvatarFallback } from './ui/avatar';
import { Button } from './ui/button';
import { Switch } from './ui/switch';
import { Badge } from './ui/badge';
import { 
  Activity, 
  Home, 
  LogOut, 
  Plus, 
  MessageSquare, 
  CalendarDays, 
  Clock, 
  User, 
  Settings, 
  HelpCircle, 
  Zap, 
  Info, 
  ChevronUp,
  Inbox,
  CheckSquare,
  Users,
  Calendar as CalendarIconSmall,
  CalendarClock,
  FileText,
  Workflow as WorkflowIcon,
  FileCheck,
  Receipt,
  TrendingUp,
  TrendingDown,
  CreditCard,
  Sparkles,
  Clipboard,
  Heart,
  Pill,
  Stethoscope,
  TestTube,
  Building2,
  MoreHorizontal,
  Share2,
  Edit,
  Archive,
  Trash2,
  ArchiveRestore,
} from 'lucide-react';
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from './ui/dropdown-menu';
import { Separator } from './ui/separator';

interface AppSidebarProps {
  activeTab?: string;
  parentTab?: string;
  onNavigateToPatientAssistant?: () => void;
  onTabChange?: (tab: string) => void;
  onCreateNewPage?: () => void;
  onOpenCustomPageAssistant?: () => void;
}

export function AppSidebar({ activeTab = 'dashboard', parentTab = 'dashboard', onNavigateToPatientAssistant, onTabChange, onCreateNewPage, onOpenCustomPageAssistant }: AppSidebarProps) {
  const { practitioner, logout } = useAppAuth();
  const { sessions, currentSession, closeSession, startNewSession, selectedPatient } = usePatient();
  const { setOpen, state } = useSidebar();
  const [hoverTimeout, setHoverTimeout] = useState<NodeJS.Timeout | null>(null);
  const [isOnline, setIsOnline] = useState(true);

  const handleMouseEnter = () => {
    if (hoverTimeout) {
      clearTimeout(hoverTimeout);
    }
    const timeout = setTimeout(() => {
      setOpen(true);
    }, 200);
    setHoverTimeout(timeout);
  };

  const handleMouseLeave = () => {
    if (hoverTimeout) {
      clearTimeout(hoverTimeout);
    }
    const timeout = setTimeout(() => {
      setOpen(false);
    }, 300);
    setHoverTimeout(timeout);
  };

  return (
    <Sidebar 
      collapsible="icon"
      onMouseEnter={handleMouseEnter}
      onMouseLeave={handleMouseLeave}
    >
      <SidebarHeader className="border-b px-4 py-3 group-data-[collapsible=icon]:px-2">
        <div className="flex items-center justify-between gap-2">
          <div className="flex items-center gap-2 min-w-0 group-data-[collapsible=icon]:justify-center group-data-[collapsible=icon]:w-full">
            <div className="h-8 w-8 rounded-lg bg-primary flex items-center justify-center shrink-0">
              <Activity className="h-4 w-4 text-primary-foreground" />
            </div>
            <span className="font-medium truncate group-data-[collapsible=icon]:hidden">CliniDesk</span>
          </div>
          <SidebarTrigger className="shrink-0 group-data-[collapsible=icon]:hidden" />
        </div>
      </SidebarHeader>

      <SidebarContent>
        {selectedPatient ? (
          <>
            {/* Patient Session Navigation */}
            <SidebarGroup>
              <SidebarGroupContent>
                <SidebarMenu>
                  <SidebarMenuItem>
                    <SidebarMenuButton onClick={closeSession} tooltip="Home">
                      <Home className="h-4 w-4" />
                      <span>Home</span>
                    </SidebarMenuButton>
                  </SidebarMenuItem>
                  <SidebarMenuItem>
                    <SidebarMenuButton
                      onClick={() => startNewSession('General Consultation')}
                      tooltip="New Session"
                    >
                      <Plus className="h-4 w-4" />
                      <span>New Session</span>
                    </SidebarMenuButton>
                  </SidebarMenuItem>
                </SidebarMenu>
              </SidebarGroupContent>
            </SidebarGroup>

            {/* Patient Data and Sessions */}
            <PatientDataSidebar />
          </>
        ) : (
          <>
            {/* Tab-specific Navigation */}
            <SidebarGroup>
              <SidebarGroupLabel>Quick Access</SidebarGroupLabel>
              <SidebarGroupContent>
                <SidebarMenu>
                  {(activeTab === 'dashboard' || (activeTab.startsWith('custom-') && parentTab === 'dashboard')) && (
                    <>
                      <SidebarMenuItem>
                        <SidebarMenuButton isActive tooltip="Dashboard Home">
                          <Home className="h-4 w-4" />
                          <span>Home</span>
                        </SidebarMenuButton>
                      </SidebarMenuItem>
                      <SidebarMenuItem>
                        <SidebarMenuButton tooltip="Appointment Requests">
                          <Inbox className="h-4 w-4" />
                          <span>Requests</span>
                        </SidebarMenuButton>
                      </SidebarMenuItem>
                      <SidebarMenuItem>
                        <SidebarMenuButton tooltip="My Tasks & To-Do List">
                          <CheckSquare className="h-4 w-4" />
                          <span>My Tasks-To do</span>
                        </SidebarMenuButton>
                      </SidebarMenuItem>
                    </>
                  )}
                  
                  {(activeTab === 'patients' || (activeTab.startsWith('custom-') && parentTab === 'patients')) && (
                    <>
                      <SidebarMenuItem>
                        <SidebarMenuButton 
                          isActive={activeTab === 'patients'}
                          tooltip="All Patients"
                          onClick={() => onTabChange?.('patients')}
                        >
                          <Users className="h-4 w-4" />
                          <span>All Patients</span>
                        </SidebarMenuButton>
                      </SidebarMenuItem>
                      <SidebarMenuItem>
                        <SidebarMenuButton 
                          tooltip="Create New AI Assistant Session"
                          onClick={onNavigateToPatientAssistant}
                        >
                          <Sparkles className="h-4 w-4" />
                          <span>My Assistant</span>
                        </SidebarMenuButton>
                      </SidebarMenuItem>
                    </>
                  )}
                  
                  {(activeTab === 'calendar' || (activeTab.startsWith('custom-') && parentTab === 'calendar')) && (
                    <>
                      <SidebarMenuItem>
                        <SidebarMenuButton isActive tooltip="Today's Schedule">
                          <CalendarIconSmall className="h-4 w-4" />
                          <span>Today</span>
                        </SidebarMenuButton>
                      </SidebarMenuItem>
                      <SidebarMenuItem>
                        <SidebarMenuButton tooltip="Calendar View & Scheduling">
                          <CalendarClock className="h-4 w-4" />
                          <span>Plan</span>
                        </SidebarMenuButton>
                      </SidebarMenuItem>
                      <SidebarMenuItem>
                        <SidebarMenuButton tooltip="Manage Schedule Settings">
                          <Settings className="h-4 w-4" />
                          <span>Manage Schedule</span>
                        </SidebarMenuButton>
                      </SidebarMenuItem>
                    </>
                  )}
                  
                  {(activeTab === 'workflows' || (activeTab.startsWith('custom-') && parentTab === 'workflows')) && (
                    <>
                      <SidebarMenuItem>
                        <SidebarMenuButton isActive tooltip="My Active Workflows">
                          <WorkflowIcon className="h-4 w-4" />
                          <span>My Workflows</span>
                        </SidebarMenuButton>
                      </SidebarMenuItem>
                      <SidebarMenuItem>
                        <SidebarMenuButton tooltip="Pre-built Default Workflows">
                          <FileText className="h-4 w-4" />
                          <span>Default Workflows</span>
                        </SidebarMenuButton>
                      </SidebarMenuItem>
                      <SidebarMenuItem>
                        <SidebarMenuButton tooltip="Workflow Logs & Audit Trail">
                          <FileCheck className="h-4 w-4" />
                          <span>Logs & Audit</span>
                        </SidebarMenuButton>
                      </SidebarMenuItem>
                    </>
                  )}
                  
                  {(activeTab === 'billing' || (activeTab.startsWith('custom-') && parentTab === 'billing')) && (
                    <>
                      <SidebarMenuItem>
                        <SidebarMenuButton isActive tooltip="View Invoices">
                          <Receipt className="h-4 w-4" />
                          <span>Invoices</span>
                        </SidebarMenuButton>
                      </SidebarMenuItem>
                      <SidebarMenuItem>
                        <SidebarMenuButton tooltip="Accounts Receivable">
                          <TrendingUp className="h-4 w-4" />
                          <span>Receivable</span>
                        </SidebarMenuButton>
                      </SidebarMenuItem>
                      <SidebarMenuItem>
                        <SidebarMenuButton tooltip="Accounts Payable">
                          <TrendingDown className="h-4 w-4" />
                          <span>Payables</span>
                        </SidebarMenuButton>
                      </SidebarMenuItem>
                      <SidebarMenuItem>
                        <SidebarMenuButton tooltip="Claims & Settlements">
                          <CreditCard className="h-4 w-4" />
                          <span>Claims & Settlements</span>
                        </SidebarMenuButton>
                      </SidebarMenuItem>
                    </>
                  )}
                </SidebarMenu>
              </SidebarGroupContent>
            </SidebarGroup>
            
            {/* Active Sessions Section - Only shown for Dashboard Tab */}
            {(activeTab === 'dashboard' || (activeTab.startsWith('custom-') && parentTab === 'dashboard')) && (
              <ActiveSessionsSection />
            )}

            {/* Custom Pages Section - Only shown for Patients Tab */}
            {parentTab === 'patients' && (
              <CustomPagesSection 
                activeTab={activeTab} 
                onTabChange={onTabChange}
                onCreateNewPage={onCreateNewPage}
                onOpenAssistant={onOpenCustomPageAssistant}
              />
            )}
          </>
        )}
      </SidebarContent>

      <SidebarFooter className="border-t p-3 space-y-2 group-data-[collapsible=icon]:p-2">
        {/* Status Toggle */}
        <div className="flex items-center justify-between px-3 py-2 rounded-lg bg-accent/50 group-data-[collapsible=icon]:justify-center group-data-[collapsible=icon]:px-1">
          <div className="flex items-center gap-3 group-data-[collapsible=icon]:hidden">
            <div className={`h-2 w-2 rounded-full ${isOnline ? 'bg-green-500' : 'bg-red-500'}`} />
            <span className="text-sm">{isOnline ? 'Online' : 'Offline'}</span>
          </div>
          <Switch 
            checked={isOnline} 
            onCheckedChange={setIsOnline}
            className="group-data-[collapsible=icon]:scale-90"
          />
        </div>

        {/* Action Buttons */}
        <div className="space-y-1">
          <Button 
            variant="ghost" 
            className="w-full justify-start gap-2 group-data-[collapsible=icon]:justify-center group-data-[collapsible=icon]:px-2"
            size="sm"
          >
            <User className="h-4 w-4 shrink-0" />
            <span className="group-data-[collapsible=icon]:hidden">Edit Profile</span>
          </Button>
          <Button 
            variant="ghost" 
            className="w-full justify-start gap-2 group-data-[collapsible=icon]:justify-center group-data-[collapsible=icon]:px-2"
            size="sm"
          >
            <Settings className="h-4 w-4 shrink-0" />
            <span className="group-data-[collapsible=icon]:hidden">Preferences</span>
          </Button>
        </div>

        <Separator />

        {/* User Profile with Dropdown */}
        <SidebarMenu>
          <SidebarMenuItem>
            <DropdownMenu>
              <DropdownMenuTrigger asChild>
                <SidebarMenuButton 
                  className="w-full group-data-[collapsible=icon]:justify-center"
                  tooltip={`${practitioner?.name} - ${practitioner?.role}`}
                >
                  <Avatar className="h-8 w-8 shrink-0 group-data-[collapsible=icon]:h-7 group-data-[collapsible=icon]:w-7">
                    <AvatarFallback>
                      {practitioner?.name.split(' ').map(n => n[0]).join('')}
                    </AvatarFallback>
                  </Avatar>
                  <div className="flex-1 text-left overflow-hidden group-data-[collapsible=icon]:hidden">
                    <div className="truncate">{practitioner?.name}</div>
                    <div className="text-muted-foreground truncate">
                      {practitioner?.role}
                    </div>
                  </div>
                  <ChevronUp className="h-4 w-4 ml-auto shrink-0 group-data-[collapsible=icon]:hidden" />
                </SidebarMenuButton>
              </DropdownMenuTrigger>
              <DropdownMenuContent align="end" side="top" className="w-56">
                <DropdownMenuItem>
                  <HelpCircle className="h-4 w-4 mr-2" />
                  Help & Support
                </DropdownMenuItem>
                <DropdownMenuItem>
                  <Zap className="h-4 w-4 mr-2" />
                  Upgrade Plan
                </DropdownMenuItem>
                <DropdownMenuItem>
                  <Info className="h-4 w-4 mr-2" />
                  About
                </DropdownMenuItem>
                <DropdownMenuSeparator />
                <DropdownMenuItem onClick={logout}>
                  <LogOut className="h-4 w-4 mr-2" />
                  Log out
                </DropdownMenuItem>
              </DropdownMenuContent>
            </DropdownMenu>
          </SidebarMenuItem>
        </SidebarMenu>
      </SidebarFooter>
    </Sidebar>
  );
}

// Custom Pages Section Component
function CustomPagesSection({ activeTab, onTabChange, onCreateNewPage, onOpenAssistant }: { activeTab: string; onTabChange?: (tab: string) => void; onCreateNewPage?: () => void; onOpenAssistant?: () => void }) {
  const { pages, archivedPages, selectPage, renamePage, archivePage, unarchivePage, sharePage, deletePage } = useCustomPages();
  const [renameDialogOpen, setRenameDialogOpen] = useState(false);
  const [shareDialogOpen, setShareDialogOpen] = useState(false);
  const [deleteDialogOpen, setDeleteDialogOpen] = useState(false);
  const [selectedPageId, setSelectedPageId] = useState<string | null>(null);
  const [shareUrl, setShareUrl] = useState('');
  
  // Map icon names to components
  const iconMap: Record<string, any> = {
    Users,
    FileText,
    Clipboard,
    Heart,
    Activity,
    Calendar: CalendarIconSmall,
    Pill,
    Stethoscope,
    TestTube,
    Building2,
    Clock,
    TrendingUp,
  };

  const selectedPage = [...pages, ...archivedPages].find(p => p.id === selectedPageId);

  const handleShare = (pageId: string) => {
    const url = sharePage(pageId);
    setShareUrl(url);
    setSelectedPageId(pageId);
    setShareDialogOpen(true);
  };

  const handleRename = (pageId: string) => {
    setSelectedPageId(pageId);
    setRenameDialogOpen(true);
  };

  const handleArchive = (pageId: string) => {
    archivePage(pageId);
    toast.success('Page archived');
  };

  const handleUnarchive = (pageId: string) => {
    unarchivePage(pageId);
    toast.success('Page restored');
  };

  const handleDelete = (pageId: string) => {
    setSelectedPageId(pageId);
    setDeleteDialogOpen(true);
  };

  const confirmDelete = () => {
    if (selectedPageId) {
      deletePage(selectedPageId);
      toast.success('Page deleted');
      setSelectedPageId(null);
    }
  };

  const renderPageItem = (page: any, isArchived: boolean = false) => {
    const IconComponent = iconMap[page.icon] || FileText;
    const isActive = activeTab === `custom-${page.id}`;
    
    return (
      <SidebarMenuItem key={page.id}>
        <div className="group/page flex items-center w-full gap-1">
          <SidebarMenuButton 
            isActive={isActive}
            tooltip={page.name}
            onClick={() => {
              if (!isArchived) {
                selectPage(page.id);
                onTabChange?.(`custom-${page.id}`);
              }
            }}
            className="flex-1"
          >
            <IconComponent className="h-4 w-4 shrink-0" />
            <span className="truncate">{page.name}</span>
          </SidebarMenuButton>
          
          <DropdownMenu>
            <DropdownMenuTrigger asChild>
              <Button
                variant="ghost"
                size="icon"
                className="h-6 w-6 opacity-0 group-hover/page:opacity-100 transition-opacity shrink-0"
              >
                <MoreHorizontal className="h-3 w-3" />
              </Button>
            </DropdownMenuTrigger>
            <DropdownMenuContent align="end" className="w-48">
              {!isArchived && (
                <>
                  <DropdownMenuItem onClick={() => handleShare(page.id)}>
                    <Share2 className="h-4 w-4 mr-2" />
                    Share
                  </DropdownMenuItem>
                  <DropdownMenuItem onClick={() => handleRename(page.id)}>
                    <Edit className="h-4 w-4 mr-2" />
                    Rename
                  </DropdownMenuItem>
                  <DropdownMenuSeparator />
                  <DropdownMenuItem onClick={() => handleArchive(page.id)}>
                    <Archive className="h-4 w-4 mr-2" />
                    Archive
                  </DropdownMenuItem>
                </>
              )}
              {isArchived && (
                <>
                  <DropdownMenuItem onClick={() => handleUnarchive(page.id)}>
                    <ArchiveRestore className="h-4 w-4 mr-2" />
                    Restore
                  </DropdownMenuItem>
                  <DropdownMenuSeparator />
                </>
              )}
              <DropdownMenuItem 
                onClick={() => handleDelete(page.id)}
                className="text-red-600 focus:text-red-600"
              >
                <Trash2 className="h-4 w-4 mr-2" />
                Delete
              </DropdownMenuItem>
            </DropdownMenuContent>
          </DropdownMenu>
        </div>
      </SidebarMenuItem>
    );
  };

  return (
    <>
      <SidebarGroup>
        <div className="flex items-center justify-between px-2">
          <SidebarGroupLabel>Custom Pages</SidebarGroupLabel>
          {onCreateNewPage && (
            <Button
              variant="ghost"
              size="icon"
              className="h-5 w-5"
              onClick={onCreateNewPage}
            >
              <Plus className="h-3 w-3" />
            </Button>
          )}
        </div>
        {pages.length > 0 ? (
          <SidebarGroupContent>
            <SidebarMenu>
              {pages.map((page) => renderPageItem(page, false))}
            </SidebarMenu>
          </SidebarGroupContent>
        ) : (
          <SidebarGroupContent>
            <div className="px-2 py-4 text-center">
              <p className="text-xs text-muted-foreground mb-2">
                No custom pages yet
              </p>
              <Button
                variant="outline"
                size="sm"
                className="w-full"
                onClick={onCreateNewPage}
              >
                <Plus className="h-3 w-3 mr-1" />
                Create Page
              </Button>
            </div>
          </SidebarGroupContent>
        )}
      </SidebarGroup>

      {archivedPages.length > 0 && (
        <Collapsible defaultOpen={false}>
          <SidebarGroup>
            <div className="flex items-center px-2">
              <CollapsibleTrigger asChild>
                <Button
                  variant="ghost"
                  size="sm"
                  className="w-full justify-between hover:bg-transparent p-0"
                >
                  <SidebarGroupLabel>Archived Pages ({archivedPages.length})</SidebarGroupLabel>
                  <ChevronUp className="h-3 w-3 transition-transform group-data-[state=open]/collapsible:rotate-180" />
                </Button>
              </CollapsibleTrigger>
            </div>
            <CollapsibleContent>
              <SidebarGroupContent>
                <SidebarMenu>
                  {archivedPages.map((page) => renderPageItem(page, true))}
                </SidebarMenu>
              </SidebarGroupContent>
            </CollapsibleContent>
          </SidebarGroup>
        </Collapsible>
      )}

      {selectedPage && (
        <>
          <RenamePageDialog
            open={renameDialogOpen}
            onOpenChange={setRenameDialogOpen}
            currentName={selectedPage.name}
            onRename={(newName) => {
              renamePage(selectedPage.id, newName);
              toast.success('Page renamed');
            }}
          />
          <SharePageDialog
            open={shareDialogOpen}
            onOpenChange={setShareDialogOpen}
            shareUrl={shareUrl}
          />
          <DeletePageDialog
            open={deleteDialogOpen}
            onOpenChange={setDeleteDialogOpen}
            pageName={selectedPage.name}
            onConfirm={confirmDelete}
          />
        </>
      )}
    </>
  );
}

// Active Sessions Section Component
function ActiveSessionsSection() {
  const { resumeSession } = usePatient();

  const handleResumeSession = (sessionId: string, patientId: string) => {
    // Find the session to get patient details
    const session = mockSessions.find(s => s.id === sessionId);
    if (session) {
      // Create a proper Patient object
      const patientData: Patient = {
        id: session.patientId,
        name: session.patientName,
        dateOfBirth: '1988-03-15', // Mock data - could be enhanced with real data
        gender: 'Male', // Mock data - could be enhanced with real data
        mrn: session.encounterId,
      };
      resumeSession(sessionId, patientData, session.encounterType);
    }
  };

  return (
    <>
      <Separator />
      <SidebarGroup>
        <SidebarGroupLabel className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Activity className="h-4 w-4" />
            Active Sessions
          </div>
          <Badge variant="secondary" className="rounded-full h-5 w-5 p-0 flex items-center justify-center text-xs">
            {mockSessions.length}
          </Badge>
        </SidebarGroupLabel>
        {mockSessions.length > 0 ? (
          <SidebarGroupContent>
            <SidebarMenu>
              {mockSessions.map((session) => (
                <SidebarMenuItem key={session.id}>
                  <SidebarMenuButton
                    onClick={() => handleResumeSession(session.id, session.patientId)}
                    tooltip={`${session.patientName} - ${session.encounterType}`}
                    className="h-auto py-3"
                  >
                    <Avatar className="h-8 w-8 shrink-0">
                      <AvatarFallback className="text-xs">
                        {session.patientName.split(' ').map(n => n[0]).join('').slice(0, 2)}
                      </AvatarFallback>
                    </Avatar>
                    <div className="flex-1 min-w-0 text-left">
                      <div className="truncate">{session.patientName}</div>
                      <div className="text-xs text-muted-foreground truncate">
                        {session.encounterType}
                      </div>
                      {session.chiefComplaint && (
                        <div className="text-xs text-muted-foreground truncate">
                          {session.chiefComplaint}
                        </div>
                      )}
                      <div className="flex items-center gap-2 text-xs text-muted-foreground mt-1">
                        <div className="flex items-center gap-1">
                          <Clock className="h-3 w-3" />
                          {session.duration}
                        </div>
                        <div className="flex items-center gap-1">
                          <MessageSquare className="h-3 w-3" />
                          {session.messageCount}
                        </div>
                      </div>
                    </div>
                  </SidebarMenuButton>
                </SidebarMenuItem>
              ))}
            </SidebarMenu>
          </SidebarGroupContent>
        ) : (
          <SidebarGroupContent>
            <div className="px-3 py-4 text-center">
              <p className="text-xs text-muted-foreground">
                No active sessions
              </p>
            </div>
          </SidebarGroupContent>
        )}
      </SidebarGroup>
    </>
  );
}
