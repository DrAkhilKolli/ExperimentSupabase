import { useState } from 'react';
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from './ui/dialog';
import { Button } from './ui/button';
import { Input } from './ui/input';
import { Label } from './ui/label';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from './ui/select';
import {
  Users,
  FileText,
  Clipboard,
  Heart,
  Activity,
  Calendar,
  Pill,
  Stethoscope,
  TestTube,
  Building2,
  Clock,
  TrendingUp,
} from 'lucide-react';

const ICON_OPTIONS = [
  { value: 'Users', label: 'Users', icon: Users },
  { value: 'FileText', label: 'File Text', icon: FileText },
  { value: 'Clipboard', label: 'Clipboard', icon: Clipboard },
  { value: 'Heart', label: 'Heart', icon: Heart },
  { value: 'Activity', label: 'Activity', icon: Activity },
  { value: 'Calendar', label: 'Calendar', icon: Calendar },
  { value: 'Pill', label: 'Pill', icon: Pill },
  { value: 'Stethoscope', label: 'Stethoscope', icon: Stethoscope },
  { value: 'TestTube', label: 'Test Tube', icon: TestTube },
  { value: 'Building2', label: 'Building', icon: Building2 },
  { value: 'Clock', label: 'Clock', icon: Clock },
  { value: 'TrendingUp', label: 'Trending Up', icon: TrendingUp },
];

interface CreatePageDialogProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  onCreatePage: (name: string, icon: string) => void;
}

export function CreatePageDialog({ open, onOpenChange, onCreatePage }: CreatePageDialogProps) {
  const [name, setName] = useState('');
  const [selectedIcon, setSelectedIcon] = useState('Users');

  const handleCreate = () => {
    if (name.trim()) {
      onCreatePage(name.trim(), selectedIcon);
      setName('');
      setSelectedIcon('Users');
      onOpenChange(false);
    }
  };

  const SelectedIconComponent = ICON_OPTIONS.find(opt => opt.value === selectedIcon)?.icon || Users;

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="sm:max-w-[425px]">
        <DialogHeader>
          <DialogTitle>Create New Page</DialogTitle>
          <DialogDescription>
            Create a custom page with AI-generated content
          </DialogDescription>
        </DialogHeader>
        <div className="space-y-4 py-4">
          <div className="space-y-2">
            <Label htmlFor="page-name">Page Name</Label>
            <Input
              id="page-name"
              placeholder="e.g., High-Risk Patients"
              value={name}
              onChange={(e) => setName(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === 'Enter') {
                  handleCreate();
                }
              }}
            />
          </div>
          <div className="space-y-2">
            <Label htmlFor="icon-select">Icon</Label>
            <Select value={selectedIcon} onValueChange={setSelectedIcon}>
              <SelectTrigger id="icon-select">
                <SelectValue>
                  <div className="flex items-center gap-2">
                    <SelectedIconComponent className="h-4 w-4" />
                    <span>{ICON_OPTIONS.find(opt => opt.value === selectedIcon)?.label}</span>
                  </div>
                </SelectValue>
              </SelectTrigger>
              <SelectContent>
                {ICON_OPTIONS.map((option) => (
                  <SelectItem key={option.value} value={option.value}>
                    <div className="flex items-center gap-2">
                      <option.icon className="h-4 w-4" />
                      <span>{option.label}</span>
                    </div>
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>
        </div>
        <DialogFooter>
          <Button variant="outline" onClick={() => onOpenChange(false)}>
            Cancel
          </Button>
          <Button onClick={handleCreate} disabled={!name.trim()}>
            Create Page
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}
