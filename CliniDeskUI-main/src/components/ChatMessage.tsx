import { ChatMessage as ChatMessageType } from '../contexts/PatientContext';
import { Avatar, AvatarFallback } from './ui/avatar';
import { Button } from './ui/button';
import { Card } from './ui/card';
import { Pencil } from 'lucide-react';
import { Badge } from './ui/badge';

interface ChatMessageProps {
  message: ChatMessageType;
  onEditResource?: (resourceId: string, resourceType: string) => void;
}

export function ChatMessage({ message, onEditResource }: ChatMessageProps) {
  const isUser = message.role === 'user';

  return (
    <div className={`flex gap-4 ${isUser ? 'justify-end' : 'justify-start'}`}>
      {!isUser && (
        <Avatar className="h-8 w-8 shrink-0">
          <AvatarFallback className="bg-primary text-primary-foreground">
            AI
          </AvatarFallback>
        </Avatar>
      )}
      <div className={`flex-1 max-w-3xl space-y-2 ${isUser ? 'flex flex-col items-end' : ''}`}>
        <div
          className={`rounded-2xl px-4 py-3 ${
            isUser
              ? 'bg-primary text-primary-foreground'
              : 'bg-muted'
          }`}
        >
          <p className="whitespace-pre-wrap">{message.content}</p>
        </div>

        {message.resources && message.resources.length > 0 && (
          <div className="space-y-2 w-full">
            {message.resources.map((resource) => (
              <Card key={resource.id} className="p-4">
                <div className="flex items-start justify-between gap-4">
                  <div className="flex-1">
                    <div className="flex items-center gap-2 mb-2">
                      <Badge variant="outline">{resource.resourceType}</Badge>
                      <span className="text-muted-foreground">
                        ID: {resource.id}
                      </span>
                    </div>
                    <pre className="text-sm overflow-auto">
                      {JSON.stringify(resource.data, null, 2)}
                    </pre>
                  </div>
                  <Button
                    size="sm"
                    variant="ghost"
                    onClick={() => onEditResource?.(resource.id, resource.resourceType)}
                  >
                    <Pencil className="h-4 w-4" />
                  </Button>
                </div>
              </Card>
            ))}
          </div>
        )}

        <p className="text-muted-foreground px-2">
          {new Date(message.timestamp).toLocaleTimeString()}
        </p>
      </div>
      {isUser && (
        <Avatar className="h-8 w-8 shrink-0">
          <AvatarFallback>U</AvatarFallback>
        </Avatar>
      )}
    </div>
  );
}
