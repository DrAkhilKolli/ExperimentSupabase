import { useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';
import { Button } from '../ui/button';
import { Badge } from '../ui/badge';
import { Avatar, AvatarFallback } from '../ui/avatar';
import { 
  Calendar as CalendarIcon, 
  ChevronLeft, 
  ChevronRight,
  Clock,
  Video,
  MapPin,
  Plus,
  Filter,
  Download
} from 'lucide-react';
import { Calendar } from '../ui/calendar';

const mockAppointments = [
  {
    id: '1',
    time: '09:00 AM',
    duration: '30 min',
    patient: 'Narender Reddy K',
    type: 'In-Person',
    reason: 'Follow-up Consultation',
    status: 'confirmed',
    color: 'bg-blue-500',
  },
  {
    id: '2',
    time: '09:30 AM',
    duration: '45 min',
    patient: 'Akhil Kolii',
    type: 'Telehealth',
    reason: 'Initial Consultation',
    status: 'confirmed',
    color: 'bg-purple-500',
  },
  {
    id: '3',
    time: '10:30 AM',
    duration: '30 min',
    patient: 'Sandeep Reddy',
    type: 'In-Person',
    reason: 'Lab Results Review',
    status: 'pending',
    color: 'bg-pink-500',
  },
  {
    id: '4',
    time: '02:00 PM',
    duration: '60 min',
    patient: 'Sameera Kullam',
    type: 'In-Person',
    reason: 'Annual Physical',
    status: 'confirmed',
    color: 'bg-indigo-500',
  },
  {
    id: '5',
    time: '03:30 PM',
    duration: '30 min',
    patient: 'Priya Sharma',
    type: 'Telehealth',
    reason: 'Medication Review',
    status: 'confirmed',
    color: 'bg-green-500',
  },
];

const timeSlots = [
  '08:00 AM', '09:00 AM', '10:00 AM', '11:00 AM', '12:00 PM',
  '01:00 PM', '02:00 PM', '03:00 PM', '04:00 PM', '05:00 PM'
];

export function CalendarTab() {
  const [date, setDate] = useState<Date | undefined>(new Date());
  const [viewMode, setViewMode] = useState<'day' | 'week' | 'month'>('day');

  return (
    <div className="space-y-6">
        {/* Header Actions */}
        <div className="flex items-center justify-between">
        <div className="flex items-center gap-3">
          <Button variant="outline" size="icon">
            <ChevronLeft className="h-4 w-4" />
          </Button>
          <h2>Today - October 24, 2025</h2>
          <Button variant="outline" size="icon">
            <ChevronRight className="h-4 w-4" />
          </Button>
          <Button variant="outline">Today</Button>
        </div>
        <div className="flex items-center gap-2">
          <div className="flex items-center border rounded-lg">
            <Button 
              variant={viewMode === 'day' ? 'default' : 'ghost'} 
              size="sm"
              onClick={() => setViewMode('day')}
              className="rounded-r-none"
            >
              Day
            </Button>
            <Button 
              variant={viewMode === 'week' ? 'default' : 'ghost'} 
              size="sm"
              onClick={() => setViewMode('week')}
              className="rounded-none"
            >
              Week
            </Button>
            <Button 
              variant={viewMode === 'month' ? 'default' : 'ghost'} 
              size="sm"
              onClick={() => setViewMode('month')}
              className="rounded-l-none"
            >
              Month
            </Button>
          </div>
          <Button variant="outline" className="gap-2">
            <Filter className="h-4 w-4" />
            Filter
          </Button>
          <Button className="gap-2">
            <Plus className="h-4 w-4" />
            New Appointment
          </Button>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
        {/* Calendar Sidebar */}
        <Card className="lg:col-span-1">
          <CardContent className="p-4">
            <Calendar
              mode="single"
              selected={date}
              onSelect={setDate}
              className="rounded-md"
            />
            
            <div className="mt-6 space-y-4">
              <div>
                <h4 className="mb-3">Appointment Summary</h4>
                <div className="space-y-2">
                  <div className="flex items-center justify-between p-2 rounded-lg bg-blue-50 dark:bg-blue-950/30">
                    <span>Total Today</span>
                    <Badge>5</Badge>
                  </div>
                  <div className="flex items-center justify-between p-2 rounded-lg bg-green-50 dark:bg-green-950/30">
                    <span>Confirmed</span>
                    <Badge variant="secondary">4</Badge>
                  </div>
                  <div className="flex items-center justify-between p-2 rounded-lg bg-yellow-50 dark:bg-yellow-950/30">
                    <span>Pending</span>
                    <Badge variant="secondary">1</Badge>
                  </div>
                </div>
              </div>

              <div>
                <h4 className="mb-3">Quick Actions</h4>
                <div className="space-y-2">
                  <Button variant="outline" className="w-full justify-start gap-2">
                    <Plus className="h-4 w-4" />
                    Block Time
                  </Button>
                  <Button variant="outline" className="w-full justify-start gap-2">
                    <Download className="h-4 w-4" />
                    Export Schedule
                  </Button>
                </div>
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Schedule View */}
        <div className="lg:col-span-3 space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>Today's Schedule - {mockAppointments.length} Appointments</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-3">
                {mockAppointments.map((appointment) => (
                  <div
                    key={appointment.id}
                    className="flex items-start gap-4 p-4 rounded-lg border hover:bg-accent/50 transition-colors"
                  >
                    <div className={`w-1 h-full rounded-full ${appointment.color}`} />
                    <div className="flex-1 space-y-2">
                      <div className="flex items-start justify-between">
                        <div>
                          <div className="flex items-center gap-2 mb-1">
                            <Clock className="h-4 w-4 text-muted-foreground" />
                            <span className="font-medium">{appointment.time}</span>
                            <span className="text-muted-foreground">({appointment.duration})</span>
                          </div>
                          <div className="flex items-center gap-3">
                            <Avatar className={appointment.color}>
                              <AvatarFallback className="text-white">
                                {appointment.patient.split(' ').map(n => n[0]).join('')}
                              </AvatarFallback>
                            </Avatar>
                            <div>
                              <p className="font-medium">{appointment.patient}</p>
                              <p className="text-muted-foreground">{appointment.reason}</p>
                            </div>
                          </div>
                        </div>
                        <div className="flex items-center gap-2">
                          <Badge 
                            variant={appointment.status === 'confirmed' ? 'default' : 'secondary'}
                          >
                            {appointment.status}
                          </Badge>
                          {appointment.type === 'Telehealth' ? (
                            <Video className="h-4 w-4 text-muted-foreground" />
                          ) : (
                            <MapPin className="h-4 w-4 text-muted-foreground" />
                          )}
                        </div>
                      </div>
                      <div className="flex items-center gap-2">
                        <Button size="sm">Start Visit</Button>
                        <Button size="sm" variant="outline">Reschedule</Button>
                        <Button size="sm" variant="ghost">Cancel</Button>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>

          {/* Time Grid (Optional - can show when week/month view) */}
          {viewMode === 'week' && (
            <Card>
              <CardHeader>
                <CardTitle>Week View</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="text-center py-12 text-muted-foreground">
                  Week view calendar grid would appear here
                </div>
              </CardContent>
            </Card>
          )}
        </div>
      </div>
    </div>
  );
}
