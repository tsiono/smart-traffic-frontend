import React from 'react';
import { AlertTriangle, AlertCircle, Info } from 'lucide-react';
import { cn } from '../../lib/utils';

const alerts = [
    {
        id: 1,
        severity: 'critical',
        message: 'High congestion at Main St & 4th Ave',
        time: '2 mins ago',
    },
    {
        id: 2,
        severity: 'warning',
        message: 'Signal latency detected at Broadway',
        time: '15 mins ago',
    },
    {
        id: 3,
        severity: 'info',
        message: 'System maintenance scheduled',
        time: '1 hour ago',
    },
];

export function RecentAlerts() {
    return (
        <div className="bg-card p-6 rounded-xl border shadow-sm h-full">
            <div className="flex items-center justify-between mb-6">
                <h3 className="text-lg font-semibold">Recent Alerts</h3>
                <button className="text-sm text-blue-600 hover:underline">View All</button>
            </div>

            <div className="space-y-4">
                {alerts.map((alert) => (
                    <div key={alert.id} className="flex gap-4 p-3 rounded-lg bg-accent/50">
                        <div className={cn(
                            "p-2 rounded-full h-fit",
                            alert.severity === 'critical' ? "bg-red-100 text-red-600" :
                                alert.severity === 'warning' ? "bg-yellow-100 text-yellow-600" :
                                    "bg-blue-100 text-blue-600"
                        )}>
                            {alert.severity === 'critical' ? <AlertTriangle className="h-4 w-4" /> :
                                alert.severity === 'warning' ? <AlertCircle className="h-4 w-4" /> :
                                    <Info className="h-4 w-4" />}
                        </div>
                        <div>
                            <p className="text-sm font-medium">{alert.message}</p>
                            <p className="text-xs text-muted-foreground mt-1">{alert.time}</p>
                        </div>
                    </div>
                ))}
            </div>
        </div>
    );
}
