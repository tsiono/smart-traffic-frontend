import React from 'react';
import { Activity, AlertTriangle, Car, Timer, Map } from 'lucide-react';
import { cn } from '../../lib/utils';

interface StatCardProps {
    label: string;
    value: string | number;
    change?: string;
    trend?: 'up' | 'down' | 'neutral';
    icon: React.ElementType;
    color: string;
}

function StatCard({ label, value, change, trend, icon: Icon, color }: StatCardProps) {
    return (
        <div className="bg-card p-6 rounded-xl border shadow-sm">
            <div className="flex items-center justify-between">
                <div>
                    <p className="text-sm font-medium text-muted-foreground">{label}</p>
                    <h3 className="text-2xl font-bold mt-2">{value}</h3>
                </div>
                <div className={cn("p-3 rounded-lg bg-opacity-10", color)}>
                    <Icon className={cn("h-5 w-5", color.replace('bg-', 'text-'))} />
                </div>
            </div>
            {change && (
                <div className="mt-4 flex items-center text-xs">
                    <span className={cn(
                        "font-medium",
                        trend === 'up' ? "text-green-600" : trend === 'down' ? "text-red-600" : "text-gray-600"
                    )}>
                        {change}
                    </span>
                    <span className="text-muted-foreground ml-2">from last hour</span>
                </div>
            )}
        </div>
    );
}

export function StatsGrid() {
    return (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
            <StatCard
                label="Total Intersections"
                value="25"
                icon={Map}
                color="bg-blue-500 text-blue-600"
            />
            <StatCard
                label="Active Alerts"
                value="8"
                change="+2"
                trend="down"
                icon={AlertTriangle}
                color="bg-red-500 text-red-600"
            />
            <StatCard
                label="Avg Traffic Flow"
                value="342"
                change="+12%"
                trend="up"
                icon={Car}
                color="bg-green-500 text-green-600"
            />
            <StatCard
                label="System Uptime"
                value="99.8%"
                icon={Activity}
                color="bg-purple-500 text-purple-600"
            />
        </div>
    );
}


