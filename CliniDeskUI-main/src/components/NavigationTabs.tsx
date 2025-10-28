import { 
  LayoutGrid,
  Users,
  Calendar as CalendarIcon,
  Workflow,
  CreditCard,
} from 'lucide-react';
import { cn } from './ui/utils';

interface NavigationTabsProps {
  activeTab: string;
  onTabChange: (tab: string) => void;
}

const tabs = [
  { value: 'dashboard', label: 'Dashboard', icon: LayoutGrid },
  { value: 'patients', label: 'Patients', icon: Users },
  { value: 'calendar', label: 'Calendar', icon: CalendarIcon },
  { value: 'workflows', label: 'Workflows', icon: Workflow },
  { value: 'billing', label: 'Billing', icon: CreditCard },
];

export function NavigationTabs({ activeTab, onTabChange }: NavigationTabsProps) {
  return (
    <div className="flex items-center gap-1">
      {tabs.map((tab) => {
        const Icon = tab.icon;
        // Custom pages belong to Patients tab, so show Patients as active when on a custom page
        const isExactMatch = activeTab === tab.value || (tab.value === 'patients' && activeTab.startsWith('custom-'));
        
        return (
          <button
            key={tab.value}
            onClick={() => onTabChange(tab.value)}
            className={cn(
              "flex items-center gap-2 px-4 py-2.5 rounded-t-md transition-all duration-200",
              "border-b-2 border-transparent",
              "hover:bg-accent/50",
              "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2",
              isExactMatch ? [
                "border-primary",
                "text-foreground",
              ] : [
                "text-muted-foreground",
              ]
            )}
          >
            <Icon className="h-4 w-4" />
            <span>{tab.label}</span>
          </button>
        );
      })}
    </div>
  );
}
