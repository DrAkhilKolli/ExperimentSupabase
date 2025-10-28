import { Bot, MessageSquare } from 'lucide-react';
import { Button } from './ui/button';
import { cn } from './ui/utils';

interface FloatingAssistantButtonProps {
  onClick?: () => void;
  hasUnread?: boolean;
  className?: string;
}

export function FloatingAssistantButton({ 
  onClick, 
  hasUnread = false,
  className 
}: FloatingAssistantButtonProps) {
  return (
    <Button
      onClick={onClick}
      size="lg"
      className={cn(
        "fixed bottom-20 right-4 z-40 h-14 w-14 rounded-full shadow-lg",
        "bg-primary text-primary-foreground hover:bg-primary/90",
        "touch-manipulation active:scale-95 transition-all",
        "md:bottom-6 md:right-6 md:h-16 md:w-16",
        className
      )}
      aria-label="Open AI Assistant"
    >
      <div className="relative">
        <Bot className="h-6 w-6 md:h-7 md:w-7" />
        {hasUnread && (
          <span className="absolute -top-1 -right-1 flex h-3 w-3">
            <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-destructive opacity-75"></span>
            <span className="relative inline-flex rounded-full h-3 w-3 bg-destructive"></span>
          </span>
        )}
      </div>
    </Button>
  );
}
