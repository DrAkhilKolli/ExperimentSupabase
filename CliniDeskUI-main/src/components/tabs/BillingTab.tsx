import { useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';
import { Button } from '../ui/button';
import { Badge } from '../ui/badge';
import { Input } from '../ui/input';
import { 
  DollarSign,
  TrendingUp,
  FileText,
  AlertCircle,
  Search,
  Filter,
  Download,
  Plus,
  Clock,
  CheckCircle2,
  XCircle
} from 'lucide-react';
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '../ui/table';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '../ui/select';

const mockInvoices = [
  {
    id: 'INV-001',
    patientName: 'Narender Reddy K',
    service: 'General Consultation',
    date: '2024-10-20',
    amount: '$250.00',
    status: 'paid',
    insuranceClaim: 'CLM-12345',
  },
  {
    id: 'INV-002',
    patientName: 'Akhil Kolii',
    service: 'Lab Work - Complete Blood Count',
    date: '2024-10-19',
    amount: '$180.00',
    status: 'pending',
    insuranceClaim: 'CLM-12346',
  },
  {
    id: 'INV-003',
    patientName: 'Sandeep Reddy',
    service: 'Follow-up Visit',
    date: '2024-10-18',
    amount: '$150.00',
    status: 'overdue',
    insuranceClaim: '-',
  },
  {
    id: 'INV-004',
    patientName: 'Sameera Kullam',
    service: 'Annual Physical Exam',
    date: '2024-10-17',
    amount: '$320.00',
    status: 'paid',
    insuranceClaim: 'CLM-12347',
  },
  {
    id: 'INV-005',
    patientName: 'Priya Sharma',
    service: 'X-Ray Imaging',
    date: '2024-10-16',
    amount: '$420.00',
    status: 'processing',
    insuranceClaim: 'CLM-12348',
  },
];

const mockClaims = [
  {
    id: 'CLM-12345',
    patientName: 'Narender Reddy K',
    payer: 'Blue Cross Blue Shield',
    amount: '$250.00',
    status: 'approved',
    submittedDate: '2024-10-21',
    processedDate: '2024-10-23',
  },
  {
    id: 'CLM-12346',
    patientName: 'Akhil Kolii',
    payer: 'United Healthcare',
    amount: '$180.00',
    status: 'pending',
    submittedDate: '2024-10-20',
    processedDate: '-',
  },
  {
    id: 'CLM-12347',
    patientName: 'Sameera Kullam',
    payer: 'Aetna',
    amount: '$320.00',
    status: 'approved',
    submittedDate: '2024-10-18',
    processedDate: '2024-10-22',
  },
  {
    id: 'CLM-12348',
    patientName: 'Priya Sharma',
    payer: 'Cigna',
    amount: '$420.00',
    status: 'denied',
    submittedDate: '2024-10-17',
    processedDate: '2024-10-23',
  },
];

export function BillingTab() {
  const [view, setView] = useState<'invoices' | 'claims'>('invoices');
  const [searchQuery, setSearchQuery] = useState('');
  const [filterStatus, setFilterStatus] = useState('all');

  const getStatusBadge = (status: string) => {
    const variants: Record<string, { variant: 'default' | 'secondary' | 'destructive' | 'outline'; label: string }> = {
      paid: { variant: 'default', label: 'Paid' },
      pending: { variant: 'secondary', label: 'Pending' },
      overdue: { variant: 'destructive', label: 'Overdue' },
      processing: { variant: 'outline', label: 'Processing' },
      approved: { variant: 'default', label: 'Approved' },
      denied: { variant: 'destructive', label: 'Denied' },
    };
    const config = variants[status] || { variant: 'secondary' as const, label: status };
    return <Badge variant={config.variant}>{config.label}</Badge>;
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h2>Billing & Claims</h2>
          <p className="text-muted-foreground">
            Manage invoices, payments, and insurance claims
          </p>
        </div>
        <div className="flex items-center gap-2">
          <Button variant="outline" className="gap-2">
            <Download className="h-4 w-4" />
            Export Report
          </Button>
          <Button className="gap-2">
            <Plus className="h-4 w-4" />
            New Invoice
          </Button>
        </div>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between mb-2">
              <p className="text-muted-foreground">Total Revenue</p>
              <DollarSign className="h-4 w-4 text-muted-foreground" />
            </div>
            <p className="text-3xl">$45,230</p>
            <p className="text-muted-foreground mt-1">+12% from last month</p>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between mb-2">
              <p className="text-muted-foreground">Outstanding</p>
              <Clock className="h-4 w-4 text-muted-foreground" />
            </div>
            <p className="text-3xl">$8,420</p>
            <p className="text-muted-foreground mt-1">12 unpaid invoices</p>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between mb-2">
              <p className="text-muted-foreground">Claims Approved</p>
              <CheckCircle2 className="h-4 w-4 text-muted-foreground" />
            </div>
            <p className="text-3xl">89%</p>
            <p className="text-muted-foreground mt-1">This month</p>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between mb-2">
              <p className="text-muted-foreground">Processing Time</p>
              <TrendingUp className="h-4 w-4 text-muted-foreground" />
            </div>
            <p className="text-3xl">3.2d</p>
            <p className="text-muted-foreground mt-1">Average days</p>
          </CardContent>
        </Card>
      </div>

      {/* View Tabs */}
      <div className="flex items-center gap-2 border-b">
        <Button
          variant={view === 'invoices' ? 'default' : 'ghost'}
          onClick={() => setView('invoices')}
          className="rounded-b-none"
        >
          <FileText className="h-4 w-4 mr-2" />
          Invoices
        </Button>
        <Button
          variant={view === 'claims' ? 'default' : 'ghost'}
          onClick={() => setView('claims')}
          className="rounded-b-none"
        >
          <AlertCircle className="h-4 w-4 mr-2" />
          Insurance Claims
        </Button>
      </div>

      {/* Filters */}
      <div className="flex items-center gap-3">
        <div className="relative flex-1 max-w-md">
          <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-muted-foreground" />
          <Input
            placeholder={`Search ${view}...`}
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="pl-10"
          />
        </div>
        <Select value={filterStatus} onValueChange={setFilterStatus}>
          <SelectTrigger className="w-[180px]">
            <SelectValue placeholder="Filter by status" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="all">All Status</SelectItem>
            <SelectItem value="paid">Paid</SelectItem>
            <SelectItem value="pending">Pending</SelectItem>
            <SelectItem value="overdue">Overdue</SelectItem>
            {view === 'claims' && (
              <>
                <SelectItem value="approved">Approved</SelectItem>
                <SelectItem value="denied">Denied</SelectItem>
              </>
            )}
          </SelectContent>
        </Select>
        <Button variant="outline" className="gap-2">
          <Filter className="h-4 w-4" />
          More Filters
        </Button>
      </div>

      {/* Table */}
      <Card>
        <CardContent className="p-0">
          {view === 'invoices' ? (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Invoice ID</TableHead>
                  <TableHead>Patient</TableHead>
                  <TableHead>Service</TableHead>
                  <TableHead>Date</TableHead>
                  <TableHead>Amount</TableHead>
                  <TableHead>Insurance Claim</TableHead>
                  <TableHead>Status</TableHead>
                  <TableHead className="text-right">Actions</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {mockInvoices.map((invoice) => (
                  <TableRow key={invoice.id}>
                    <TableCell className="font-medium">{invoice.id}</TableCell>
                    <TableCell>{invoice.patientName}</TableCell>
                    <TableCell>{invoice.service}</TableCell>
                    <TableCell>{new Date(invoice.date).toLocaleDateString()}</TableCell>
                    <TableCell>{invoice.amount}</TableCell>
                    <TableCell>{invoice.insuranceClaim}</TableCell>
                    <TableCell>{getStatusBadge(invoice.status)}</TableCell>
                    <TableCell className="text-right">
                      <div className="flex items-center justify-end gap-2">
                        <Button size="sm" variant="outline">View</Button>
                        <Button size="sm">Send</Button>
                      </div>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          ) : (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Claim ID</TableHead>
                  <TableHead>Patient</TableHead>
                  <TableHead>Payer</TableHead>
                  <TableHead>Amount</TableHead>
                  <TableHead>Submitted</TableHead>
                  <TableHead>Processed</TableHead>
                  <TableHead>Status</TableHead>
                  <TableHead className="text-right">Actions</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {mockClaims.map((claim) => (
                  <TableRow key={claim.id}>
                    <TableCell className="font-medium">{claim.id}</TableCell>
                    <TableCell>{claim.patientName}</TableCell>
                    <TableCell>{claim.payer}</TableCell>
                    <TableCell>{claim.amount}</TableCell>
                    <TableCell>{new Date(claim.submittedDate).toLocaleDateString()}</TableCell>
                    <TableCell>{claim.processedDate}</TableCell>
                    <TableCell>{getStatusBadge(claim.status)}</TableCell>
                    <TableCell className="text-right">
                      <div className="flex items-center justify-end gap-2">
                        <Button size="sm" variant="outline">Details</Button>
                        {claim.status === 'denied' && (
                          <Button size="sm">Resubmit</Button>
                        )}
                      </div>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          )}
        </CardContent>
      </Card>

      {/* Pagination */}
      <div className="flex items-center justify-between">
        <p className="text-muted-foreground">
          Showing {view === 'invoices' ? mockInvoices.length : mockClaims.length} of {view === 'invoices' ? mockInvoices.length : mockClaims.length} {view}
        </p>
        <div className="flex items-center gap-2">
          <Button variant="outline" size="sm">Previous</Button>
          <Button variant="outline" size="sm">1</Button>
          <Button variant="outline" size="sm">2</Button>
          <Button variant="outline" size="sm">Next</Button>
        </div>
      </div>
    </div>
  );
}
