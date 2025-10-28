import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';
import { Button } from '../ui/button';
import { Badge } from '../ui/badge';
import { 
  Workflow,
  Play,
  Pause,
  Settings,
  TrendingUp,
  Clock,
  CheckCircle2,
  AlertCircle,
  Plus,
  Search
} from 'lucide-react';
import { Input } from '../ui/input';
import { Progress } from '../ui/progress';

const mockWorkflows = [
  {
    id: '1',
    name: 'New Patient Onboarding',
    description: 'Automated workflow for registering new patients',
    status: 'active',
    completionRate: 85,
    totalRuns: 234,
    avgDuration: '12 min',
    lastRun: '2 hours ago',
  },
  {
    id: '2',
    name: 'Lab Results Processing',
    description: 'Automatically process and notify lab results',
    status: 'active',
    completionRate: 92,
    totalRuns: 567,
    avgDuration: '5 min',
    lastRun: '30 min ago',
  },
  {
    id: '3',
    name: 'Appointment Reminders',
    description: 'Send automated reminders to patients',
    status: 'active',
    completionRate: 98,
    totalRuns: 1432,
    avgDuration: '2 min',
    lastRun: '15 min ago',
  },
  {
    id: '4',
    name: 'Prescription Refill',
    description: 'Process prescription refill requests',
    status: 'paused',
    completionRate: 78,
    totalRuns: 89,
    avgDuration: '8 min',
    lastRun: '1 day ago',
  },
  {
    id: '5',
    name: 'Insurance Verification',
    description: 'Verify patient insurance eligibility',
    status: 'active',
    completionRate: 88,
    totalRuns: 345,
    avgDuration: '15 min',
    lastRun: '1 hour ago',
  },
];

const workflowTemplates = [
  {
    id: 't1',
    name: 'Care Plan Follow-up',
    description: 'Automated follow-up for care plan adherence',
    category: 'Patient Care',
  },
  {
    id: 't2',
    name: 'Referral Management',
    description: 'Track and manage patient referrals',
    category: 'Coordination',
  },
  {
    id: 't3',
    name: 'Billing & Claims',
    description: 'Automated billing and insurance claims',
    category: 'Financial',
  },
];

export function WorkflowsTab() {
  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h2>Workflows</h2>
          <p className="text-muted-foreground">
            Automate repetitive tasks and streamline your practice
          </p>
        </div>
        <div className="flex items-center gap-2">
          <Button variant="outline" className="gap-2">
            <Search className="h-4 w-4" />
            Browse Templates
          </Button>
          <Button className="gap-2">
            <Plus className="h-4 w-4" />
            Create Workflow
          </Button>
        </div>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between mb-2">
              <p className="text-muted-foreground">Active Workflows</p>
              <Workflow className="h-4 w-4 text-muted-foreground" />
            </div>
            <p className="text-3xl">4</p>
            <p className="text-muted-foreground mt-1">+1 from last month</p>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between mb-2">
              <p className="text-muted-foreground">Total Executions</p>
              <TrendingUp className="h-4 w-4 text-muted-foreground" />
            </div>
            <p className="text-3xl">2.6K</p>
            <p className="text-muted-foreground mt-1">This month</p>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between mb-2">
              <p className="text-muted-foreground">Avg. Completion</p>
              <CheckCircle2 className="h-4 w-4 text-muted-foreground" />
            </div>
            <p className="text-3xl">88%</p>
            <p className="text-muted-foreground mt-1">Success rate</p>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between mb-2">
              <p className="text-muted-foreground">Time Saved</p>
              <Clock className="h-4 w-4 text-muted-foreground" />
            </div>
            <p className="text-3xl">124h</p>
            <p className="text-muted-foreground mt-1">This month</p>
          </CardContent>
        </Card>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Active Workflows */}
        <div className="lg:col-span-2 space-y-4">
          <Card>
            <CardHeader>
              <div className="flex items-center justify-between">
                <CardTitle>Active Workflows</CardTitle>
                <div className="flex items-center gap-2">
                  <Input 
                    placeholder="Search workflows..." 
                    className="w-64"
                  />
                </div>
              </div>
            </CardHeader>
            <CardContent className="space-y-4">
              {mockWorkflows.map((workflow) => (
                <div
                  key={workflow.id}
                  className="p-4 rounded-lg border hover:bg-accent/50 transition-colors"
                >
                  <div className="flex items-start justify-between mb-3">
                    <div className="flex-1">
                      <div className="flex items-center gap-2 mb-1">
                        <h4>{workflow.name}</h4>
                        <Badge 
                          variant={workflow.status === 'active' ? 'default' : 'secondary'}
                        >
                          {workflow.status}
                        </Badge>
                      </div>
                      <p className="text-muted-foreground">{workflow.description}</p>
                    </div>
                    <div className="flex items-center gap-1">
                      {workflow.status === 'active' ? (
                        <Button size="sm" variant="ghost">
                          <Pause className="h-4 w-4" />
                        </Button>
                      ) : (
                        <Button size="sm" variant="ghost">
                          <Play className="h-4 w-4" />
                        </Button>
                      )}
                      <Button size="sm" variant="ghost">
                        <Settings className="h-4 w-4" />
                      </Button>
                    </div>
                  </div>

                  <div className="space-y-2">
                    <div className="flex items-center justify-between text-muted-foreground">
                      <span>Completion Rate</span>
                      <span>{workflow.completionRate}%</span>
                    </div>
                    <Progress value={workflow.completionRate} />
                  </div>

                  <div className="grid grid-cols-3 gap-4 mt-3 pt-3 border-t">
                    <div>
                      <p className="text-muted-foreground">Total Runs</p>
                      <p className="font-medium">{workflow.totalRuns}</p>
                    </div>
                    <div>
                      <p className="text-muted-foreground">Avg. Duration</p>
                      <p className="font-medium">{workflow.avgDuration}</p>
                    </div>
                    <div>
                      <p className="text-muted-foreground">Last Run</p>
                      <p className="font-medium">{workflow.lastRun}</p>
                    </div>
                  </div>
                </div>
              ))}
            </CardContent>
          </Card>
        </div>

        {/* Workflow Templates */}
        <div className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>Workflow Templates</CardTitle>
            </CardHeader>
            <CardContent className="space-y-3">
              {workflowTemplates.map((template) => (
                <div
                  key={template.id}
                  className="p-4 rounded-lg border hover:bg-accent/50 transition-colors"
                >
                  <div className="mb-2">
                    <h4>{template.name}</h4>
                    <Badge variant="outline" className="mt-1">
                      {template.category}
                    </Badge>
                  </div>
                  <p className="text-muted-foreground mb-3">{template.description}</p>
                  <Button size="sm" variant="outline" className="w-full">
                    Use Template
                  </Button>
                </div>
              ))}
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Recent Activity</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-3">
                <div className="flex items-start gap-3">
                  <div className="h-8 w-8 rounded-full bg-green-100 dark:bg-green-950 flex items-center justify-center shrink-0">
                    <CheckCircle2 className="h-4 w-4 text-green-600 dark:text-green-400" />
                  </div>
                  <div className="flex-1">
                    <p className="font-medium">Lab Results Processing</p>
                    <p className="text-muted-foreground">Completed successfully</p>
                    <p className="text-muted-foreground">5 minutes ago</p>
                  </div>
                </div>
                <div className="flex items-start gap-3">
                  <div className="h-8 w-8 rounded-full bg-green-100 dark:bg-green-950 flex items-center justify-center shrink-0">
                    <CheckCircle2 className="h-4 w-4 text-green-600 dark:text-green-400" />
                  </div>
                  <div className="flex-1">
                    <p className="font-medium">Appointment Reminders</p>
                    <p className="text-muted-foreground">Completed successfully</p>
                    <p className="text-muted-foreground">15 minutes ago</p>
                  </div>
                </div>
                <div className="flex items-start gap-3">
                  <div className="h-8 w-8 rounded-full bg-yellow-100 dark:bg-yellow-950 flex items-center justify-center shrink-0">
                    <AlertCircle className="h-4 w-4 text-yellow-600 dark:text-yellow-400" />
                  </div>
                  <div className="flex-1">
                    <p className="font-medium">Insurance Verification</p>
                    <p className="text-muted-foreground">Needs attention</p>
                    <p className="text-muted-foreground">1 hour ago</p>
                  </div>
                </div>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}
