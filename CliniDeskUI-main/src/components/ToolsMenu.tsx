import { Button } from './ui/button';
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from './ui/dropdown-menu';
import { 
  Wand2,
  LayoutGrid,
  Users,
  Calendar,
  Workflow,
  CreditCard,
  FileSearch,
  Activity,
  Stethoscope,
} from 'lucide-react';

interface ToolsMenuProps {
  onSelectTool: (prompt: string) => void;
}

export function ToolsMenu({ onSelectTool }: ToolsMenuProps) {
  return (
    <DropdownMenu>
      <DropdownMenuTrigger asChild>
        <Button
          variant="ghost"
          size="icon"
          className="h-9 w-9 shrink-0"
        >
          <Wand2 className="h-4 w-4" />
        </Button>
      </DropdownMenuTrigger>
      <DropdownMenuContent align="start" className="w-56">
        <DropdownMenuItem onClick={() => onSelectTool('Show me my dashboard overview')}>
          <LayoutGrid className="h-4 w-4 mr-2" />
          Dashboard Overview
        </DropdownMenuItem>
        <DropdownMenuItem onClick={() => onSelectTool('Show me my patients')}>
          <Users className="h-4 w-4 mr-2" />
          Patient List
        </DropdownMenuItem>
        <DropdownMenuItem onClick={() => onSelectTool('Show my calendar')}>
          <Calendar className="h-4 w-4 mr-2" />
          Calendar & Appointments
        </DropdownMenuItem>
        <DropdownMenuItem onClick={() => onSelectTool('Show active workflows')}>
          <Workflow className="h-4 w-4 mr-2" />
          Clinical Workflows
        </DropdownMenuItem>
        <DropdownMenuItem onClick={() => onSelectTool('Show billing information')}>
          <CreditCard className="h-4 w-4 mr-2" />
          Billing & Claims
        </DropdownMenuItem>
        <DropdownMenuSeparator />
        <DropdownMenuItem onClick={() => onSelectTool('Search FHIR resources')}>
          <FileSearch className="h-4 w-4 mr-2" />
          Search FHIR Resources
        </DropdownMenuItem>
        <DropdownMenuItem onClick={() => onSelectTool('Show MCP server status')}>
          <Activity className="h-4 w-4 mr-2" />
          MCP Server Status
        </DropdownMenuItem>
        <DropdownMenuItem onClick={() => onSelectTool('Access clinical decision support')}>
          <Stethoscope className="h-4 w-4 mr-2" />
          Clinical Decision Support
        </DropdownMenuItem>
      </DropdownMenuContent>
    </DropdownMenu>
  );
}
