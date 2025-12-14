import React, { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import {
  Activity,
  BrainCircuit,
  Cpu,
  Gauge,
  Power,
  Settings2,
  Signal,
  Zap,
  PlayCircle
} from 'lucide-react';
import { api } from '../../services/api';
import { RLAction } from '../../types';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '../ui/card';
import { Button } from '../ui/button';
import { cn } from '../../lib/utils';

export function TrafficControlPage() {
  const [selectedZone, setSelectedZone] = useState('All');
  const queryClient = useQueryClient();

  // Mock RL Recommendations (since RL backend might be complex to prompt for demo)
  const { data: recommendations = [], isLoading } = useQuery({
    queryKey: ['rl-recommendations'],
    queryFn: async () => {
      // In real scenario: const res = await api.post('/ai/rl/recommend', { ... });
      return MOCK_RL_ACTIONS;
    }
  });

  // Mock Controllers for Manual Actions
  const [controllers, setControllers] = useState(MOCK_CONTROLLERS);

  const toggleMode = (id: string) => {
    setControllers(prev => prev.map(c =>
      c.id === id ? { ...c, mode: c.mode === 'Intelligent' ? 'Manual' : 'Intelligent' } : c
    ));
  };

  const setSignal = (id: string, signal: 'Red' | 'Yellow' | 'Green') => {
    setControllers(prev => prev.map(c =>
      c.id === id ? { ...c, state: signal } : c
    ));
  };

  // Apply RL Action
  const applyActionMutation = useMutation({
    mutationFn: async (actionId: string) => {
      console.log('Applying RL Action:', actionId);
      return new Promise(resolve => setTimeout(resolve, 500));
    },
    onSuccess: () => {
      // In a real app we'd update list to show "Applied"
      alert("Optimization Action Applied Successfully!");
    }
  });

  return (
    <div className="space-y-6 animate-in fade-in duration-500">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold tracking-tight text-gray-900">Traffic Control Center</h1>
          <p className="text-muted-foreground mt-1">Manage traffic signals and apply AI optimizations.</p>
        </div>
        <div className="flex gap-2">
          <Button variant="outline"><Settings2 className="h-4 w-4 mr-2" /> Configuration</Button>
          <Button className="bg-purple-600 hover:bg-purple-700 text-white"><BrainCircuit className="h-4 w-4 mr-2" /> Auto-Optimize All</Button>
        </div>
      </div>

      {/* Manual Control Grid */}
      <h2 className="text-xl font-semibold flex items-center gap-2">
        <Signal className="h-5 w-5 text-blue-600" /> Active Controllers
      </h2>
      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-6">
        {controllers.map(controller => (
          <Card key={controller.id} className={cn("border-t-4", controller.mode === 'Intelligent' ? "border-t-purple-500" : "border-t-blue-500")}>
            <CardHeader className="pb-3">
              <div className="flex justify-between items-start">
                <div>
                  <CardTitle className="text-lg">{controller.name}</CardTitle>
                  <CardDescription>ID: {controller.id}</CardDescription>
                </div>
                <div className={cn("px-2 py-1 rounded text-xs font-bold uppercase",
                  controller.mode === 'Intelligent' ? "bg-purple-100 text-purple-700" : "bg-blue-100 text-blue-700")}>
                  {controller.mode}
                </div>
              </div>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                <div className="flex items-center justify-between">
                  <div className="flex flex-col">
                    <span className="text-xs text-muted-foreground uppercase">Current State</span>
                    <span className={cn("text-lg font-bold flex items-center gap-2",
                      controller.state === 'Green' ? "text-green-600" :
                        controller.state === 'Yellow' ? "text-yellow-600" : "text-red-600"
                    )}>
                      <div className={cn("h-3 w-3 rounded-full",
                        controller.state === 'Green' ? "bg-green-500 shadow-[0_0_8px_rgba(34,197,94,0.6)]" :
                          controller.state === 'Yellow' ? "bg-yellow-500" : "bg-red-500"
                      )} />
                      {controller.state}
                    </span>
                  </div>
                  <Button size="sm" variant="ghost" onClick={() => toggleMode(controller.id)}>
                    <RefreshCwIcon className="h-4 w-4 mr-1" /> Switch Mode
                  </Button>
                </div>

                {/* Manual Controls */}
                <div className={cn("grid grid-cols-3 gap-2 transition-all", controller.mode === 'Intelligent' ? "opacity-50 pointer-events-none grayscale" : "")}>
                  <Button size="sm" className="bg-green-600 hover:bg-green-700 text-white" onClick={() => setSignal(controller.id, 'Green')}>GO</Button>
                  <Button size="sm" className="bg-yellow-500 hover:bg-yellow-600 text-white" onClick={() => setSignal(controller.id, 'Yellow')}>YEL</Button>
                  <Button size="sm" className="bg-red-600 hover:bg-red-700 text-white" onClick={() => setSignal(controller.id, 'Red')}>STOP</Button>
                </div>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* AI Recommendations Section */}
      <h2 className="text-xl font-semibold flex items-center gap-2 mt-8">
        <Zap className="h-5 w-5 text-yellow-500" /> AI Optimization Feed
      </h2>
      <div className="space-y-4">
        {recommendations.map(action => (
          <Card key={action.action_id} className="overflow-hidden">
            <div className="flex flex-col md:flex-row">
              <div className="bg-gradient-to-br from-indigo-500 to-purple-600 text-white p-6 flex flex-col justify-center items-center md:w-48 text-center">
                <div className="text-3xl font-bold">{(action.confidence_score * 100).toFixed(0)}%</div>
                <div className="text-xs opacity-80 uppercase tracking-widest mt-1">Confidence</div>
              </div>
              <div className="p-6 flex-1 flex flex-col justify-center">
                <div className="flex justify-between items-start mb-2">
                  <div>
                    <h3 className="font-bold text-lg">{action.recommended_action}</h3>
                    <p className="text-muted-foreground">Target: <span className="font-semibold text-foreground">{action.intersection_name}</span></p>
                  </div>
                  <span className="bg-indigo-100 text-indigo-700 px-3 py-1 rounded-full text-xs font-bold">New Suggestion</span>
                </div>
                <p className="text-sm text-gray-600 mb-4">{action.reasoning}</p>
                <div className="flex gap-3">
                  <Button onClick={() => applyActionMutation.mutate(action.action_id)} disabled={applyActionMutation.isPending}>
                    <PlayCircle className="h-4 w-4 mr-2" /> Apply Optimization
                  </Button>
                  <Button variant="outline">Dismiss</Button>
                </div>
              </div>
            </div>
          </Card>
        ))}
      </div>
    </div>
  );
}

function RefreshCwIcon(props: any) {
  return (
    <svg
      {...props}
      xmlns="http://www.w3.org/2000/svg"
      width="24"
      height="24"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
    >
      <path d="M3 12a9 9 0 0 1 9-9 9.75 9.75 0 0 1 6.74 2.74L21 8" />
      <path d="M21 3v5h-5" />
      <path d="M21 12a9 9 0 0 1-9 9 9.75 9.75 0 0 1-6.74-2.74L3 16" />
      <path d="M8 16H3v5" />
    </svg>
  );
}

// Mock Data
const MOCK_CONTROLLERS = [
  { id: 'ctrl_01', name: 'Piazza Central', mode: 'Intelligent', state: 'Green' },
  { id: 'ctrl_02', name: 'Meskel Square East', mode: 'Manual', state: 'Red' },
  { id: 'ctrl_03', name: 'Bole Airport Rd', mode: 'Intelligent', state: 'Yellow' }
];

const MOCK_RL_ACTIONS = [
  {
    action_id: 'act_101',
    model_id: 'rl_model_v2',
    intersection_id: 'aa_01',
    intersection_name: 'Piazza Central',
    recommended_action: 'Extend Green Phase (North-South)',
    confidence_score: 0.94,
    reasoning: 'Heavy congestion detected on northbound lane. Increasing green time by 15s will reduce queue length by 40%.',
    created_at: new Date().toISOString()
  },
  {
    action_id: 'act_102',
    model_id: 'rl_model_v2',
    intersection_id: 'aa_05',
    intersection_name: 'Mexico Square',
    recommended_action: 'Switch to Phase 3',
    confidence_score: 0.88,
    reasoning: 'Clearing backlog from side streets required to prevent spillover.',
    created_at: new Date().toISOString()
  }
];
