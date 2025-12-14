import React from 'react';
import { StatsGrid } from './dashboard/StatsGrid';
import { LiveMapWidget } from './dashboard/LiveMapWidget';
import { RecentAlerts } from './dashboard/RecentAlerts';
import { TrafficChart } from './dashboard/TrafficChart';

export function Dashboard() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-gray-900">Dashboard</h1>
        <p className="text-gray-600">Overview of traffic system status and performance</p>
      </div>

      <StatsGrid />

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2">
          <LiveMapWidget />
        </div>
        <div>
          <RecentAlerts />
        </div>
      </div>

      <div className="grid grid-cols-1">
        <TrafficChart />
      </div>
    </div>
  );
}
