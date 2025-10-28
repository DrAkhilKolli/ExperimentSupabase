import { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { Button } from './ui/button';
import { Badge } from './ui/badge';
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
  Sparkles,
  RefreshCw,
  X,
  ChevronLeft,
  ChevronRight,
} from 'lucide-react';
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from './ui/table';
import { useCustomPages } from '../contexts/CustomPagesContext';
import { DashboardAIChat, DashboardComponent } from './DashboardAIChat';

const ICON_MAP: Record<string, any> = {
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
};

interface CustomPageViewProps {
  onOpenAssistant: () => void;
  assistantOpen?: boolean;
  onAssistantToggle?: (open: boolean) => void;
  onGenerateCustomPageContent?: (toolType: 'list' | 'table' | 'cards', prompt: string) => void;
}

export function CustomPageView({ onOpenAssistant, assistantOpen = false, onAssistantToggle, onGenerateCustomPageContent }: CustomPageViewProps) {
  const { getCurrentPage } = useCustomPages();
  const currentPage = getCurrentPage();

  const handleAddComponent = (component: DashboardComponent) => {
    // Custom pages don't add components to dashboard, they modify the page content
    console.log('Component action:', component);
  };

  if (!currentPage) {
    return (
      <div className="flex items-center justify-center h-full">
        <p className="text-muted-foreground">No page selected</p>
      </div>
    );
  }

  const IconComponent = ICON_MAP[currentPage.icon] || Users;

  // If no data generated yet, show the assistant prompt
  if (!currentPage.data || !currentPage.toolType) {
    return (
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="h-10 w-10 rounded-lg bg-primary/10 flex items-center justify-center">
              <IconComponent className="h-5 w-5 text-primary" />
            </div>
            <div>
              <h2 className="text-2xl">{currentPage.name}</h2>
              <p className="text-muted-foreground">Custom AI-generated page</p>
            </div>
          </div>
          <Badge variant="outline" className="gap-1">
            <Sparkles className="h-3 w-3" />
            AI Powered
          </Badge>
        </div>

        <Card className="border-dashed">
          <CardContent className="flex flex-col items-center justify-center py-12">
            <Sparkles className="h-12 w-12 text-muted-foreground mb-4" />
            <h3 className="font-medium mb-2">Generate Content with AI</h3>
            <p className="text-muted-foreground text-center mb-4">
              Use the My Assistant panel to generate content for this page
            </p>
            <Button onClick={onOpenAssistant} className="gap-2">
              <Sparkles className="h-4 w-4" />
              Open My Assistant
            </Button>
          </CardContent>
        </Card>
      </div>
    );
  }

  // Render content based on tool type
  return (
    <div className="flex gap-0 h-full">
      {/* Main Content */}
      <div 
        className="flex-1 space-y-6 transition-all duration-300"
        style={{ marginRight: assistantOpen ? '500px' : '0' }}
      >
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="h-10 w-10 rounded-lg bg-primary/10 flex items-center justify-center">
              <IconComponent className="h-5 w-5 text-primary" />
            </div>
            <div>
              <h2 className="text-2xl">{currentPage.name}</h2>
              <p className="text-muted-foreground">{currentPage.prompt}</p>
            </div>
          </div>
          <div className="flex items-center gap-2">
            <Badge variant="outline" className="gap-1">
              <Sparkles className="h-3 w-3" />
              AI Generated
            </Badge>
            <Button 
              variant="outline" 
              size="sm" 
              onClick={() => onAssistantToggle?.(!assistantOpen)} 
              className="gap-2"
            >
              <Sparkles className="h-4 w-4" />
              {assistantOpen ? 'Hide' : 'Open'} Assistant
            </Button>
          </div>
        </div>

      {currentPage.toolType === 'table' && (
        <Card>
          <CardHeader>
            <CardTitle>Results</CardTitle>
          </CardHeader>
          <CardContent>
            <Table>
              <TableHeader>
                <TableRow>
                  {currentPage.data.columns?.map((col: string, idx: number) => (
                    <TableHead key={idx}>{col}</TableHead>
                  ))}
                </TableRow>
              </TableHeader>
              <TableBody>
                {currentPage.data.rows?.map((row: any[], idx: number) => (
                  <TableRow key={idx}>
                    {row.map((cell, cellIdx) => (
                      <TableCell key={cellIdx}>{cell}</TableCell>
                    ))}
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </CardContent>
        </Card>
      )}

      {currentPage.toolType === 'list' && (
        <div className="space-y-3">
          {currentPage.data.items?.map((item: any, idx: number) => (
            <Card key={idx}>
              <CardContent className="p-4">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="font-medium">{item.title}</p>
                    <p className="text-muted-foreground">{item.description}</p>
                  </div>
                  {item.badge && (
                    <Badge variant="secondary">{item.badge}</Badge>
                  )}
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      )}

        {currentPage.toolType === 'cards' && (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {currentPage.data.cards?.map((card: any, idx: number) => (
              <Card key={idx}>
                <CardHeader>
                  <CardTitle className="text-base">{card.title}</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-2">
                    {card.fields?.map((field: any, fieldIdx: number) => (
                      <div key={fieldIdx} className="flex justify-between">
                        <span className="text-muted-foreground">{field.label}:</span>
                        <span>{field.value}</span>
                      </div>
                    ))}
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        )}
      </div>

      {/* My Assistant Panel */}
      <DashboardAIChat
        isOpen={assistantOpen}
        onClose={() => onAssistantToggle?.(false)}
        onAddComponent={handleAddComponent}
        activeTab="custom"
        isCustomPage={true}
        customPageContext={{
          pageName: currentPage.name,
          pageData: currentPage.data,
          toolType: currentPage.toolType,
        }}
        onGenerateCustomPageContent={onGenerateCustomPageContent}
      />
    </div>
  );
}
