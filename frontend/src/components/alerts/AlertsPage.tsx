import React, { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import {
  AlertTriangle,
  CheckCircle2,
  Clock,
  Filter,
  RefreshCw,
  ShieldAlert,
  XCircle
} from 'lucide-react';
import { api } from '../../services/api';
import { Alert } from '../../types';
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';
import { Button } from '../ui/button';
import { cn } from '../../lib/utils'; // Assuming this exists from previous steps

export function AlertsPage() {
  const [statusFilter, setStatusFilter] = useState<'All' | 'Active' | 'Acknowledged' | 'Resolved'>('Active');
  const queryClient = useQueryClient();

  // Fetch Alerts
  const { data: alerts = [], isLoading, error } = useQuery({
    queryKey: ['alerts'],
    queryFn: async () => {
      try {
        const response = await api.get<Alert[]>('/alerts');
        return Array.isArray(response.data) ? response.data : [];
      } catch (err) {
        console.error('Failed to fetch alerts', err);
        // Fallback mock data for demo if backend is empty/failing
        return MOCK_ALERTS;
      }
    }
  });

  // Mutations
  const updateStatusMutation = useMutation({
    mutationFn: async ({ id, status }: { id: string; status: 'Acknowledged' | 'Resolved' }) => {
      // In a real app: await api.patch(`/alerts/${id}`, { status });
      // For demo/prototype without full backend logic:
      console.log(`Updating alert ${id} to ${status}`);
      return { success: true };
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['alerts'] });
    }
  });

  // Derived State
  const filteredAlerts = alerts.filter(alert =>
    statusFilter === 'All' ? true : alert.status === statusFilter
  );

  const stats = {
    total: alerts.length,
    critical: alerts.filter(a => a.severity === 'Critical').length,
    active: alerts.filter(a => a.status === 'Active').length,
    resolved: alerts.filter(a => a.status === 'Resolved').length
  };

  if (isLoading) return <div className="p-8 flex justify-center"><div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary"></div></div>;

  return (
    <div className="space-y-6 animate-in fade-in duration-500">
      {/* Header */}
      <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4">
        <div>
          <h1 className="text-3xl font-bold tracking-tight text-gray-900">System Alerts</h1>
          <p className="text-muted-foreground mt-1">Real-time incident monitoring and response system.</p>
        </div>
        <div className="flex gap-2">
          <Button variant="outline" size="sm" onClick={() => queryClient.invalidateQueries({ queryKey: ['alerts'] })}>
            <RefreshCw className="h-4 w-4 mr-2" /> Refresh
          </Button>
          <Button variant="default" className="bg-red-600 hover:bg-red-700 text-white">
            <ShieldAlert className="h-4 w-4 mr-2" /> Report Incident
          </Button>
        </div>
      </div>

      {/* Stats Overview */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <StatsCard title="Total Alerts" value={stats.total} icon={ShieldAlert} className="text-blue-600" />
        <StatsCard title="Active Incidents" value={stats.active} icon={AlertTriangle} className="text-red-600" />
        <StatsCard title="Critical" value={stats.critical} icon={XCircle} className="text-red-800" />
        <StatsCard title="Resolved" value={stats.resolved} icon={CheckCircle2} className="text-green-600" />
      </div>

      {/* Main Content */}
      <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
        {/* Filters Panel */}
        <Card className="lg:col-span-1 h-fit">
          <CardHeader>
            <CardTitle className="text-lg flex items-center gap-2">
              <Filter className="h-5 w-5" /> Filters
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-2">
            {(['All', 'Active', 'Acknowledged', 'Resolved'] as const).map((status) => (
              <Button
                key={status}
                variant={statusFilter === status ? 'default' : 'ghost'}
                className="w-full justify-start"
                onClick={() => setStatusFilter(status)}
              >
                {status}
                <span className="ml-auto text-xs opacity-60">
                  {status === 'All' ? alerts.length : alerts.filter(a => a.status === status).length}
                </span>
              </Button>
            ))}
          </CardContent>
        </Card>

        {/* Alerts List */}
        <div className="lg:col-span-3 space-y-4">
          {filteredAlerts.length === 0 ? (
            <div className="text-center py-12 bg-muted/30 rounded-lg">
              <CheckCircle2 className="h-12 w-12 mx-auto text-green-500 mb-2" />
              <h3 className="font-semibold text-lg">All caught up!</h3>
              <p className="text-muted-foreground">No alerts match your current filter.</p>
            </div>
          ) : (
            filteredAlerts.map(alert => (
              <AlertCard
                key={alert.alert_id}
                alert={alert}
                onAcknowledge={() => updateStatusMutation.mutate({ id: alert.alert_id, status: 'Acknowledged' })}
                onResolve={() => updateStatusMutation.mutate({ id: alert.alert_id, status: 'Resolved' })}
              />
            ))
          )}
        </div>
      </div>
    </div>
  );
}

function AlertCard({ alert, onAcknowledge, onResolve }: {
  alert: Alert;
  onAcknowledge: () => void;
  onResolve: () => void;
}) {
  const severityColors = {
    Low: 'bg-blue-100 text-blue-800 border-blue-200',
    Medium: 'bg-yellow-100 text-yellow-800 border-yellow-200',
    High: 'bg-orange-100 text-orange-800 border-orange-200',
    Critical: 'bg-red-100 text-red-800 border-red-200',
  };

  return (
    <Card className={cn("border-l-4 transition-all hover:shadow-md",
      alert.status === 'Resolved' ? 'opacity-70 border-l-green-500' : 'border-l-red-500'
    )}>
      <CardContent className="p-4 flex flex-col md:flex-row gap-4 justify-between items-start md:items-center">
        <div className="space-y-1 flex-1">
          <div className="flex items-center gap-2">
            <span className={cn("px-2 py-0.5 rounded-full text-xs font-semibold border", severityColors[alert.severity])}>
              {alert.severity}
            </span>
            <span className="text-xs text-muted-foreground flex items-center gap-1">
              <Clock className="h-3 w-3" /> {new Date(alert.created_at).toLocaleTimeString()}
            </span>
          </div>
          <h3 className="font-semibold text-lg">{alert.title}</h3>
          <p className="text-sm text-muted-foreground">{alert.description}</p>
          <div className="text-xs font-medium text-gray-500 mt-1">ID: {alert.alert_id} • Intersection: {alert.intersection_id}</div>
        </div>

        <div className="flex items-center gap-2 w-full md:w-auto mt-2 md:mt-0">
          {alert.status === 'Active' && (
            <Button size="sm" variant="outline" onClick={onAcknowledge}>
              Acknowledge
            </Button>
          )}
          {alert.status !== 'Resolved' && (
            <Button size="sm" onClick={onResolve} className={cn(
              alert.status === 'Active' ? "bg-green-600 hover:bg-green-700" : ""
            )}>
              Resolve
            </Button>
          )}
          {alert.status === 'Resolved' && (
            <span className="flex items-center text-green-600 text-sm font-medium">
              <CheckCircle2 className="h-4 w-4 mr-1" /> Resolved
            </span>
          )}
        </div>
      </CardContent>
    </Card>
  );
}

function StatsCard({ title, value, icon: Icon, className }: { title: string, value: number, icon: any, className?: string }) {
  return (
    <Card>
      <CardContent className="p-6 flex items-center justify-between">
        <div>
          <p className="text-sm font-medium text-muted-foreground">{title}</p>
          <p className={cn("text-3xl font-bold mt-1", className)}>{value}</p>
        </div>
        <Icon className={cn("h-8 w-8 opacity-20", className)} />
      </CardContent>
    </Card>
  );
}

// Fallback Mock Data
const MOCK_ALERTS: Alert[] = [
  { alert_id: 'AL-101', intersection_id: 'aa_01', alert_type: 'Congestion', severity: 'Critical', title: 'Gridlock at Piazza', description: 'Avg speed < 5km/h for 15 mins.', status: 'Active', created_at: new Date().toISOString() },
  { alert_id: 'AL-102', intersection_id: 'aa_09', alert_type: 'Signal Failure', severity: 'High', title: 'Controller Offline: Megenagna', description: 'No heartbeat from controller.', status: 'Active', created_at: new Date(Date.now() - 1000 * 60 * 30).toISOString() },
  { alert_id: 'AL-103', intersection_id: 'aa_05', alert_type: 'Flow Anomaly', severity: 'Medium', title: 'Traffic Spike at Mexico', description: 'Unexpected volume increase.', status: 'Acknowledged', created_at: new Date(Date.now() - 1000 * 60 * 60).toISOString() },
  { alert_id: 'AL-104', intersection_id: 'aa_02', alert_type: 'Maintenance', severity: 'Low', title: 'Scheduled Maintenance', description: 'Camera calibration required.', status: 'Resolved', created_at: new Date(Date.now() - 1000 * 60 * 60 * 24).toISOString() },
];
