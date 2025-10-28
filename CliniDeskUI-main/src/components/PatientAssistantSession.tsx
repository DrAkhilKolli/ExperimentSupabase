import { useState, useEffect } from 'react';
import { Button } from './ui/button';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { Resizable } from 're-resizable';
import {
  Sparkles,
  List,
  Table as TableIcon,
  LayoutGrid,
  BarChart3,
  X,
  GripVertical,
  Pin,
  RefreshCw,
  ChevronLeft,
  MoreVertical,
  Share2,
  Edit3,
  Archive,
  Trash2,
} from 'lucide-react';
import { Badge } from './ui/badge';
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from './ui/dropdown-menu';
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from './ui/dialog';
import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
} from './ui/alert-dialog';
import { Input } from './ui/input';
import { toast } from 'sonner@2.0.3';
import { usePatientAssistant } from '../contexts/PatientAssistantContext';

export interface PatientWidget {
  id: string;
  type: 'list' | 'table' | 'cards' | 'chart';
  title: string;
  data: any;
  isPinned?: boolean;
  size?: { width: number; height: number };
  position?: { x: number; y: number };
}

interface PatientAssistantSessionProps {
  onBack: () => void;
}

export function PatientAssistantSession({ onBack }: PatientAssistantSessionProps) {
  const {
    getCurrentSession,
    updateSessionWidgets,
    deleteSession,
    archiveSession,
    renameSession,
  } = usePatientAssistant();
  
  const currentSession = getCurrentSession();
  const [widgets, setWidgets] = useState<PatientWidget[]>(currentSession?.widgets || []);
  const [shareDialogOpen, setShareDialogOpen] = useState(false);
  const [renameDialogOpen, setRenameDialogOpen] = useState(false);
  const [deleteDialogOpen, setDeleteDialogOpen] = useState(false);
  const [newName, setNewName] = useState(currentSession?.name || '');
  const [shareLink, setShareLink] = useState('');
  const [selectedTool, setSelectedTool] = useState<string | null>(null);
  const [query, setQuery] = useState('');
  const [isGenerating, setIsGenerating] = useState(false);

  const tools = [
    { id: 'list', name: 'Create List', icon: List, description: 'Generate filtered patient lists' },
    { id: 'table', name: 'Create Table', icon: TableIcon, description: 'Create data tables' },
    { id: 'cards', name: 'Create Cards', icon: LayoutGrid, description: 'Display patient cards' },
    { id: 'chart', name: 'Create Chart', icon: BarChart3, description: 'Visualize patient data' },
  ];

  // Auto-save widgets to session when they change
  useEffect(() => {
    if (currentSession && widgets !== currentSession.widgets) {
      updateSessionWidgets(currentSession.id, widgets);
    }
  }, [widgets]);

  if (!currentSession) {
    return (
      <div className="h-full flex items-center justify-center">
        <div className="text-center">
          <p className="text-muted-foreground mb-4">No session selected</p>
          <Button onClick={onBack}>Go Back</Button>
        </div>
      </div>
    );
  }

  const handleAddWidget = (widget: PatientWidget) => {
    setWidgets(prev => [...prev, widget]);
  };

  const handleRemoveWidget = (id: string) => {
    setWidgets(prev => prev.filter(w => w.id !== id));
  };

  const handlePinWidget = (id: string) => {
    setWidgets(prev =>
      prev.map(w => w.id === id ? { ...w, isPinned: !w.isPinned } : w)
    );
  };

  const handleUpdateWidget = (id: string, updates: Partial<PatientWidget>) => {
    setWidgets(prev =>
      prev.map(w => w.id === id ? { ...w, ...updates } : w)
    );
  };

  const handleShare = () => {
    setShareLink(`https://cliniDesk.app/assistant/${currentSession.id}`);
    setShareDialogOpen(true);
  };

  const handleRename = () => {
    setNewName(currentSession.name);
    setRenameDialogOpen(true);
  };

  const handleArchive = () => {
    archiveSession(currentSession.id);
    toast.success(currentSession.isArchived ? 'Session restored' : 'Session archived');
    onBack();
  };

  const handleDeleteConfirm = () => {
    setDeleteDialogOpen(true);
  };

  const confirmRename = () => {
    if (newName.trim()) {
      renameSession(currentSession.id, newName.trim());
      setRenameDialogOpen(false);
      toast.success('Session renamed');
    }
  };

  const confirmDelete = () => {
    deleteSession(currentSession.id);
    setDeleteDialogOpen(false);
    toast.success('Session deleted');
    onBack();
  };

  const copyShareLink = () => {
    navigator.clipboard.writeText(shareLink);
    toast.success('Link copied to clipboard');
  };

  const handleToolSelect = (toolId: string) => {
    setSelectedTool(toolId);
    
    const prompts: Record<string, string> = {
      list: 'Show patients with hypertension admitted in last 30 days',
      table: 'Create table of patients with pending lab results',
      cards: 'Display ICU patients with vital signs',
      chart: 'Chart patient age distribution by diagnosis',
    };
    
    setQuery(prompts[toolId] || '');
  };

  const handleGenerate = () => {
    if (!selectedTool || !query.trim()) {
      toast.error('Please select a tool and enter a query');
      return;
    }

    setIsGenerating(true);

    setTimeout(() => {
      const widget = generateWidget(selectedTool, query);
      handleAddWidget(widget);
      toast.success(`${widget.title} added to canvas`);
      setIsGenerating(false);
      setQuery('');
      setSelectedTool(null);
    }, 1500);
  };

  return (
    <>
      <div className="h-full flex flex-col">
        {/* Header */}
        <div className="border-b bg-background p-4">
          <div className="flex items-center gap-4">
            <Button variant="ghost" size="icon" onClick={onBack}>
              <ChevronLeft className="h-5 w-5" />
            </Button>
            <div className="flex items-center gap-3 flex-1">
              <div className="h-10 w-10 rounded-full bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center">
                <Sparkles className="h-5 w-5 text-white" />
              </div>
              <div className="flex-1">
                <div className="flex items-center gap-2">
                  <h2 className="font-semibold">{currentSession.name}</h2>
                  <Badge variant="secondary" className="text-xs">
                    Isolated Session
                  </Badge>
                </div>
                <p className="text-muted-foreground">Changes here only affect this session</p>
              </div>
            </div>
            
            {/* Session Actions */}
            <DropdownMenu>
              <DropdownMenuTrigger asChild>
                <Button variant="ghost" size="icon">
                  <MoreVertical className="h-5 w-5" />
                </Button>
              </DropdownMenuTrigger>
              <DropdownMenuContent align="end" className="w-48">
                <DropdownMenuItem onClick={handleShare}>
                  <Share2 className="h-4 w-4 mr-2" />
                  Share
                </DropdownMenuItem>
                <DropdownMenuItem onClick={handleRename}>
                  <Edit3 className="h-4 w-4 mr-2" />
                  Rename
                </DropdownMenuItem>
                <DropdownMenuItem onClick={handleArchive}>
                  <Archive className="h-4 w-4 mr-2" />
                  {currentSession.isArchived ? 'Restore' : 'Archive'}
                </DropdownMenuItem>
                <DropdownMenuSeparator />
                <DropdownMenuItem
                  onClick={handleDeleteConfirm}
                  className="text-destructive focus:text-destructive"
                >
                  <Trash2 className="h-4 w-4 mr-2" />
                  Delete
                </DropdownMenuItem>
              </DropdownMenuContent>
            </DropdownMenu>
          </div>
        </div>

      {/* Main Content */}
      <div className="flex-1 overflow-y-auto p-6">
        <div className="max-w-5xl mx-auto space-y-6">
          {/* Tool Selection */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Sparkles className="h-5 w-5 text-blue-600" />
                Select a Tool
              </CardTitle>
              <p className="text-sm text-muted-foreground mt-1">
                Create widgets for this session. Each session maintains its own independent data.
              </p>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                {tools.map((tool) => (
                  <button
                    key={tool.id}
                    onClick={() => handleToolSelect(tool.id)}
                    className={`p-4 rounded-lg border-2 transition-all hover:border-blue-500 hover:shadow-md ${
                      selectedTool === tool.id
                        ? 'border-blue-500 bg-blue-50 dark:bg-blue-950/30'
                        : 'border-border'
                    }`}
                  >
                    <tool.icon className="h-8 w-8 mx-auto mb-2 text-blue-600" />
                    <p className="font-medium">{tool.name}</p>
                    <p className="text-muted-foreground text-xs mt-1">{tool.description}</p>
                  </button>
                ))}
              </div>
            </CardContent>
          </Card>

          {/* Query Input */}
          {selectedTool && (
            <Card>
              <CardHeader>
                <CardTitle>Enter Your Query</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <textarea
                  value={query}
                  onChange={(e) => setQuery(e.target.value)}
                  placeholder="Describe what you want to create..."
                  className="w-full min-h-[100px] p-3 rounded-lg border bg-background resize-none"
                />
                <Button 
                  onClick={handleGenerate} 
                  disabled={isGenerating || !query.trim()}
                  className="w-full"
                >
                  {isGenerating ? 'Generating...' : 'Generate Widget'}
                </Button>
              </CardContent>
            </Card>
          )}

          {/* Generated Widgets */}
          {widgets.length > 0 && (
            <div className="space-y-4">
              <h3 className="font-medium flex items-center gap-2">
                <LayoutGrid className="h-5 w-5" />
                Generated Widgets ({widgets.length})
              </h3>
              
              <div className="space-y-4">
                {widgets.map((widget) => (
                  <Resizable
                    key={widget.id}
                    defaultSize={{
                      width: widget.size?.width || 600,
                      height: widget.size?.height || 400,
                    }}
                    minWidth={300}
                    minHeight={200}
                    onResizeStop={(e, direction, ref, d) => {
                      handleUpdateWidget(widget.id, {
                        size: {
                          width: (widget.size?.width || 600) + d.width,
                          height: (widget.size?.height || 400) + d.height,
                        },
                      });
                    }}
                    className="mb-4"
                  >
                    <Card className="h-full">
                      <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                        <div className="flex items-center gap-2">
                          <GripVertical className="h-4 w-4 text-muted-foreground cursor-move" />
                          <CardTitle className="text-sm">{widget.title}</CardTitle>
                        </div>
                        <div className="flex items-center gap-1">
                          <Button
                            variant="ghost"
                            size="icon"
                            className="h-7 w-7"
                            onClick={() => handlePinWidget(widget.id)}
                          >
                            <Pin className={`h-3.5 w-3.5 ${widget.isPinned ? 'fill-current' : ''}`} />
                          </Button>
                          <Button
                            variant="ghost"
                            size="icon"
                            className="h-7 w-7"
                          >
                            <RefreshCw className="h-3.5 w-3.5" />
                          </Button>
                          <Button
                            variant="ghost"
                            size="icon"
                            className="h-7 w-7"
                            onClick={() => handleRemoveWidget(widget.id)}
                          >
                            <X className="h-3.5 w-3.5" />
                          </Button>
                        </div>
                      </CardHeader>
                      <CardContent>
                        {renderWidgetContent(widget)}
                      </CardContent>
                    </Card>
                  </Resizable>
                ))}
              </div>
            </div>
          )}

          {widgets.length === 0 && !selectedTool && (
            <div className="text-center py-12 text-muted-foreground">
              <Sparkles className="h-12 w-12 mx-auto mb-4 opacity-50" />
              <p>Select a tool above to start creating patient widgets</p>
            </div>
          )}
        </div>
      </div>

      {/* Share Dialog */}
      <Dialog open={shareDialogOpen} onOpenChange={setShareDialogOpen}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Share Session</DialogTitle>
            <DialogDescription>
              Anyone with this link can view this assistant session
            </DialogDescription>
          </DialogHeader>
          <div className="space-y-4">
            <div className="flex gap-2">
              <Input value={shareLink} readOnly />
              <Button onClick={copyShareLink}>Copy</Button>
            </div>
            <p className="text-xs text-muted-foreground">
              Note: This is a demo link. In production, this would generate a secure shareable link.
            </p>
          </div>
          <DialogFooter>
            <Button variant="outline" onClick={() => setShareDialogOpen(false)}>
              Close
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>

      {/* Rename Dialog */}
      <Dialog open={renameDialogOpen} onOpenChange={setRenameDialogOpen}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Rename Session</DialogTitle>
            <DialogDescription>
              Enter a new name for this assistant session
            </DialogDescription>
          </DialogHeader>
          <div className="space-y-4">
            <Input
              value={newName}
              onChange={(e) => setNewName(e.target.value)}
              placeholder="Session name"
              onKeyDown={(e) => {
                if (e.key === 'Enter') {
                  confirmRename();
                }
              }}
            />
          </div>
          <DialogFooter>
            <Button variant="outline" onClick={() => setRenameDialogOpen(false)}>
              Cancel
            </Button>
            <Button onClick={confirmRename} disabled={!newName.trim()}>
              Rename
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>

      {/* Delete Confirmation Dialog */}
      <AlertDialog open={deleteDialogOpen} onOpenChange={setDeleteDialogOpen}>
        <AlertDialogContent>
          <AlertDialogHeader>
            <AlertDialogTitle>Delete Session?</AlertDialogTitle>
            <AlertDialogDescription>
              This action cannot be undone. This will permanently delete the session and all its widgets.
            </AlertDialogDescription>
          </AlertDialogHeader>
          <AlertDialogFooter>
            <AlertDialogCancel>Cancel</AlertDialogCancel>
            <AlertDialogAction onClick={confirmDelete} className="bg-destructive text-destructive-foreground hover:bg-destructive/90">
              Delete
            </AlertDialogAction>
          </AlertDialogFooter>
        </AlertDialogContent>
      </AlertDialog>
    </div>
    </>
  );
}

function generateWidget(toolType: string, query: string): PatientWidget {
  const id = `widget-${Date.now()}`;
  
  switch (toolType) {
    case 'list':
      return {
        id,
        type: 'list',
        title: 'Filtered Patient List',
        data: {
          patients: [
            { id: 'P001', name: 'John Doe', condition: 'Hypertension', admitDate: '2025-10-15' },
            { id: 'P002', name: 'Jane Smith', condition: 'Hypertension', admitDate: '2025-10-18' },
            { id: 'P003', name: 'Bob Johnson', condition: 'Hypertension', admitDate: '2025-10-20' },
            { id: 'P004', name: 'Alice Brown', condition: 'Hypertension', admitDate: '2025-10-22' },
          ],
        },
        size: { width: 600, height: 400 },
      };
    
    case 'table':
      return {
        id,
        type: 'table',
        title: 'Patient Lab Results',
        data: {
          columns: ['Patient ID', 'Name', 'Test', 'Status', 'Date'],
          rows: [
            ['P001', 'John Doe', 'Blood Count', 'Pending', '2025-10-23'],
            ['P002', 'Jane Smith', 'Lipid Panel', 'Pending', '2025-10-23'],
            ['P003', 'Bob Johnson', 'HbA1c', 'Pending', '2025-10-24'],
          ],
        },
        size: { width: 700, height: 350 },
      };
    
    case 'cards':
      return {
        id,
        type: 'cards',
        title: 'ICU Patient Overview',
        data: {
          patients: [
            { id: 'P001', name: 'John Doe', room: 'ICU-201', vitals: { hr: 72, bp: '120/80', temp: 98.6 } },
            { id: 'P002', name: 'Jane Smith', room: 'ICU-202', vitals: { hr: 78, bp: '130/85', temp: 99.1 } },
            { id: 'P003', name: 'Bob Johnson', room: 'ICU-203', vitals: { hr: 68, bp: '118/76', temp: 98.4 } },
          ],
        },
        size: { width: 800, height: 450 },
      };
    
    case 'chart':
      return {
        id,
        type: 'chart',
        title: 'Patient Age Distribution',
        data: {
          categories: ['0-18', '19-35', '36-50', '51-65', '65+'],
          values: [12, 28, 45, 38, 19],
        },
        size: { width: 600, height: 400 },
      };
    
    default:
      return {
        id,
        type: 'list',
        title: 'Patient Widget',
        data: {},
        size: { width: 600, height: 400 },
      };
  }
}

function renderWidgetContent(widget: PatientWidget) {
  switch (widget.type) {
    case 'list':
      return (
        <div className="space-y-2">
          {widget.data.patients?.map((patient: any) => (
            <div key={patient.id} className="p-3 border rounded-lg hover:bg-accent/50">
              <div className="flex items-center justify-between">
                <div>
                  <p className="font-medium">{patient.name}</p>
                  <p className="text-muted-foreground">{patient.condition}</p>
                </div>
                <p className="text-muted-foreground">{patient.admitDate}</p>
              </div>
            </div>
          ))}
        </div>
      );
    
    case 'table':
      return (
        <div className="overflow-auto">
          <table className="w-full">
            <thead>
              <tr className="border-b">
                {widget.data.columns?.map((col: string, idx: number) => (
                  <th key={idx} className="text-left p-2 font-medium">{col}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {widget.data.rows?.map((row: string[], idx: number) => (
                <tr key={idx} className="border-b hover:bg-accent/50">
                  {row.map((cell, cellIdx) => (
                    <td key={cellIdx} className="p-2">{cell}</td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      );
    
    case 'cards':
      return (
        <div className="grid grid-cols-2 gap-4">
          {widget.data.patients?.map((patient: any) => (
            <div key={patient.id} className="p-4 border rounded-lg">
              <p className="font-medium">{patient.name}</p>
              <p className="text-muted-foreground mb-2">{patient.room}</p>
              <div className="space-y-1">
                <p className="text-xs">HR: {patient.vitals.hr} bpm</p>
                <p className="text-xs">BP: {patient.vitals.bp}</p>
                <p className="text-xs">Temp: {patient.vitals.temp}°F</p>
              </div>
            </div>
          ))}
        </div>
      );
    
    case 'chart':
      return (
        <div className="h-64">
          <div className="flex items-end justify-around h-full gap-2 p-4">
            {widget.data.categories?.map((category: string, idx: number) => {
              const value = widget.data.values[idx];
              const maxValue = Math.max(...widget.data.values);
              const height = (value / maxValue) * 100;
              
              return (
                <div key={idx} className="flex-1 flex flex-col items-center gap-2">
                  <div 
                    className="w-full bg-blue-500 rounded-t transition-all hover:bg-blue-600"
                    style={{ height: `${height}%` }}
                  />
                  <p className="text-xs text-center">{category}</p>
                  <p className="text-xs font-medium">{value}</p>
                </div>
              );
            })}
          </div>
        </div>
      );
    
    default:
      return <p className="text-muted-foreground">No data available</p>;
  }
}
