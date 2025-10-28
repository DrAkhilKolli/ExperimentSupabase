import { Home, Users, Calendar, Workflow, CreditCard, MessageSquare } from 'lucide-react';
import { cn } from './ui/utils';

interface MobileBottomNavProps {
  activeTab: string;
  onTabChange: (tab: string) => void;
  onOpenAssistant?: () => void;
}

export function MobileBottomNav({ activeTab, onTabChange, onOpenAssistant }: MobileBottomNavProps) {
  const navItems = [
    { id: 'dashboard', label: 'Home', icon: Home },
    { id: 'patients', label: 'Patients', icon: Users },
    { id: 'calendar', label: 'Calendar', icon: Calendar },
    { id: 'workflows', label: 'Workflows', icon: Workflow },
    { id: 'billing', label: 'Billing', icon: CreditCard },
  ];

  return (
    <div className="fixed bottom-0 left-0 right-0 z-50 bg-background border-t border-border safe-area-bottom">
      <nav className="flex items-center justify-around px-2 py-2 max-w-screen-xl mx-auto">
        {navItems.map((item) => {
          const Icon = item.icon;
          const isActive = activeTab === item.id;
          
          return (
            <button
              key={item.id}
              onClick={() => onTabChange(item.id)}
              className={cn(
                "flex flex-col items-center justify-center min-w-[60px] px-3 py-2 rounded-lg transition-all touch-manipulation",
                "active:scale-95 active:bg-accent/50",
                isActive 
                  ? "text-primary bg-primary/10" 
                  : "text-muted-foreground hover:text-foreground hover:bg-accent/50"
              )}
              aria-label={item.label}
              aria-current={isActive ? 'page' : undefined}
            >
              <Icon className={cn(
                "h-5 w-5 mb-1 transition-transform",
                isActive && "scale-110"
              )} />
              <span className="text-[10px] font-medium leading-none">
                {item.label}
              </span>
            </button>
          );
        })}
        
        {/* AI Assistant Quick Access */}
        {onOpenAssistant && (
          <button
            onClick={onOpenAssistant}
            className="flex flex-col items-center justify-center min-w-[60px] px-3 py-2 rounded-lg transition-all touch-manipulation text-muted-foreground hover:text-foreground hover:bg-accent/50 active:scale-95 active:bg-accent/50"
            aria-label="AI Assistant"
          >
            <MessageSquare className="h-5 w-5 mb-1" />
            <span className="text-[10px] font-medium leading-none">
              Assistant
            </span>
          </button>
        )}
      </nav>
    </div>
  );
}
