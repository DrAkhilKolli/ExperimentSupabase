import { useState, useEffect } from 'react';
import { usePatient, Patient } from '../../contexts/PatientContext';
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';
import { Button } from '../ui/button';
import { Badge } from '../ui/badge';
import { Avatar, AvatarFallback } from '../ui/avatar';
import { DashboardComponent } from '../DashboardAIChat';
import { Responsive, WidthProvider, Layout } from 'react-grid-layout';
import 'react-grid-layout/css/styles.css';
import 'react-resizable/css/styles.css';
import { 
  FileText, 
  CheckCircle2, 
  CalendarCheck, 
  Mail,
  MoreVertical,
  RefreshCw,
  X,
  TrendingUp,
  TrendingDown,
  Clock,
  Pin,
  PinOff,
  GripVertical,
  Loader2,
} from 'lucide-react';

const ResponsiveGridLayout = WidthProvider(Responsive);

const mockStats = [
  { label: 'Active Cases', value: '12', icon: FileText },
  { label: 'Pending Tasks', value: '4', icon: CheckCircle2 },
  { label: 'Appointment Requests', value: '14', icon: CalendarCheck },
  { label: 'Unread Messages', value: '11', icon: Mail },
];

const mockSchedule = [
  { id: '1', title: 'OP Consultation', time: '09:00 am - 01:30 pm', color: 'bg-blue-100 dark:bg-blue-950 text-blue-700 dark:text-blue-300' },
  { id: '2', title: 'Procedure & Post-op', time: '03:00 pm - 05:00 pm', color: 'bg-pink-100 dark:bg-pink-950 text-pink-700 dark:text-pink-300' },
  { id: '3', title: 'Inpatient visits', time: '07:00 pm - 09:00 pm', color: 'bg-purple-100 dark:bg-purple-950 text-purple-700 dark:text-purple-300' },
];

const mockPatientVisits = [
  {
    id: 'pat-001',
    name: 'Narender Reddy K',
    age: '35',
    gender: 'Male',
    type: 'Fever',
    time: '09:00 AM',
    status: 'Walk-in',
    initials: 'NA',
    color: 'bg-blue-500'
  },
  {
    id: 'pat-002',
    name: 'Akhil Kolii',
    age: '31',
    gender: 'Male',
    type: '',
    time: '09:10 AM',
    status: 'Walk-in',
    initials: 'AK',
    color: 'bg-purple-500'
  },
  {
    id: 'pat-003',
    name: 'Sandeep Reddy',
    age: '31',
    gender: 'Male',
    type: '',
    time: '09:15 AM',
    status: 'Followup',
    initials: 'SR',
    color: 'bg-pink-500'
  },
  {
    id: 'pat-004',
    name: 'Sameera Kullam',
    age: '28',
    gender: 'Male',
    type: '',
    time: '09:20 AM',
    status: 'Telehealth',
    initials: 'SK',
    color: 'bg-indigo-500'
  },
];

const mockInPatients = [
  {
    id: 'inp-001',
    name: 'Narender Reddy K',
    age: '35',
    gender: 'Male',
    type: 'Fever',
    bedNumber: 'ICU 2',
    admitDate: 'Bed 310',
    initials: 'NA',
    color: 'bg-blue-500'
  }
];

const mockReferrals = [
  {
    id: 'ref-001',
    title: 'Cardiology Consult',
    patient: 'Anurudh Panguluri',
    details: 'Lat 1 / Male',
    from: 'Dr Akhil Kolii',
    status: 'Reject',
    priority: 'urgent'
  }
];

const mockPatients: Patient[] = [
  {
    id: 'pat-001',
    name: 'Narender Reddy K',
    dateOfBirth: '1988-03-15',
    gender: 'Male',
    mrn: 'MRN-001234',
  },
  {
    id: 'pat-002',
    name: 'Akhil Kolii',
    dateOfBirth: '1992-07-22',
    gender: 'Male',
    mrn: 'MRN-001235',
  },
  {
    id: 'pat-003',
    name: 'Sandeep Reddy',
    dateOfBirth: '1978-11-08',
    gender: 'Male',
    mrn: 'MRN-001236',
  },
  {
    id: 'pat-004',
    name: 'Sameera Kullam',
    dateOfBirth: '1995-05-30',
    gender: 'Male',
    mrn: 'MRN-001237',
  },
];

// Default layout for widgets - optimized for visual balance
const getDefaultLayouts = () => ({
  lg: [
    // Top row - Quick Stats takes full width for impact
    { i: 'widget-stats', x: 0, y: 0, w: 12, h: 2, minW: 6, maxW: 12, minH: 2, maxH: 3 },
    
    // Second row - Schedule and Patient Visits side by side
    { i: 'widget-schedule', x: 0, y: 2, w: 4, h: 4, minW: 3, maxW: 6, minH: 3, maxH: 6 },
    { i: 'widget-patient-visits', x: 4, y: 2, w: 8, h: 4, minW: 4, maxW: 12, minH: 3, maxH: 8 },
    
    // Third row - Inpatients and Referrals side by side
    { i: 'widget-inpatients', x: 0, y: 6, w: 6, h: 3, minW: 4, maxW: 8, minH: 2, maxH: 5 },
    { i: 'widget-referrals', x: 6, y: 6, w: 6, h: 3, minW: 4, maxW: 8, minH: 2, maxH: 5 },
    
    // Bottom - Pending Review
    { i: 'widget-pending', x: 0, y: 9, w: 12, h: 2, minW: 4, maxW: 12, minH: 2, maxH: 4 },
  ],
  md: [
    { i: 'widget-stats', x: 0, y: 0, w: 10, h: 2, minW: 6, maxW: 10, minH: 2, maxH: 3 },
    { i: 'widget-schedule', x: 0, y: 2, w: 10, h: 4, minW: 6, maxW: 10, minH: 3, maxH: 6 },
    { i: 'widget-patient-visits', x: 0, y: 6, w: 10, h: 4, minW: 6, maxW: 10, minH: 3, maxH: 8 },
    { i: 'widget-inpatients', x: 0, y: 10, w: 10, h: 3, minW: 6, maxW: 10, minH: 2, maxH: 5 },
    { i: 'widget-referrals', x: 0, y: 13, w: 10, h: 3, minW: 6, maxW: 10, minH: 2, maxH: 5 },
    { i: 'widget-pending', x: 0, y: 16, w: 10, h: 2, minW: 6, maxW: 10, minH: 2, maxH: 4 },
  ],
  sm: [
    { i: 'widget-stats', x: 0, y: 0, w: 6, h: 2, minW: 6, maxW: 6, minH: 2, maxH: 3 },
    { i: 'widget-schedule', x: 0, y: 2, w: 6, h: 4, minW: 6, maxW: 6, minH: 3, maxH: 6 },
    { i: 'widget-patient-visits', x: 0, y: 6, w: 6, h: 4, minW: 6, maxW: 6, minH: 3, maxH: 8 },
    { i: 'widget-inpatients', x: 0, y: 10, w: 6, h: 3, minW: 6, maxW: 6, minH: 2, maxH: 5 },
    { i: 'widget-referrals', x: 0, y: 13, w: 6, h: 3, minW: 6, maxW: 6, minH: 2, maxH: 5 },
    { i: 'widget-pending', x: 0, y: 16, w: 6, h: 2, minW: 6, maxW: 6, minH: 2, maxH: 4 },
  ],
  xs: [
    { i: 'widget-stats', x: 0, y: 0, w: 2, h: 2, minW: 2, maxW: 2, minH: 2, maxH: 3 },
    { i: 'widget-schedule', x: 0, y: 2, w: 2, h: 4, minW: 2, maxW: 2, minH: 3, maxH: 6 },
    { i: 'widget-patient-visits', x: 0, y: 6, w: 2, h: 5, minW: 2, maxW: 2, minH: 4, maxH: 8 },
    { i: 'widget-inpatients', x: 0, y: 11, w: 2, h: 3, minW: 2, maxW: 2, minH: 2, maxH: 5 },
    { i: 'widget-referrals', x: 0, y: 14, w: 2, h: 3, minW: 2, maxW: 2, minH: 2, maxH: 5 },
    { i: 'widget-pending', x: 0, y: 17, w: 2, h: 2, minW: 2, maxW: 2, minH: 2, maxH: 4 },
  ],
});

// Helper to get widget type constraints
const getWidgetConstraints = (type: string, breakpoint: string) => {
  const constraints: Record<string, any> = {
    'quick-stats': { minW: 6, maxW: 12, minH: 2, maxH: 3 },
    'schedule': { minW: 3, maxW: 6, minH: 3, maxH: 6 },
    'patient-visits': { minW: 4, maxW: 12, minH: 3, maxH: 8 },
    'inpatients': { minW: 4, maxW: 8, minH: 2, maxH: 5 },
    'referrals': { minW: 4, maxW: 8, minH: 2, maxH: 5 },
    'pending-review': { minW: 4, maxW: 12, minH: 2, maxH: 4 },
    // AI-generated widget defaults
    'stats': { minW: 3, maxW: 6, minH: 2, maxH: 4 },
    'chart': { minW: 4, maxW: 8, minH: 3, maxH: 6 },
    'list': { minW: 3, maxW: 6, minH: 3, maxH: 6 },
    'table': { minW: 4, maxW: 12, minH: 3, maxH: 8 },
    'card': { minW: 3, maxW: 6, minH: 2, maxH: 4 },
    'patient-list': { minW: 4, maxW: 8, minH: 3, maxH: 6 },
    'appointment': { minW: 3, maxW: 6, minH: 2, maxH: 4 },
    'workflow': { minW: 4, maxW: 8, minH: 3, maxH: 6 },
    'billing': { minW: 4, maxW: 8, minH: 2, maxH: 5 },
  };

  // Adjust constraints based on breakpoint
  const baseConstraints = constraints[type] || { minW: 3, maxW: 8, minH: 2, maxH: 6 };
  
  if (breakpoint === 'xs') {
    return { minW: 2, maxW: 2, minH: baseConstraints.minH, maxH: baseConstraints.maxH };
  } else if (breakpoint === 'sm') {
    return { minW: 6, maxW: 6, minH: baseConstraints.minH, maxH: baseConstraints.maxH };
  } else if (breakpoint === 'md') {
    return { 
      minW: Math.min(baseConstraints.minW + 2, 10), 
      maxW: 10, 
      minH: baseConstraints.minH, 
      maxH: baseConstraints.maxH 
    };
  }
  
  return baseConstraints;
};

// Default static widgets
const createDefaultWidgets = (): DashboardComponent[] => [
  {
    id: 'widget-stats',
    type: 'quick-stats',
    title: 'Quick Stats',
    data: { stats: mockStats },
    isPinned: true,
    size: { width: 0, height: 200 },
  },
  {
    id: 'widget-schedule',
    type: 'schedule',
    title: "Today's Schedule",
    data: { schedule: mockSchedule },
    isPinned: true,
    size: { width: 0, height: 300 },
  },
  {
    id: 'widget-patient-visits',
    type: 'patient-visits',
    title: 'Patient Visits Today',
    data: { visits: mockPatientVisits, patients: mockPatients },
    isPinned: true,
    size: { width: 0, height: 400 },
  },
  {
    id: 'widget-inpatients',
    type: 'inpatients',
    title: 'Active In-Patients',
    data: { inpatients: mockInPatients, patients: mockPatients },
    isPinned: true,
    size: { width: 0, height: 250 },
  },
  {
    id: 'widget-referrals',
    type: 'referrals',
    title: 'Referral Inbox',
    data: { referrals: mockReferrals },
    isPinned: false,
    size: { width: 0, height: 250 },
  },
  {
    id: 'widget-pending',
    type: 'pending-review',
    title: 'Pending Review',
    data: {},
    isPinned: false,
    size: { width: 0, height: 200 },
  },
];

interface DashboardTabProps {
  aiComponents?: DashboardComponent[];
  onRemoveComponent?: (componentId: string) => void;
  onUpdateComponent?: (componentId: string, updates: Partial<DashboardComponent>) => void;
  onPinComponent?: (componentId: string) => void;
  onRefreshComponent?: (componentId: string) => void;
  widgetsSectionRef?: React.RefObject<HTMLDivElement>;
}

export function DashboardTab({ 
  aiComponents = [], 
  onRemoveComponent,
  onUpdateComponent,
  onPinComponent,
  onRefreshComponent,
  widgetsSectionRef,
}: DashboardTabProps) {
  const { selectPatient, startNewSession } = usePatient();
  const [allWidgets, setAllWidgets] = useState<DashboardComponent[]>([]);
  const [layouts, setLayouts] = useState(getDefaultLayouts());

  // Initialize with default static widgets + AI widgets
  useEffect(() => {
    const savedLayout = localStorage.getItem('dashboard-layout-v2');
    const savedWidgets = localStorage.getItem('dashboard-widgets');
    
    if (savedLayout && savedWidgets) {
      try {
        const parsedLayouts = JSON.parse(savedLayout);
        const parsedWidgets = JSON.parse(savedWidgets);
        setLayouts(parsedLayouts);
        
        // Merge with AI components
        const staticWidgetIds = createDefaultWidgets().map(w => w.id);
        const staticWidgets = parsedWidgets.filter((w: DashboardComponent) => staticWidgetIds.includes(w.id));
        setAllWidgets([...staticWidgets, ...aiComponents]);
      } catch (e) {
        setAllWidgets([...createDefaultWidgets(), ...aiComponents]);
        setLayouts(getDefaultLayouts());
      }
    } else {
      setAllWidgets([...createDefaultWidgets(), ...aiComponents]);
      setLayouts(getDefaultLayouts());
    }
  }, []);

  // Update when AI components change
  useEffect(() => {
    setAllWidgets(prev => {
      const staticWidgetIds = createDefaultWidgets().map(w => w.id);
      const staticWidgets = prev.filter(w => staticWidgetIds.includes(w.id));
      
      // Create layout for new AI components - AUTOMATICALLY PIN THEM
      const newAIComponents = aiComponents.filter(
        ai => !prev.some(p => p.id === ai.id)
      ).map(component => ({
        ...component,
        isPinned: true  // Auto-pin new widgets
      }));
      
      if (newAIComponents.length > 0) {
        // Add new AI components to layout with smart positioning at the bottom of PINNED widgets
        setLayouts(prevLayouts => {
          const newLayouts = { ...prevLayouts };
          
          Object.keys(newLayouts).forEach(breakpoint => {
            const currentLayouts = newLayouts[breakpoint as keyof typeof newLayouts] as Layout[];
            
            // Find the maximum Y position of PINNED widgets only (not all widgets)
            const pinnedWidgetIds = [...staticWidgets.filter(w => w.isPinned).map(w => w.id)];
            const pinnedLayouts = currentLayouts.filter((item: Layout) => 
              pinnedWidgetIds.includes(item.i)
            );
            
            const maxY = pinnedLayouts.length > 0 
              ? Math.max(...pinnedLayouts.map((item: Layout) => item.y + item.h))
              : 0;
            
            newAIComponents.forEach((component, idx) => {
              const constraints = getWidgetConstraints(component.type, breakpoint);
              
              // Smart positioning based on breakpoint
              let x = 0;
              let w = constraints.minW;
              let h = 3; // Default height
              let y = maxY;
              
              if (breakpoint === 'lg') {
                // For large screens, place side by side (2 columns)
                w = 6;
                h = 3;
                x = (idx % 2) * 6;
                y = maxY + Math.floor(idx / 2) * 3;
              } else if (breakpoint === 'md') {
                // Medium screens - full width
                w = 10;
                h = 3;
                x = 0;
                y = maxY + idx * 3;
              } else if (breakpoint === 'sm') {
                // Small screens - full width
                w = 6;
                h = 3;
                x = 0;
                y = maxY + idx * 3;
              } else {
                // Extra small - full width
                w = 2;
                h = 3;
                x = 0;
                y = maxY + idx * 3;
              }
              
              currentLayouts.push({
                i: component.id,
                x,
                y,
                w,
                h,
                minW: constraints.minW,
                maxW: constraints.maxW,
                minH: constraints.minH,
                maxH: constraints.maxH,
              });
            });
          });
          
          // Auto-save the updated layout
          localStorage.setItem('dashboard-layout-v2', JSON.stringify(newLayouts));
          return newLayouts;
        });
      }
      
      // Merge and update all widgets
      const allUpdatedWidgets = [...staticWidgets, ...aiComponents.map(component => ({
        ...component,
        isPinned: prev.find(p => p.id === component.id)?.isPinned ?? true  // Default to pinned for new widgets
      }))];
      
      // Auto-save widget states
      const staticToSave = allUpdatedWidgets.filter(w => staticWidgetIds.includes(w.id));
      localStorage.setItem('dashboard-widgets', JSON.stringify(staticToSave));
      
      return allUpdatedWidgets;
    });
  }, [aiComponents]);

  // Save layout to localStorage - merge changes from both sections
  const handleLayoutChange = (currentLayout: Layout[], allLayoutsFromSection: any, isPinnedSection: boolean) => {
    setLayouts(prevLayouts => {
      // Merge the layouts from the section that changed with the other section
      const otherWidgets = isPinnedSection ? unpinnedWidgets : pinnedWidgets;
      
      const mergedLayouts: any = {};
      Object.keys(allLayoutsFromSection).forEach(breakpoint => {
        const sectionLayouts = allLayoutsFromSection[breakpoint];
        const otherLayouts = (prevLayouts[breakpoint as keyof typeof prevLayouts] || []).filter(
          (l: Layout) => otherWidgets.some(w => w.id === l.i)
        );
        mergedLayouts[breakpoint] = [...sectionLayouts, ...otherLayouts];
      });
      
      // Auto-save layout and widgets
      localStorage.setItem('dashboard-layout-v2', JSON.stringify(mergedLayouts));
      
      // Also save widget states
      const staticWidgetIds = createDefaultWidgets().map(w => w.id);
      const staticWidgets = allWidgets.filter(w => staticWidgetIds.includes(w.id));
      localStorage.setItem('dashboard-widgets', JSON.stringify(staticWidgets));
      
      return mergedLayouts;
    });
  };

  const handlePatientSelect = async (patient: Patient) => {
    selectPatient(patient);
    startNewSession('General Consultation');
  };

  // Separate pinned and unpinned
  const pinnedWidgets = allWidgets.filter(w => w.isPinned);
  const unpinnedWidgets = allWidgets.filter(w => !w.isPinned);

  // Filter layouts for each section
  const pinnedLayouts = {
    lg: (layouts.lg || []).filter((l: Layout) => pinnedWidgets.some(w => w.id === l.i)),
    md: (layouts.md || []).filter((l: Layout) => pinnedWidgets.some(w => w.id === l.i)),
    sm: (layouts.sm || []).filter((l: Layout) => pinnedWidgets.some(w => w.id === l.i)),
    xs: (layouts.xs || []).filter((l: Layout) => pinnedWidgets.some(w => w.id === l.i)),
  };

  const unpinnedLayouts = {
    lg: (layouts.lg || []).filter((l: Layout) => unpinnedWidgets.some(w => w.id === l.i)),
    md: (layouts.md || []).filter((l: Layout) => unpinnedWidgets.some(w => w.id === l.i)),
    sm: (layouts.sm || []).filter((l: Layout) => unpinnedWidgets.some(w => w.id === l.i)),
    xs: (layouts.xs || []).filter((l: Layout) => unpinnedWidgets.some(w => w.id === l.i)),
  };

  const handleRemove = (id: string) => {
    const staticWidgetIds = createDefaultWidgets().map(w => w.id);
    if (staticWidgetIds.includes(id)) {
      // For static widgets, just move to unpinned (same as unpinning)
      setAllWidgets(prev => {
        const updated = prev.map(w => 
          w.id === id ? { ...w, isPinned: false } : w
        );
        
        // Auto-save updated widgets
        const staticWidgets = updated.filter(w => staticWidgetIds.includes(w.id));
        localStorage.setItem('dashboard-widgets', JSON.stringify(staticWidgets));
        
        return updated;
      });
    } else {
      // Remove AI widgets completely
      setAllWidgets(prev => prev.filter(w => w.id !== id));
      setLayouts(prevLayouts => {
        const newLayouts = { ...prevLayouts };
        Object.keys(newLayouts).forEach(breakpoint => {
          newLayouts[breakpoint as keyof typeof newLayouts] = 
            (newLayouts[breakpoint as keyof typeof newLayouts] as Layout[]).filter((item: Layout) => item.i !== id);
        });
        localStorage.setItem('dashboard-layout-v2', JSON.stringify(newLayouts));
        return newLayouts;
      });
      onRemoveComponent?.(id);
    }
  };

  const handlePin = (id: string) => {
    setAllWidgets(prev => {
      const widget = prev.find(w => w.id === id);
      const willBecomePinned = widget && !widget.isPinned;
      
      const updated = prev.map(w => 
        w.id === id ? { ...w, isPinned: !w.isPinned } : w
      );
      
      // When pinning, move to bottom of pinned widgets
      if (willBecomePinned) {
        setLayouts(prevLayouts => {
          const newLayouts = { ...prevLayouts };
          
          Object.keys(newLayouts).forEach(breakpoint => {
            const currentLayouts = newLayouts[breakpoint as keyof typeof newLayouts] as Layout[];
            const widgetLayout = currentLayouts.find((l: Layout) => l.i === id);
            
            if (widgetLayout) {
              // Find max Y of pinned widgets
              const pinnedWidgetIds = updated.filter(w => w.isPinned && w.id !== id).map(w => w.id);
              const pinnedLayouts = currentLayouts.filter((item: Layout) => 
                pinnedWidgetIds.includes(item.i)
              );
              
              const maxY = pinnedLayouts.length > 0 
                ? Math.max(...pinnedLayouts.map((item: Layout) => item.y + item.h))
                : 0;
              
              // Move widget to bottom of pinned section
              widgetLayout.y = maxY;
              widgetLayout.x = 0;
              
              // Set default width based on breakpoint
              if (breakpoint === 'lg') {
                widgetLayout.w = 6;
              } else if (breakpoint === 'md') {
                widgetLayout.w = 10;
              } else if (breakpoint === 'sm') {
                widgetLayout.w = 6;
              } else {
                widgetLayout.w = 2;
              }
            }
          });
          
          localStorage.setItem('dashboard-layout-v2', JSON.stringify(newLayouts));
          return newLayouts;
        });
      }
      // When unpinning, move to top of unpinned widgets
      else if (widget && widget.isPinned) {
        setLayouts(prevLayouts => {
          const newLayouts = { ...prevLayouts };
          
          Object.keys(newLayouts).forEach(breakpoint => {
            const currentLayouts = newLayouts[breakpoint as keyof typeof newLayouts] as Layout[];
            const widgetLayout = currentLayouts.find((l: Layout) => l.i === id);
            
            if (widgetLayout) {
              // Find max Y of unpinned widgets
              const unpinnedWidgetIds = updated.filter(w => !w.isPinned && w.id !== id).map(w => w.id);
              const unpinnedLayouts = currentLayouts.filter((item: Layout) => 
                unpinnedWidgetIds.includes(item.i)
              );
              
              const maxY = unpinnedLayouts.length > 0 
                ? Math.max(...unpinnedLayouts.map((item: Layout) => item.y + item.h))
                : 0;
              
              // Move widget to bottom of unpinned section
              widgetLayout.y = maxY;
              widgetLayout.x = 0;
              
              // Set default width based on breakpoint
              if (breakpoint === 'lg') {
                widgetLayout.w = 6;
              } else if (breakpoint === 'md') {
                widgetLayout.w = 10;
              } else if (breakpoint === 'sm') {
                widgetLayout.w = 6;
              } else {
                widgetLayout.w = 2;
              }
            }
          });
          
          localStorage.setItem('dashboard-layout-v2', JSON.stringify(newLayouts));
          return newLayouts;
        });
      }
      
      // Auto-save updated widgets
      const staticWidgetIds = createDefaultWidgets().map(w => w.id);
      const staticWidgets = updated.filter(w => staticWidgetIds.includes(w.id));
      localStorage.setItem('dashboard-widgets', JSON.stringify(staticWidgets));
      
      return updated;
    });
    onPinComponent?.(id);
  };

  const renderWidget = (widget: DashboardComponent) => (
    <div key={widget.id} className="h-full w-full">
      <WidgetRenderer
        widget={widget}
        onRemove={handleRemove}
        onPin={handlePin}
        onRefresh={onRefreshComponent}
        onPatientSelect={handlePatientSelect}
      />
    </div>
  );

  return (
    <div className="space-y-6">
      {/* Pinned Widgets Section */}
      {pinnedWidgets.length > 0 && (
        <div className="space-y-4">
          <div className="flex items-center gap-2">
            <h3 className="text-sm text-muted-foreground">
              Pinned Widgets
            </h3>
          </div>
          <ResponsiveGridLayout
            className="layout"
            layouts={pinnedLayouts}
            breakpoints={{ lg: 1200, md: 996, sm: 768, xs: 480 }}
            cols={{ lg: 12, md: 10, sm: 6, xs: 2 }}
            rowHeight={90}
            margin={[16, 16]}
            containerPadding={[0, 0]}
            isDraggable={true}
            isResizable={true}
            onLayoutChange={(layout, layouts) => handleLayoutChange(layout, layouts, true)}
            draggableHandle=".drag-handle"
          >
            {pinnedWidgets.map(renderWidget)}
          </ResponsiveGridLayout>
        </div>
      )}

      {/* Unpinned Widgets Section */}
      {unpinnedWidgets.length > 0 && (
        <div ref={widgetsSectionRef} className="space-y-4 border-t pt-6 mt-6">
          <div className="flex items-center gap-2">
            <h3 className="text-sm text-muted-foreground">
              Quick Analysis Widgets
            </h3>
            <span className="text-xs text-muted-foreground">
              (Pin widgets to keep them on dashboard)
            </span>
          </div>
          <ResponsiveGridLayout
            className="layout"
            layouts={unpinnedLayouts}
            breakpoints={{ lg: 1200, md: 996, sm: 768, xs: 480 }}
            cols={{ lg: 12, md: 10, sm: 6, xs: 2 }}
            rowHeight={90}
            margin={[16, 16]}
            containerPadding={[0, 0]}
            isDraggable={true}
            isResizable={true}
            onLayoutChange={(layout, layouts) => handleLayoutChange(layout, layouts, false)}
            draggableHandle=".drag-handle"
          >
            {unpinnedWidgets.map(renderWidget)}
          </ResponsiveGridLayout>
        </div>
      )}
    </div>
  );
}

// Widget renderer with hover controls
function WidgetRenderer({
  widget,
  onRemove,
  onPin,
  onRefresh,
  onPatientSelect,
}: {
  widget: DashboardComponent;
  onRemove?: (id: string) => void;
  onPin?: (id: string) => void;
  onRefresh?: (id: string) => void;
  onPatientSelect?: (patient: Patient) => void;
}) {
  const [isHovered, setIsHovered] = useState(false);
  const [processingPatientId, setProcessingPatientId] = useState<string | null>(null);

  const renderContent = () => {
    // Static widget types
    if (widget.type === 'quick-stats') {
      return (
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 overflow-auto max-h-full">
          {widget.data.stats?.map((stat: any, idx: number) => (
            <div key={idx} className="text-center min-w-0">
              <p className="text-muted-foreground mb-2 text-sm truncate">{stat.label}</p>
              <p className="text-3xl truncate">{stat.value}</p>
            </div>
          ))}
        </div>
      );
    }

    if (widget.type === 'schedule') {
      return (
        <div className="space-y-2 overflow-auto max-h-full">
          {widget.data.schedule?.map((item: any) => (
            <div
              key={item.id}
              className={`p-3 rounded-lg ${item.color} flex items-center justify-between min-w-0`}
            >
              <span className="truncate">{item.title}</span>
              <span className="shrink-0 ml-2 text-sm">{item.time}</span>
            </div>
          ))}
        </div>
      );
    }

    if (widget.type === 'patient-visits') {
      return (
        <div className="space-y-3 overflow-auto max-h-full">
          {widget.data.visits?.map((patient: any) => (
            <div
              key={patient.id}
              className="flex items-center justify-between p-3 rounded-lg border hover:bg-accent/50 transition-colors min-w-0"
            >
              <div className="flex items-center gap-3 flex-1 min-w-0">
                <Avatar className={patient.color}>
                  <AvatarFallback className="text-white">
                    {patient.initials}
                  </AvatarFallback>
                </Avatar>
                <div className="flex-1 min-w-0">
                  <p className="font-medium truncate">{patient.name}</p>
                  <p className="text-muted-foreground text-sm truncate">
                    {patient.age} Y | {patient.gender} {patient.type && `• ${patient.type}`}
                  </p>
                </div>
              </div>
              <div className="flex items-center gap-3 shrink-0">
                <div className="text-right mr-2">
                  <p className="text-muted-foreground text-xs">{patient.status}</p>
                  <p className="text-muted-foreground text-xs">{patient.time}</p>
                </div>
                <Button
                  size="sm"
                  disabled={processingPatientId !== null}
                  onClick={async () => {
                    if (processingPatientId) return;
                    const patientData = widget.data.patients?.find((p: Patient) => p.id === patient.id);
                    if (patientData && onPatientSelect) {
                      setProcessingPatientId(patient.id);
                      try {
                        await onPatientSelect(patientData);
                      } finally {
                        setProcessingPatientId(null);
                      }
                    }
                  }}
                >
                  {processingPatientId === patient.id ? (
                    <>
                      <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                      Starting...
                    </>
                  ) : (
                    'Start'
                  )}
                </Button>
              </div>
            </div>
          ))}
        </div>
      );
    }

    if (widget.type === 'inpatients') {
      return (
        <div className="space-y-3 overflow-auto max-h-full">
          {widget.data.inpatients?.map((patient: any) => (
            <div key={patient.id} className="flex items-center justify-between min-w-0">
              <div className="flex items-center gap-3 flex-1 min-w-0">
                <Avatar className={patient.color}>
                  <AvatarFallback className="text-white">
                    {patient.initials}
                  </AvatarFallback>
                </Avatar>
                <div className="min-w-0">
                  <p className="font-medium truncate">{patient.name}</p>
                  <p className="text-muted-foreground text-sm truncate">
                    {patient.age} Year | {patient.gender} • {patient.type}
                  </p>
                </div>
              </div>
              <div className="flex items-center gap-3 shrink-0">
                <div className="text-right">
                  <p className="font-medium text-sm">{patient.bedNumber}</p>
                  <p className="text-muted-foreground text-xs">{patient.admitDate}</p>
                </div>
                <Button size="sm" variant="secondary">
                  Examine
                </Button>
              </div>
            </div>
          ))}
        </div>
      );
    }

    if (widget.type === 'referrals') {
      return (
        <div className="space-y-3 overflow-auto max-h-full">
          {widget.data.referrals?.map((referral: any) => (
            <div key={referral.id} className="p-4 border rounded-lg min-w-0">
              <div className="flex items-start justify-between gap-2 mb-2 min-w-0">
                <div className="min-w-0 flex-1">
                  <h4 className="font-medium truncate">{referral.title}</h4>
                  <p className="text-muted-foreground text-sm truncate">
                    {referral.patient} | {referral.details}
                  </p>
                  <p className="text-muted-foreground text-sm truncate">From: {referral.from}</p>
                </div>
                <div className="flex gap-2 shrink-0">
                  <Badge variant="secondary">{referral.status}</Badge>
                  <Button size="sm" variant="default">
                    Accept
                  </Button>
                </div>
              </div>
            </div>
          ))}
        </div>
      );
    }

    if (widget.type === 'pending-review') {
      return (
        <div className="text-center py-8 text-muted-foreground">
          No pending reviews
        </div>
      );
    }

    // AI-generated widget types (existing)
    if (widget.type === 'stats') {
      return (
        <div className="space-y-3 overflow-auto max-h-full">
          {widget.data.metrics?.map((metric: any, idx: number) => (
            <div key={idx} className="flex items-center justify-between">
              <span className="text-sm text-muted-foreground">{metric.label}</span>
              <div className="flex items-center gap-2">
                <span className="font-semibold">{metric.value}</span>
                <span
                  className={`text-xs flex items-center gap-1 ${
                    metric.change.startsWith('+') ? 'text-green-600' : 'text-red-600'
                  }`}
                >
                  {metric.change.startsWith('+') ? (
                    <TrendingUp className="h-3 w-3" />
                  ) : (
                    <TrendingDown className="h-3 w-3" />
                  )}
                  {metric.change}
                </span>
              </div>
            </div>
          ))}
        </div>
      );
    }

    if (widget.type === 'chart') {
      return (
        <div className="w-full h-full flex flex-col overflow-hidden">
          <div className="flex-1 flex items-end justify-around gap-1 px-2 min-h-0">
            {widget.data.categories?.map((category: string, idx: number) => (
              <div key={idx} className="flex-1 flex flex-col items-center gap-2 min-w-0">
                <div className="flex gap-0.5 w-full h-32">
                  {widget.data.series?.map((series: any, sIdx: number) => (
                    <div
                      key={sIdx}
                      className={`flex-1 rounded-t ${
                        sIdx === 0 ? 'bg-blue-500' : 'bg-purple-500'
                      }`}
                      style={{ height: `${(series.data[idx] / 100) * 100}%` }}
                    />
                  ))}
                </div>
                <span className="text-xs text-muted-foreground truncate w-full text-center">
                  {category}
                </span>
              </div>
            ))}
          </div>
          <div className="flex items-center justify-center gap-3 mt-3 flex-wrap">
            {widget.data.series?.map((series: any, idx: number) => (
              <div key={idx} className="flex items-center gap-1">
                <div
                  className={`h-3 w-3 rounded shrink-0 ${
                    idx === 0 ? 'bg-blue-500' : 'bg-purple-500'
                  }`}
                />
                <span className="text-xs text-muted-foreground">{series.name}</span>
              </div>
            ))}
          </div>
        </div>
      );
    }

    if (widget.type === 'list') {
      return (
        <div className="space-y-2 overflow-auto max-h-full">
          {widget.data.items?.map((item: any, idx: number) => (
            <div
              key={idx}
              className="flex items-center justify-between p-2 rounded hover:bg-accent/50 min-w-0"
            >
              <div className="flex items-center gap-2 min-w-0 flex-1">
                <Clock className="h-4 w-4 text-muted-foreground shrink-0" />
                <div className="min-w-0 flex-1">
                  <p className="text-sm font-medium truncate">{item.patient}</p>
                  <p className="text-xs text-muted-foreground truncate">{item.type}</p>
                </div>
              </div>
              <span className="text-sm shrink-0 ml-2">{item.time}</span>
            </div>
          ))}
        </div>
      );
    }

    if (widget.type === 'table') {
      return (
        <div className="overflow-auto max-h-full">
          <table className="w-full text-sm">
            <thead className="sticky top-0 bg-background">
              <tr className="border-b">
                {widget.data.columns?.map((col: string, idx: number) => (
                  <th
                    key={idx}
                    className="text-left p-2 text-muted-foreground whitespace-nowrap"
                  >
                    {col}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {widget.data.rows?.map((row: any[], rowIdx: number) => (
                <tr key={rowIdx} className="border-b last:border-0">
                  {row.map((cell, cellIdx) => (
                    <td key={cellIdx} className="p-2 whitespace-nowrap">
                      {cell}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      );
    }

    if (widget.type === 'card') {
      return (
        <div className="grid grid-cols-3 gap-4 overflow-auto max-h-full">
          {Object.entries(widget.data).map(([key, value], idx) => (
            <div key={idx} className="text-center min-w-0">
              <p className="text-2xl font-bold truncate">{value as string}</p>
              <p className="text-xs text-muted-foreground capitalize truncate">{key}</p>
            </div>
          ))}
        </div>
      );
    }

    if (widget.type === 'patient-list') {
      return (
        <div className="space-y-2 overflow-auto max-h-full">
          <div className="flex items-center justify-between mb-3">
            <span className="text-sm text-muted-foreground">
              Total: {widget.data.count} patients
            </span>
          </div>
          {widget.data.patients?.slice(0, 5).map((patient: any, idx: number) => (
            <div
              key={idx}
              className="p-3 rounded border hover:bg-accent/50 transition-colors min-w-0"
            >
              <div className="flex items-center justify-between gap-2 min-w-0">
                <div className="min-w-0 flex-1">
                  <p className="font-medium truncate">{patient.name}</p>
                  <p className="text-xs text-muted-foreground truncate">{patient.mrn}</p>
                </div>
                {patient.status && (
                  <Badge variant="outline" className="shrink-0">
                    {patient.status}
                  </Badge>
                )}
              </div>
            </div>
          ))}
        </div>
      );
    }

    if (widget.type === 'appointment') {
      return (
        <div className="space-y-3 overflow-auto max-h-full">
          <div className="p-3 rounded bg-accent/50">
            <div className="grid grid-cols-2 gap-2 text-sm">
              {widget.data.patient && (
                <div className="min-w-0">
                  <p className="text-muted-foreground text-xs">Patient</p>
                  <p className="font-medium truncate">{widget.data.patient}</p>
                </div>
              )}
              <div className="min-w-0">
                <p className="text-muted-foreground text-xs">Date</p>
                <p className="font-medium truncate">{widget.data.date}</p>
              </div>
              <div className="min-w-0">
                <p className="text-muted-foreground text-xs">Time</p>
                <p className="font-medium truncate">
                  {widget.data.time ||
                    `${widget.data.startTime} - ${widget.data.endTime}`}
                </p>
              </div>
              <div className="min-w-0">
                <p className="text-muted-foreground text-xs">Status</p>
                <Badge variant="outline" className="text-xs mt-1">
                  {widget.data.status}
                </Badge>
              </div>
            </div>
          </div>
        </div>
      );
    }

    if (widget.type === 'workflow') {
      return (
        <div className="space-y-3 overflow-auto max-h-full">
          <div className="space-y-2">
            <div className="min-w-0">
              <p className="text-xs text-muted-foreground">Trigger</p>
              <p className="text-sm font-medium truncate">{widget.data.trigger}</p>
            </div>
            {widget.data.condition && (
              <div className="min-w-0">
                <p className="text-xs text-muted-foreground">Condition</p>
                <p className="text-sm font-medium truncate">{widget.data.condition}</p>
              </div>
            )}
            <div>
              <p className="text-xs text-muted-foreground mb-1">
                {widget.data.actions ? 'Actions' : 'Steps'}
              </p>
              <ul className="space-y-1">
                {(widget.data.actions || widget.data.steps)?.map(
                  (action: string, idx: number) => (
                    <li key={idx} className="text-sm flex items-start gap-2 min-w-0">
                      <CheckCircle2 className="h-4 w-4 text-green-600 mt-0.5 shrink-0" />
                      <span className="break-words">{action}</span>
                    </li>
                  )
                )}
              </ul>
            </div>
            <Badge variant="secondary" className="text-xs">
              {widget.data.status}
            </Badge>
          </div>
        </div>
      );
    }

    if (widget.type === 'billing') {
      return (
        <div className="space-y-3 overflow-auto max-h-full">
          <div className="grid grid-cols-2 gap-3">
            {widget.data.totalClaims && (
              <div className="p-2 rounded bg-accent/50 min-w-0">
                <p className="text-xs text-muted-foreground truncate">Total Claims</p>
                <p className="text-xl font-bold truncate">{widget.data.totalClaims}</p>
              </div>
            )}
            {widget.data.totalAmount && (
              <div className="p-2 rounded bg-accent/50 min-w-0">
                <p className="text-xs text-muted-foreground truncate">Total Amount</p>
                <p className="text-xl font-bold truncate">{widget.data.totalAmount}</p>
              </div>
            )}
            {widget.data.totalRevenue && (
              <div className="p-2 rounded bg-accent/50 min-w-0">
                <p className="text-xs text-muted-foreground truncate">Revenue</p>
                <p className="text-xl font-bold truncate">{widget.data.totalRevenue}</p>
              </div>
            )}
            {widget.data.collectionRate && (
              <div className="p-2 rounded bg-accent/50 min-w-0">
                <p className="text-xs text-muted-foreground truncate">Collection Rate</p>
                <p className="text-xl font-bold truncate">
                  {widget.data.collectionRate}
                </p>
              </div>
            )}
          </div>
        </div>
      );
    }

    return null;
  };

  return (
    <div
      onMouseEnter={() => setIsHovered(true)}
      onMouseLeave={() => setIsHovered(false)}
      className="h-full w-full"
    >
      <Card className="h-full w-full flex flex-col rounded-2xl shadow-sm">
        <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2 shrink-0">
          <div className="flex items-center gap-2 min-w-0 flex-1">
            <div className="drag-handle cursor-move shrink-0">
              <GripVertical className="h-4 w-4 text-muted-foreground" />
            </div>
            <CardTitle className="text-sm font-medium truncate">{widget.title}</CardTitle>
            {widget.isPinned && (
              <Pin className="h-3 w-3 text-muted-foreground shrink-0" />
            )}
          </div>

          {/* Hover Controls */}
          {isHovered && (
            <div className="flex items-center gap-1 shrink-0">
              <Button
                variant="ghost"
                size="icon"
                className="h-6 w-6"
                onClick={() => onRefresh?.(widget.id)}
                title="Refresh data"
              >
                <RefreshCw className="h-3 w-3" />
              </Button>
              <Button
                variant="ghost"
                size="icon"
                className="h-6 w-6"
                onClick={() => onPin?.(widget.id)}
                title={widget.isPinned ? 'Unpin from dashboard' : 'Pin to dashboard'}
              >
                {widget.isPinned ? (
                  <PinOff className="h-3 w-3" />
                ) : (
                  <Pin className="h-3 w-3" />
                )}
              </Button>
              <Button
                variant="ghost"
                size="icon"
                className="h-6 w-6"
                onClick={() => onRemove?.(widget.id)}
                title="Remove widget"
              >
                <X className="h-3 w-3" />
              </Button>
            </div>
          )}
        </CardHeader>
        <CardContent className="flex-1 min-h-0 overflow-hidden p-4">
          {renderContent()}
        </CardContent>
      </Card>
    </div>
  );
}
