import { useState } from 'react';
import { Button } from './ui/button';
import { Input } from './ui/input';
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
import { Badge } from './ui/badge';
import { ScrollArea } from './ui/scroll-area';
import {
  MoreVertical,
  Share2,
  Edit3,
  Archive,
  Trash2,
  Plus,
  Clock,
  Sparkles,
  ArchiveRestore,
} from 'lucide-react';
import { usePatientAssistant } from '../contexts/PatientAssistantContext';
import { toast } from 'sonner@2.0.3';

interface PatientAssistantSessionsPanelProps {
  onCreateSession: () => void;
}

export function PatientAssistantSessionsPanel({ onCreateSession }: PatientAssistantSessionsPanelProps) {
  const { sessions, selectSession, deleteSession, archiveSession, renameSession, currentSessionId } = usePatientAssistant();
  const [shareDialogOpen, setShareDialogOpen] = useState(false);
  const [renameDialogOpen, setRenameDialogOpen] = useState(false);
  const [deleteDialogOpen, setDeleteDialogOpen] = useState(false);
  const [selectedSessionId, setSelectedSessionId] = useState<string | null>(null);
  const [newName, setNewName] = useState('');
  const [shareLink, setShareLink] = useState('');
  const [showArchived, setShowArchived] = useState(false);

  const activeSessions = sessions.filter(s => !s.isArchived);
  const archivedSessions = sessions.filter(s => s.isArchived);
  const displaySessions = showArchived ? archivedSessions : activeSessions;

  const handleShare = (sessionId: string) => {
    setSelectedSessionId(sessionId);
    const session = sessions.find(s => s.id === sessionId);
    // Generate a mock share link
    setShareLink(`https://cliniDesk.app/assistant/${sessionId}`);
    setShareDialogOpen(true);
  };

  const handleRename = (sessionId: string) => {
    const session = sessions.find(s => s.id === sessionId);
    if (session) {
      setSelectedSessionId(sessionId);
      setNewName(session.name);
      setRenameDialogOpen(true);
    }
  };

  const handleDeleteConfirm = (sessionId: string) => {
    setSelectedSessionId(sessionId);
    setDeleteDialogOpen(true);
  };

  const handleArchive = (sessionId: string) => {
    archiveSession(sessionId);
    const session = sessions.find(s => s.id === sessionId);
    toast.success(session?.isArchived ? 'Session restored' : 'Session archived');
  };

  const confirmRename = () => {
    if (selectedSessionId && newName.trim()) {
      renameSession(selectedSessionId, newName.trim());
      setRenameDialogOpen(false);
      toast.success('Session renamed');
    }
  };

  const confirmDelete = () => {
    if (selectedSessionId) {
      deleteSession(selectedSessionId);
      setDeleteDialogOpen(false);
      toast.success('Session deleted');
    }
  };

  const copyShareLink = () => {
    navigator.clipboard.writeText(shareLink);
    toast.success('Link copied to clipboard');
  };

  const formatDate = (dateString: string) => {
    const date = new Date(dateString);
    const now = new Date();
    const diffMs = now.getTime() - date.getTime();
    const diffMins = Math.floor(diffMs / 60000);
    const diffHours = Math.floor(diffMs / 3600000);
    const diffDays = Math.floor(diffMs / 86400000);

    if (diffMins < 60) return `${diffMins}m ago`;
    if (diffHours < 24) return `${diffHours}h ago`;
    if (diffDays < 7) return `${diffDays}d ago`;
    return date.toLocaleDateString();
  };

  return (
    <>
      <div className="h-full flex flex-col">
        {/* Header */}
        <div className="p-4 border-b">
          <div className="flex items-center justify-between mb-2">
            <h2 className="font-semibold">My Sessions</h2>
            <Button size="sm" onClick={onCreateSession} className="gap-2">
              <Plus className="h-4 w-4" />
              New Session
            </Button>
          </div>
          <p className="text-xs text-muted-foreground mb-4">
            Each session is isolated with its own widgets and data
          </p>
          
          <div className="flex gap-2">
            <Button
              variant={!showArchived ? 'default' : 'outline'}
              size="sm"
              onClick={() => setShowArchived(false)}
              className="flex-1"
            >
              Active ({activeSessions.length})
            </Button>
            <Button
              variant={showArchived ? 'default' : 'outline'}
              size="sm"
              onClick={() => setShowArchived(true)}
              className="flex-1"
            >
              Archived ({archivedSessions.length})
            </Button>
          </div>
        </div>

        {/* Sessions List */}
        <ScrollArea className="flex-1">
          <div className="p-2 space-y-1">
            {displaySessions.length === 0 ? (
              <div className="text-center py-12 text-muted-foreground">
                <Sparkles className="h-12 w-12 mx-auto mb-4 opacity-50" />
                <p className="text-sm">
                  {showArchived ? 'No archived sessions' : 'No sessions yet'}
                </p>
                {!showArchived && (
                  <Button
                    variant="link"
                    onClick={onCreateSession}
                    className="mt-2"
                  >
                    Create your first session
                  </Button>
                )}
              </div>
            ) : (
              displaySessions.map((session) => (
                <div
                  key={session.id}
                  className={`group p-3 rounded-lg hover:bg-accent cursor-pointer transition-colors ${
                    currentSessionId === session.id ? 'bg-accent' : ''
                  }`}
                  onClick={() => selectSession(session.id)}
                >
                  <div className="flex items-start justify-between gap-2">
                    <div className="flex-1 min-w-0">
                      <p className="font-medium truncate">{session.name}</p>
                      <div className="flex items-center gap-2 mt-1">
                        <Clock className="h-3 w-3 text-muted-foreground" />
                        <p className="text-xs text-muted-foreground">
                          {formatDate(session.updatedAt)}
                        </p>
                        {session.widgets.length > 0 && (
                          <Badge variant="secondary" className="text-xs">
                            {session.widgets.length} widgets
                          </Badge>
                        )}
                      </div>
                    </div>
                    
                    <DropdownMenu>
                      <DropdownMenuTrigger asChild onClick={(e) => e.stopPropagation()}>
                        <Button
                          variant="ghost"
                          size="icon"
                          className="h-8 w-8 opacity-0 group-hover:opacity-100"
                        >
                          <MoreVertical className="h-4 w-4" />
                        </Button>
                      </DropdownMenuTrigger>
                      <DropdownMenuContent align="end" className="w-48">
                        <DropdownMenuItem
                          onClick={(e) => {
                            e.stopPropagation();
                            handleShare(session.id);
                          }}
                        >
                          <Share2 className="h-4 w-4 mr-2" />
                          Share
                        </DropdownMenuItem>
                        <DropdownMenuItem
                          onClick={(e) => {
                            e.stopPropagation();
                            handleRename(session.id);
                          }}
                        >
                          <Edit3 className="h-4 w-4 mr-2" />
                          Rename
                        </DropdownMenuItem>
                        <DropdownMenuItem
                          onClick={(e) => {
                            e.stopPropagation();
                            handleArchive(session.id);
                          }}
                        >
                          {session.isArchived ? (
                            <>
                              <ArchiveRestore className="h-4 w-4 mr-2" />
                              Restore
                            </>
                          ) : (
                            <>
                              <Archive className="h-4 w-4 mr-2" />
                              Archive
                            </>
                          )}
                        </DropdownMenuItem>
                        <DropdownMenuSeparator />
                        <DropdownMenuItem
                          onClick={(e) => {
                            e.stopPropagation();
                            handleDeleteConfirm(session.id);
                          }}
                          className="text-destructive focus:text-destructive"
                        >
                          <Trash2 className="h-4 w-4 mr-2" />
                          Delete
                        </DropdownMenuItem>
                      </DropdownMenuContent>
                    </DropdownMenu>
                  </div>
                </div>
              ))
            )}
          </div>
        </ScrollArea>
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
    </>
  );
}
