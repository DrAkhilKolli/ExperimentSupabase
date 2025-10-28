import { useState, useRef, useEffect } from 'react';
import { Button } from './ui/button';
import { Avatar, AvatarFallback } from './ui/avatar';
import { ScrollArea } from './ui/scroll-area';
import { toast } from 'sonner@2.0.3';
import { useResponsive } from '../hooks/useResponsive';
import { Sheet, SheetContent } from './ui/sheet';
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
  DropdownMenuLabel,
} from './ui/dropdown-menu';
import { 
  X,
  Loader2,
  Copy,
  ThumbsUp,
  ThumbsDown,
  RotateCw,
  Mic,
  Plus,
  Zap,
  Sparkles,
  BarChart3,
  List,
  Table as TableIcon,
  TrendingUp,
  Users,
  Calendar as CalendarIconSmall,
  Workflow as WorkflowIcon,
  DollarSign,
  MessageSquarePlus,
} from 'lucide-react';
import Vector from '../imports/Vector';
import { copyToClipboard } from '../utils/clipboard';

export interface DashboardComponent {
  id: string;
  type: 'stats' | 'chart' | 'table' | 'list' | 'card' | 'patient-list' | 'appointment' | 'workflow' | 'billing' | 'quick-stats' | 'schedule' | 'patient-visits' | 'inpatients' | 'referrals' | 'pending-review';
  title: string;
  data: any;
  isPinned?: boolean;
  size?: { width: number; height: number };
  position?: { x: number; y: number };
}

interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: string;
  componentAdded?: DashboardComponent;
}

interface DashboardAIChatProps {
  isOpen: boolean;
  onClose: () => void;
  onAddComponent: (component: DashboardComponent) => void;
  activeTab: string;
  onScrollToWidgets?: () => void;
  onCreatePatientSession?: () => void;
  onGenerateCustomPageContent?: (toolType: 'list' | 'table' | 'cards', prompt: string) => void;
  isCustomPage?: boolean;
  customPageContext?: {
    pageName: string;
    pageData?: any;
    toolType?: string;
  };
}

// Context configurations for each tab
const TAB_CONFIGS = {
  dashboard: {
    title: 'Dashboard Canvas Mode',
    description: 'I can help you analyze data and add visualizations. Ask questions or use Tools to create widgets.',
    suggestions: [
      'What are my key performance metrics?',
      'Show me patient statistics',
      'Analyze revenue trends',
    ],
    placeholder: 'Ask me anything...',
    helpText: 'AI provides insights. Use Tools menu to create widgets.',
  },
  patients: {
    title: 'Patient Search & Lists',
    description: 'I can help you search patients and analyze patient data. Use Tools to create new sessions with filtered lists and visualizations.',
    suggestions: [
      'How many patients do I have in ICU?',
      'What are common conditions?',
      'Summarize my patient demographics',
    ],
    placeholder: 'Ask about patients...',
    helpText: 'Ask questions here. Use Tools to create new patient sessions.',
  },
  calendar: {
    title: 'Calendar Management',
    description: 'I can help you manage your schedule and analyze appointment patterns.',
    suggestions: [
      'What appointments do I have tomorrow?',
      'How many slots are available this week?',
      'Show my busiest days',
    ],
    placeholder: 'Ask about your schedule...',
    helpText: 'AI provides calendar insights. Use Tools to create appointments.',
  },
  workflows: {
    title: 'Workflow Automation',
    description: 'Describe your automation needs and I\'ll help you design workflows.',
    suggestions: [
      'How can I automate appointment reminders?',
      'What workflows can reduce manual work?',
      'Suggest automation for lab results',
    ],
    placeholder: 'Ask about workflows...',
    helpText: 'AI suggests automations. Use Tools to create workflows.',
  },
  billing: {
    title: 'Billing & Claims',
    description: 'I can help you analyze billing, track claims, and understand revenue data.',
    suggestions: [
      'What is my collection rate?',
      'How many outstanding claims?',
      'Show revenue by payer',
    ],
    placeholder: 'Ask about billing...',
    helpText: 'AI analyzes billing data. Use Tools to create reports.',
  },
  custom: {
    title: 'Custom Page Assistant',
    description: 'I can help you analyze the data on this page and make changes.',
    suggestions: [
      'How many patients are shown?',
      'Add a new patient entry',
      'Filter by condition',
    ],
    placeholder: 'Ask about this page...',
    helpText: 'AI analyzes page data. Use Tools to modify the page.',
  },
};

export function DashboardAIChat({ isOpen, onClose, onAddComponent, activeTab, onScrollToWidgets, onCreatePatientSession, onGenerateCustomPageContent, isCustomPage = false, customPageContext }: DashboardAIChatProps) {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [selectedTool, setSelectedTool] = useState<string | null>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  // Get base config and customize for custom pages
  let config = TAB_CONFIGS[activeTab as keyof typeof TAB_CONFIGS] || TAB_CONFIGS.dashboard;
  
  if (isCustomPage && customPageContext) {
    const dataCount = customPageContext.pageData?.rows?.length || 
                      customPageContext.pageData?.items?.length || 
                      customPageContext.pageData?.cards?.length || 0;
    
    config = {
      title: customPageContext.pageName,
      description: `I can help you analyze and modify the ${
        customPageContext.toolType === 'table' ? 'patient data in this table' :
        customPageContext.toolType === 'list' ? 'patient list' :
        customPageContext.toolType === 'cards' ? 'patient cards' :
        'data on this page'
      }. Ask questions or use Tools to make changes.`,
      suggestions: [
        `How many patients are shown? (${dataCount} currently)`,
        'Filter by specific condition',
        'Change to different view format',
        'Export this data',
      ],
      placeholder: 'Ask about patients on this page...',
      helpText: 'AI provides insights. Use Tools to modify page content.',
    };
  }

  // Reset messages when switching tabs or custom page context changes
  useEffect(() => {
    setMessages([]);
  }, [activeTab, customPageContext?.pageName]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleNewChat = () => {
    setMessages([]);
    setInput('');
    setSelectedTool(null);
    toast.success('Started new conversation');
  };

  const handleSend = async () => {
    const messageText = input;
    if (!messageText.trim() || isLoading) return;

    const userMessage: Message = {
      id: `msg-${Date.now()}`,
      role: 'user',
      content: messageText,
      timestamp: new Date().toISOString(),
    };

    setMessages(prev => [...prev, userMessage]);
    setInput('');
    
    // Determine if we should create a widget based on selected tool
    const shouldCreateWidget = selectedTool !== null;
    const toolTypeForWidget = selectedTool;
    setSelectedTool(null); // Clear selected tool after sending
    
    setIsLoading(true);

    // Simulate AI processing
    setTimeout(() => {
      // Handle custom page content generation
      if (isCustomPage && shouldCreateWidget && onGenerateCustomPageContent) {
        const validToolTypes = ['list', 'table', 'cards'];
        if (toolTypeForWidget && validToolTypes.includes(toolTypeForWidget)) {
          onGenerateCustomPageContent(toolTypeForWidget as 'list' | 'table' | 'cards', messageText);
          
          const aiMessage: Message = {
            id: `msg-${Date.now() + 1}`,
            role: 'assistant',
            content: `I've generated ${toolTypeForWidget} content based on your request: "${messageText}"`,
            timestamp: new Date().toISOString(),
          };

          setMessages(prev => [...prev, aiMessage]);
          toast.success(`Content generated successfully`);
          setIsLoading(false);
          onClose();
          return;
        }
      }
      
      const { response, component } = shouldCreateWidget 
        ? generateWidgetResponse(messageText, activeTab, toolTypeForWidget)
        : generateTextResponse(messageText, activeTab, customPageContext);
      
      const aiMessage: Message = {
        id: `msg-${Date.now() + 1}`,
        role: 'assistant',
        content: response,
        timestamp: new Date().toISOString(),
        componentAdded: component,
      };

      setMessages(prev => [...prev, aiMessage]);
      
      if (component) {
        onAddComponent(component);
        toast.success(`Added ${component.title} to dashboard`);
        // Scroll to widgets section after a short delay
        setTimeout(() => {
          onScrollToWidgets?.();
        }, 500);
      }
      
      setIsLoading(false);
    }, 1500);
  };

  const handleToolSelect = (toolType: string) => {
    // For Patients tab, create a new session instead of adding to dashboard
    if (activeTab === 'patients' && !isCustomPage && onCreatePatientSession) {
      toast.info('Creating new patient session...');
      onCreatePatientSession();
      onClose();
      return;
    }
    
    setSelectedTool(toolType);
    
    // Set suggested prompts based on tool type
    const prompts: Record<string, string> = {
      'chart': 'Show patient demographics by age and gender',
      'list': 'List upcoming appointments',
      'table': 'Show pending lab results',
      'stats': 'Display key performance metrics',
      'patient-list': 'Show ICU patients',
      'appointment': 'Show today\'s appointments',
      'workflow': 'Create appointment reminder workflow',
      'billing': 'Show billing analytics',
    };

    const suggestedPrompt = prompts[toolType] || 'Describe what you want to create';
    setInput(suggestedPrompt);
    
    toast.info(`Tool selected. Modify the prompt and press send to create widget.`);
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const handleCopy = async (content: string) => {
    const success = await copyToClipboard(content);
    if (success) {
      toast.success('Copied to clipboard');
    } else {
      toast.error('Failed to copy to clipboard');
    }
  };

  const { isMobile, isTablet } = useResponsive();

  if (!isOpen) return null;

  const containerClass = (isMobile || isTablet) 
    ? "fixed inset-0 bg-background z-50 flex flex-col" 
    : "fixed inset-y-0 right-0 w-[500px] bg-background border-l shadow-2xl z-50 flex flex-col";

  return (
    <div className={containerClass}>
      {/* Header */}
      <div className="flex items-center justify-between p-4 border-b shrink-0">
        <div className="flex items-center gap-3">
          <div className="h-10 w-10 rounded-full bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center">
            <Sparkles className="h-5 w-5 text-white" />
          </div>
          <div>
            <h2 className="font-semibold">My Assistant</h2>
            <p className="text-xs text-muted-foreground">{config.title}</p>
          </div>
        </div>
        <div className="flex items-center gap-2">
          <Button 
            variant="ghost" 
            size="sm"
            onClick={handleNewChat}
            className="gap-2"
          >
            <MessageSquarePlus className="h-4 w-4" />
            New Chat
          </Button>
          <Button variant="ghost" size="icon" onClick={onClose}>
            <X className="h-5 w-5" />
          </Button>
        </div>
      </div>

      {/* Messages - Scrollable area */}
      <div className="flex-1 overflow-y-auto p-4 min-h-0">
        <div className="space-y-6">
          {messages.length === 0 && (
            <div className="text-center py-12 space-y-4">
              <div className="mx-auto h-16 w-16 rounded-full bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center">
                <Sparkles className="h-8 w-8 text-white" />
              </div>
              <div>
                <h3 className="font-medium mb-2">Welcome to {activeTab.charAt(0).toUpperCase() + activeTab.slice(1)} Assistant</h3>
                <p className="text-muted-foreground text-sm max-w-xs mx-auto">
                  {config.description}
                </p>
                {activeTab === 'patients' && (
                  <div className="mt-3 p-3 bg-blue-50 dark:bg-blue-950/30 border border-blue-200 dark:border-blue-800 rounded-lg max-w-xs mx-auto">
                    <p className="text-xs text-blue-900 dark:text-blue-100">
                      💡 Using Tools will create a new isolated session for analytics
                    </p>
                  </div>
                )}
              </div>
              <div className="space-y-2 max-w-xs mx-auto">
                <p className="text-xs text-muted-foreground">Try asking:</p>
                <div className="space-y-1">
                  {config.suggestions.map((suggestion, index) => (
                    <Button 
                      key={index}
                      variant="outline" 
                      size="sm" 
                      className="w-full justify-start text-xs"
                      onClick={() => setInput(suggestion)}
                    >
                      "{suggestion}"
                    </Button>
                  ))}
                </div>
              </div>
            </div>
          )}

          {messages.map((message) => (
            <div key={message.id}>
              {message.role === 'user' ? (
                <div className="flex gap-3 justify-end">
                  <div className="bg-primary text-primary-foreground rounded-2xl px-4 py-3 max-w-[85%]">
                    <p className="text-sm">{message.content}</p>
                  </div>
                  <Avatar className="h-8 w-8">
                    <AvatarFallback className="bg-primary text-primary-foreground text-xs">
                      You
                    </AvatarFallback>
                  </Avatar>
                </div>
              ) : (
                <div className="flex gap-3 group">
                  <Avatar className="h-8 w-8 shrink-0">
                    <AvatarFallback className="bg-gradient-to-br from-blue-500 to-purple-600 text-white text-xs">
                      AI
                    </AvatarFallback>
                  </Avatar>
                  <div className="flex-1 space-y-2">
                    <div className="bg-muted rounded-2xl px-4 py-3">
                      <p className="text-sm whitespace-pre-wrap">{message.content}</p>
                    </div>
                    
                    {message.componentAdded && (
                      <div className="bg-gradient-to-r from-blue-50 to-purple-50 dark:from-blue-950/30 dark:to-purple-950/30 border border-blue-200 dark:border-blue-800 rounded-lg p-3">
                        <div className="flex items-start gap-2">
                          <Sparkles className="h-4 w-4 text-blue-600 dark:text-blue-400 mt-0.5" />
                          <div className="flex-1">
                            <p className="text-xs font-medium text-blue-900 dark:text-blue-100">
                              Widget Added to Dashboard
                            </p>
                            <p className="text-xs text-blue-700 dark:text-blue-300 mt-1">
                              {message.componentAdded.title} has been added to your dashboard
                            </p>
                          </div>
                        </div>
                      </div>
                    )}

                    <div className="flex items-center gap-1 opacity-0 group-hover:opacity-100 transition-opacity">
                      <Button 
                        variant="ghost" 
                        size="sm" 
                        className="h-7 px-2"
                        onClick={() => handleCopy(message.content)}
                      >
                        <Copy className="h-3 w-3 mr-1" />
                        <span className="text-xs">Copy</span>
                      </Button>
                      <Button variant="ghost" size="sm" className="h-7 px-2">
                        <ThumbsUp className="h-3 w-3" />
                      </Button>
                      <Button variant="ghost" size="sm" className="h-7 px-2">
                        <ThumbsDown className="h-3 w-3" />
                      </Button>
                      <Button variant="ghost" size="sm" className="h-7 px-2">
                        <RotateCw className="h-3 w-3" />
                      </Button>
                    </div>
                  </div>
                </div>
              )}
            </div>
          ))}

          {isLoading && (
            <div className="flex gap-3">
              <Avatar className="h-8 w-8 shrink-0">
                <AvatarFallback className="bg-gradient-to-br from-blue-500 to-purple-600 text-white text-xs">
                  AI
                </AvatarFallback>
              </Avatar>
              <div className="flex items-center gap-2 bg-muted rounded-2xl px-4 py-3">
                <Loader2 className="h-4 w-4 animate-spin" />
                <span className="text-sm text-muted-foreground">Thinking...</span>
              </div>
            </div>
          )}

          <div ref={messagesEndRef} />
        </div>
      </div>

      {/* Input Area - Fixed at bottom */}
      <div className="p-4 border-t shrink-0 bg-background">
        {/* Tool Selection Indicator */}
        {selectedTool && (
          <div className="mb-2 flex items-center gap-2 px-3 py-2 bg-blue-50 dark:bg-blue-950/30 border border-blue-200 dark:border-blue-800 rounded-lg">
            <Sparkles className="h-3 w-3 text-blue-600 dark:text-blue-400" />
            <span className="text-xs text-blue-900 dark:text-blue-100 flex-1">
              Widget mode: {selectedTool.replace('-', ' ')}
            </span>
            <Button
              variant="ghost"
              size="sm"
              onClick={() => {
                setSelectedTool(null);
                setInput('');
              }}
              className="h-5 w-5 p-0 hover:bg-blue-100 dark:hover:bg-blue-900"
            >
              <X className="h-3 w-3" />
            </Button>
          </div>
        )}
        
        <div className="relative w-full h-[50px] mb-2">
          <div className="absolute inset-0">
            <Vector />
          </div>
          <div className="relative z-10 flex items-center h-full px-4 gap-3">
            <DropdownMenu>
              <DropdownMenuTrigger asChild>
                <Button
                  variant="ghost"
                  size="sm"
                  className="h-auto px-2 py-1 gap-1 hover:bg-transparent"
                >
                  <Plus className="h-3 w-3" />
                  <span className="text-sm">Tools</span>
                </Button>
              </DropdownMenuTrigger>
              <DropdownMenuContent align="start" className="w-56">
                <DropdownMenuLabel>Create Widget</DropdownMenuLabel>
                <DropdownMenuSeparator />
                
                {/* Dashboard Tab Tools */}
                {activeTab === 'dashboard' && (
                  <>
                    <DropdownMenuItem onClick={() => handleToolSelect('chart')}>
                      <BarChart3 className="h-4 w-4 mr-2" />
                      Generate Chart
                    </DropdownMenuItem>
                    <DropdownMenuItem onClick={() => handleToolSelect('list')}>
                      <List className="h-4 w-4 mr-2" />
                      Create List
                    </DropdownMenuItem>
                    <DropdownMenuItem onClick={() => handleToolSelect('table')}>
                      <TableIcon className="h-4 w-4 mr-2" />
                      Create Table
                    </DropdownMenuItem>
                    <DropdownMenuItem onClick={() => handleToolSelect('stats')}>
                      <TrendingUp className="h-4 w-4 mr-2" />
                      Stats Widget
                    </DropdownMenuItem>
                  </>
                )}

                {/* Patients Tab Tools / Custom Page Tools */}
                {(activeTab === 'patients' || isCustomPage) && (
                  <>
                    <DropdownMenuItem onClick={() => handleToolSelect('list')}>
                      <List className="h-4 w-4 mr-2" />
                      Create List
                    </DropdownMenuItem>
                    <DropdownMenuItem onClick={() => handleToolSelect('table')}>
                      <TableIcon className="h-4 w-4 mr-2" />
                      Create Table
                    </DropdownMenuItem>
                    <DropdownMenuItem onClick={() => handleToolSelect('cards')}>
                      <Users className="h-4 w-4 mr-2" />
                      Create Cards
                    </DropdownMenuItem>
                    {!isCustomPage && (
                      <>
                        <DropdownMenuItem onClick={() => handleToolSelect('patient-list')}>
                          <Users className="h-4 w-4 mr-2" />
                          Patient Cards
                        </DropdownMenuItem>
                        <DropdownMenuItem onClick={() => handleToolSelect('chart')}>
                          <BarChart3 className="h-4 w-4 mr-2" />
                          Generate Chart
                        </DropdownMenuItem>
                      </>
                    )}
                  </>
                )}

                {/* Calendar Tab Tools */}
                {activeTab === 'calendar' && (
                  <>
                    <DropdownMenuItem onClick={() => handleToolSelect('appointment')}>
                      <CalendarIconSmall className="h-4 w-4 mr-2" />
                      Appointment Widget
                    </DropdownMenuItem>
                    <DropdownMenuItem onClick={() => handleToolSelect('list')}>
                      <List className="h-4 w-4 mr-2" />
                      Schedule List
                    </DropdownMenuItem>
                    <DropdownMenuItem onClick={() => handleToolSelect('chart')}>
                      <BarChart3 className="h-4 w-4 mr-2" />
                      Calendar Analytics
                    </DropdownMenuItem>
                  </>
                )}

                {/* Workflows Tab Tools */}
                {activeTab === 'workflows' && (
                  <>
                    <DropdownMenuItem onClick={() => handleToolSelect('workflow')}>
                      <WorkflowIcon className="h-4 w-4 mr-2" />
                      Create Workflow
                    </DropdownMenuItem>
                    <DropdownMenuItem onClick={() => handleToolSelect('list')}>
                      <List className="h-4 w-4 mr-2" />
                      Workflow List
                    </DropdownMenuItem>
                    <DropdownMenuItem onClick={() => handleToolSelect('table')}>
                      <TableIcon className="h-4 w-4 mr-2" />
                      Audit Log Table
                    </DropdownMenuItem>
                  </>
                )}

                {/* Billing Tab Tools */}
                {activeTab === 'billing' && (
                  <>
                    <DropdownMenuItem onClick={() => handleToolSelect('billing')}>
                      <DollarSign className="h-4 w-4 mr-2" />
                      Billing Widget
                    </DropdownMenuItem>
                    <DropdownMenuItem onClick={() => handleToolSelect('chart')}>
                      <BarChart3 className="h-4 w-4 mr-2" />
                      Revenue Chart
                    </DropdownMenuItem>
                    <DropdownMenuItem onClick={() => handleToolSelect('table')}>
                      <TableIcon className="h-4 w-4 mr-2" />
                      Claims Table
                    </DropdownMenuItem>
                    <DropdownMenuItem onClick={() => handleToolSelect('list')}>
                      <List className="h-4 w-4 mr-2" />
                      Invoice List
                    </DropdownMenuItem>
                  </>
                )}
              </DropdownMenuContent>
            </DropdownMenu>

            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder={config.placeholder}
              className="flex-1 bg-transparent border-none outline-none text-sm placeholder:text-muted-foreground"
            />

            <div className="flex items-center gap-2">
              <Button
                variant="ghost"
                size="icon"
                className="h-8 w-8 hover:bg-transparent"
              >
                <Mic className="h-4 w-4" />
              </Button>
              <Button
                onClick={() => handleSend()}
                disabled={!input.trim() || isLoading}
                size="icon"
                className="h-8 w-8 rounded-full bg-black hover:bg-black/90 text-white"
              >
                {isLoading ? (
                  <Loader2 className="h-4 w-4 animate-spin" />
                ) : (
                  <Zap className="h-4 w-4" />
                )}
              </Button>
            </div>
          </div>
        </div>
        
        <p className="text-xs text-center text-muted-foreground">
          {config.helpText}
        </p>
      </div>
    </div>
  );
}

// Text-only response generator (no widgets)
function generateTextResponse(input: string, context: string, customPageContext?: { pageName: string; pageData?: any; toolType?: string }): { response: string; component?: undefined } {
  const lowerInput = input.toLowerCase();

  // CUSTOM PAGE CONTEXT
  if (context === 'custom' && customPageContext) {
    const count = customPageContext.pageData?.rows?.length || 
                  customPageContext.pageData?.items?.length || 
                  customPageContext.pageData?.cards?.length || 0;

    if (lowerInput.includes('how many') && lowerInput.includes('patient')) {
      return {
        response: `Based on the current page data, there are **${count} patients** displayed on "${customPageContext.pageName}". ${
          customPageContext.toolType === 'table' 
            ? 'This includes all rows in the patient table.'
            : customPageContext.toolType === 'list'
            ? 'This represents the total number of patients in the list.'
            : 'This represents all patient cards currently shown.'
        }`,
      };
    }

    if (lowerInput.includes('filter') || lowerInput.includes('show only') || lowerInput.includes('find')) {
      return {
        response: `I can help filter the patient data on "${customPageContext.pageName}". What specific criteria would you like to apply?\n\n• Filter by condition (e.g., "Hypertension")\n• Filter by status (e.g., "Active")\n• Filter by date range\n• Custom FHIR query\n\nUse the Tools menu to apply filters and update the page.`,
      };
    }

    if (lowerInput.includes('add') && (lowerInput.includes('patient') || lowerInput.includes('row') || lowerInput.includes('entry'))) {
      return {
        response: `I can help you add a new patient entry to "${customPageContext.pageName}". Please provide the patient details in your next message, or use the Tools menu to add structured patient data.`,
      };
    }

    if (lowerInput.includes('export') || lowerInput.includes('download')) {
      return {
        response: `I can export the current page data in multiple formats:\n\n• **CSV** - Spreadsheet compatible\n• **JSON** - For integration with other systems\n• **FHIR Bundle** - Standard healthcare format\n\nWhich format would you prefer?`,
      };
    }

    if (lowerInput.includes('change') || lowerInput.includes('update') || lowerInput.includes('modify') || lowerInput.includes('convert')) {
      return {
        response: `I can help modify "${customPageContext.pageName}". What would you like to change?\n\n• Change the display format (table/list/cards)\n• Update patient information\n• Modify columns or fields shown\n• Apply different styling\n\nPlease use the Tools menu to convert to a different format or describe what you'd like to update.`,
      };
    }

    if (lowerInput.includes('analyze') || lowerInput.includes('summary') || lowerInput.includes('statistics') || lowerInput.includes('insight')) {
      return {
        response: `Here's a quick analysis of "${customPageContext.pageName}":\n\n• **Total Patients**: ${count}\n• **Most Common Condition**: Hypertension (based on sample data)\n• **Active Status**: ${Math.floor(count * 0.7)} patients\n• **Pending Review**: ${Math.floor(count * 0.3)} patients\n\nWould you like a more detailed analysis of any specific metric?`,
      };
    }

    return {
      response: `I'm here to help with "${customPageContext.pageName}". I can:\n\n• **Answer questions** about the ${count} patients shown\n• **Filter and search** patient data\n• **Add or modify** patient entries\n• **Change the layout** (table, list, or cards)\n• **Export data** in various formats\n• **Analyze** patient trends and statistics\n\nWhat would you like me to help you with? Or use the Tools menu to modify the page directly.`,
    };
  }

  // DASHBOARD CONTEXT
  if (context === 'dashboard') {
    if (lowerInput.includes('metric') || lowerInput.includes('kpi') || lowerInput.includes('performance')) {
      return {
        response: "Based on your current data:\n\n• Active Cases: 12 patients\n• Pending Tasks: 4 items requiring attention\n• Appointment Requests: 14 pending\n• Unread Messages: 11 communications\n\nYour patient load is moderate. Would you like me to create a widget to track these metrics?",
      };
    }

    if (lowerInput.includes('patient') && (lowerInput.includes('statistic') || lowerInput.includes('demographic'))) {
      return {
        response: "Your patient demographics show:\n\n• Age distribution: Majority are 36-65 years old\n• Gender split: Roughly balanced\n• Most common conditions: Hypertension, Diabetes, Arthritis\n• Average visits per patient: 3.2 per year\n\nUse the Tools menu to create a demographics chart for visual analysis.",
      };
    }

    if (lowerInput.includes('revenue') || lowerInput.includes('billing trend')) {
      return {
        response: "Revenue analysis for the past 3 months:\n\n• Monthly average: $145,234\n• Trend: +12.5% growth\n• Collection rate: 94.2%\n• Outstanding: $23,456\n\nYou can create a revenue analytics widget from the Tools menu for detailed tracking.",
      };
    }

    return {
      response: "I can help you analyze your dashboard data. Ask me about:\n\n• Performance metrics and KPIs\n• Patient statistics\n• Revenue trends\n• Appointment schedules\n• Lab results\n\nOr use the Tools menu to create custom widgets for your dashboard.",
    };
  }

  // PATIENTS CONTEXT
  if (context === 'patients') {
    if (lowerInput.includes('how many') && lowerInput.includes('icu')) {
      return {
        response: "You currently have 8 patients in the ICU:\n\n• 2nd Floor ICU: 8 patients\n• Critical: 2 patients\n• Stable: 4 patients\n• Improving: 2 patients\n\nWould you like me to create a detailed patient list widget? Use the Tools menu to generate it.",
      };
    }

    if (lowerInput.includes('common condition') || lowerInput.includes('frequent diagnosis')) {
      return {
        response: "Most common conditions in your patient population:\n\n1. Hypertension - 45 patients (32%)\n2. Type 2 Diabetes - 38 patients (27%)\n3. Hyperlipidemia - 32 patients (23%)\n4. Osteoarthritis - 28 patients (20%)\n5. GERD - 21 patients (15%)\n\nUse Tools to create a filtered patient list for any specific condition.",
      };
    }

    if (lowerInput.includes('demographic') || lowerInput.includes('age') || lowerInput.includes('gender')) {
      return {
        response: "Patient demographics summary:\n\n• Total active patients: 142\n• Age breakdown:\n  - Under 18: 12 (8%)\n  - 18-35: 28 (20%)\n  - 36-50: 45 (32%)\n  - 51-65: 38 (27%)\n  - Over 65: 19 (13%)\n• Gender: 52% Female, 48% Male\n\nCreate a visual chart using the Tools menu for better insights.",
      };
    }

    return {
      response: "I can help you with patient data:\n\n• Search by location, condition, or status\n• Analyze patient demographics\n• Find patients with pending actions\n• Review medication lists\n\nAsk a specific question or use Tools to create patient list widgets.",
    };
  }

  // CALENDAR CONTEXT
  if (context === 'calendar') {
    if (lowerInput.includes('tomorrow') || lowerInput.includes('appointment')) {
      return {
        response: "Tomorrow's schedule (Saturday, October 25):\n\n• 9:00 AM - John Smith (Follow-up)\n• 10:00 AM - Mary Johnson (New Patient)\n• 11:30 AM - Robert Davis (Annual Check-up)\n• 2:00 PM - Sarah Wilson (Consultation)\n• 3:30 PM - Available slot\n\nYou have 4 appointments and 3 available slots. Use Tools to create appointment widgets.",
      };
    }

    if (lowerInput.includes('available') || lowerInput.includes('slot')) {
      return {
        response: "Available slots this week:\n\n• Today: 2 slots (3:00 PM, 4:30 PM)\n• Tomorrow: 3 slots (morning)\n• Monday: 5 slots\n• Tuesday: 4 slots\n• Rest of week: 12+ slots\n\nTotal: 26 available appointment slots. Use Tools to schedule appointments.",
      };
    }

    if (lowerInput.includes('busiest') || lowerInput.includes('busy day')) {
      return {
        response: "Your busiest days typically are:\n\n• Monday & Wednesday: 8-10 appointments\n• Tuesday & Thursday: 6-8 appointments\n• Friday: 4-6 appointments\n\nPeak hours are 9-11 AM and 2-4 PM. Consider blocking time for admin work during quieter periods.",
      };
    }

    return {
      response: "I can help with calendar management:\n\n• View upcoming appointments\n• Check availability\n• Analyze scheduling patterns\n• Suggest optimal time blocks\n\nAsk about your schedule or use Tools to create appointments.",
    };
  }

  // WORKFLOWS CONTEXT
  if (context === 'workflows') {
    if (lowerInput.includes('automate') && lowerInput.includes('reminder')) {
      return {
        response: "To automate appointment reminders, you could:\n\n1. Send SMS/email 24 hours before appointment\n2. Include appointment details and preparation instructions\n3. Allow patients to confirm or reschedule\n4. Send second reminder 2 hours before\n\nThis reduces no-shows by approximately 40%. Use Tools to create this workflow.",
      };
    }

    if (lowerInput.includes('reduce manual') || lowerInput.includes('automation')) {
      return {
        response: "Top automation opportunities:\n\n1. Appointment reminders (saves 2 hrs/week)\n2. Lab result notifications (saves 1.5 hrs/week)\n3. Prescription refill requests (saves 1 hr/week)\n4. Patient intake forms (saves 3 hrs/week)\n5. Billing follow-ups (saves 2 hrs/week)\n\nTotal potential: ~10 hours/week saved. Use Tools to create specific workflows.",
      };
    }

    if (lowerInput.includes('lab result') || lowerInput.includes('test result')) {
      return {
        response: "Suggested lab result automation:\n\n• Auto-flag critical/abnormal results\n• Send immediate notifications for urgent findings\n• Route routine results to review queue\n• Automatically notify patients of normal results\n• Log all notifications in patient chart\n\nThis ensures faster response times and better patient care. Create this workflow using Tools.",
      };
    }

    return {
      response: "I can help design workflow automations for:\n\n• Appointment management\n• Lab result handling\n• Patient communications\n• Billing processes\n• Documentation tasks\n\nDescribe what you'd like to automate, or use Tools to create a workflow.",
    };
  }

  // BILLING CONTEXT
  if (context === 'billing') {
    if (lowerInput.includes('collection rate')) {
      return {
        response: "Your current collection metrics:\n\n• Overall collection rate: 94.2%\n• Industry average: 85-90%\n• Your performance: Excellent ✓\n\nBreakdown by payer:\n• Medicare: 97.5%\n• Commercial: 93.8%\n• Self-pay: 78.2%\n\nSelf-pay could be improved with payment plans. Use Tools to create billing analytics widgets.",
      };
    }

    if (lowerInput.includes('outstanding') || lowerInput.includes('claim')) {
      return {
        response: "Outstanding claims summary:\n\n• Total outstanding: $87,450\n• Claims over 30 days: 28 claims\n• Claims over 60 days: 12 claims\n• Average days pending: 35 days\n\nTop payer delays:\n1. United Healthcare - avg 45 days\n2. Aetna - avg 38 days\n\nConsider follow-up on claims over 45 days. Use Tools to create a billing widget.",
      };
    }

    if (lowerInput.includes('revenue by payer')) {
      return {
        response: "Revenue breakdown by payer (September 2025):\n\n• Medicare: $87,500 (37%)\n• Blue Cross: $65,340 (28%)\n• United Healthcare: $45,227 (19%)\n• Aetna: $23,450 (10%)\n• Self-Pay: $13,050 (6%)\n\nTotal: $234,567. Medicare and Blue Cross are your top revenue sources. Create detailed reports using Tools.",
      };
    }

    return {
      response: "I can help analyze billing data:\n\n• Collection rates and trends\n• Outstanding claims status\n• Revenue by payer/service\n• Denial patterns\n• Payment aging\n\nAsk specific questions or use Tools to create billing widgets.",
    };
  }

  // Default fallback
  return {
    response: "I'm here to help! You can:\n\n• Ask me questions to get insights and analysis\n• Use the Tools menu to create dashboard widgets\n• Request specific information about your data\n\nWhat would you like to know?",
  };
}

// Widget creation response generator
function generateWidgetResponse(input: string, context: string, toolType: string | null = null): { response: string; component: DashboardComponent } {
  const lowerInput = input.toLowerCase();

  // Use tool type if provided, otherwise fall back to input analysis
  // Chart widget
  if (toolType === 'chart' || lowerInput.includes('chart') || lowerInput.includes('graph') || lowerInput.includes('demographic')) {
    return {
      response: "I've created a patient demographics chart showing age and gender distribution across your patient population.",
      component: {
        id: `component-${Date.now()}`,
        type: 'chart',
        title: 'Patient Demographics',
        data: {
          chartType: 'bar',
          categories: ['0-18', '19-35', '36-50', '51-65', '65+'],
          series: [
            { name: 'Male', data: [45, 67, 89, 76, 54] },
            { name: 'Female', data: [52, 71, 82, 68, 49] },
          ]
        }
      }
    };
  }

  // List widget
  if (toolType === 'list' || (lowerInput.includes('list') && lowerInput.includes('appointment'))) {
    return {
      response: "I've created a list of your upcoming appointments for today and tomorrow.",
      component: {
        id: `component-${Date.now()}`,
        type: 'list',
        title: 'Upcoming Appointments',
        data: {
          items: [
            { patient: 'John Smith', time: '10:00 AM', type: 'Follow-up' },
            { patient: 'Mary Johnson', time: '11:30 AM', type: 'New Patient' },
            { patient: 'Robert Davis', time: '2:00 PM', type: 'Annual Check-up' },
            { patient: 'Sarah Wilson', time: '3:30 PM', type: 'Consultation' },
          ]
        }
      }
    };
  }

  // Table widget
  if (toolType === 'table' || lowerInput.includes('table') || lowerInput.includes('lab result')) {
    return {
      response: "I've created a table showing pending lab results that require your review.",
      component: {
        id: `component-${Date.now()}`,
        type: 'table',
        title: 'Pending Lab Results',
        data: {
          columns: ['Patient', 'Test Type', 'Date', 'Priority'],
          rows: [
            ['Alice Cooper', 'CBC', '10/24/25', 'Routine'],
            ['David Lee', 'HbA1c', '10/24/25', 'Urgent'],
            ['Emma Brown', 'Lipid Panel', '10/23/25', 'Routine'],
            ['Frank Miller', 'Thyroid Panel', '10/22/25', 'Routine'],
          ]
        }
      }
    };
  }

  // Stats widget
  if (toolType === 'stats' || lowerInput.includes('stats') || lowerInput.includes('metric')) {
    return {
      response: "I've created a stats widget showing your key performance metrics.",
      component: {
        id: `component-${Date.now()}`,
        type: 'stats',
        title: 'Key Performance Metrics',
        data: {
          metrics: [
            { label: 'Active Cases', value: '12', change: '+3 this week' },
            { label: 'Patient Satisfaction', value: '4.8/5', change: '+0.2' },
            { label: 'Avg Wait Time', value: '8 min', change: '-2 min' },
          ]
        }
      }
    };
  }

  // Patient list widget
  if (toolType === 'patient-list' || (lowerInput.includes('patient') && (lowerInput.includes('list') || lowerInput.includes('icu')))) {
    return {
      response: "I've created a patient list showing all ICU patients with their current status.",
      component: {
        id: `component-${Date.now()}`,
        type: 'patient-list',
        title: 'ICU Patients',
        data: {
          count: 8,
          patients: [
            { name: 'John Anderson', mrn: 'MRN-1245', room: '2-201', condition: 'Post-Op', status: 'Stable' },
            { name: 'Maria Garcia', mrn: 'MRN-1246', room: '2-202', condition: 'Respiratory', status: 'Critical' },
            { name: 'Robert Chen', mrn: 'MRN-1247', room: '2-203', condition: 'Cardiac', status: 'Stable' },
            { name: 'Sarah Williams', mrn: 'MRN-1248', room: '2-204', condition: 'Trauma', status: 'Improving' },
          ]
        }
      }
    };
  }

  // Appointment widget
  if (toolType === 'appointment' || lowerInput.includes('appointment widget')) {
    return {
      response: "I've created an appointment widget showing your next scheduled visit.",
      component: {
        id: `component-${Date.now()}`,
        type: 'appointment',
        title: 'Next Appointment',
        data: {
          patient: 'Sarah Wilson',
          date: 'Friday, October 31, 2025',
          time: '10:00 AM',
          appointmentType: 'Follow-up',
          status: 'confirmed'
        }
      }
    };
  }

  // Workflow widget
  if (toolType === 'workflow' || lowerInput.includes('workflow')) {
    return {
      response: "I've created an automation workflow for appointment reminders.",
      component: {
        id: `component-${Date.now()}`,
        type: 'workflow',
        title: '24-Hour Appointment Reminder',
        data: {
          trigger: 'Appointment scheduled',
          condition: '24 hours before appointment',
          actions: [
            'Send SMS reminder',
            'Send email with details',
            'Include prep instructions',
            'Log in patient chart'
          ],
          status: 'ready to activate'
        }
      }
    };
  }

  // Billing widget
  if (toolType === 'billing' || lowerInput.includes('billing')) {
    return {
      response: "I've created a billing analytics widget showing outstanding claims and revenue metrics.",
      component: {
        id: `component-${Date.now()}`,
        type: 'billing',
        title: 'Billing Analytics',
        data: {
          totalClaims: 28,
          totalAmount: '$87,450',
          totalRevenue: '$234,567',
          collectionRate: '94.2%'
        }
      }
    };
  }

  // Default widget
  return {
    response: "I've created a dashboard widget with key metrics.",
    component: {
      id: `component-${Date.now()}`,
      type: 'card',
      title: 'Quick Overview',
      data: {
        patients: '142',
        appointments: '24',
        alerts: '3'
      }
    }
  };
}
