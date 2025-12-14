import React, { useState, useMemo } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { MapContainer, TileLayer, CircleMarker, Popup } from 'react-leaflet';
import {
  Plus,
  Map as MapIcon,
  List as ListIcon,
  Search,
  Activity,
  AlertTriangle,
  Signal,
  Navigation
} from 'lucide-react';
import { api } from '../../services/api';
import { Intersection } from '../../types';
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';
import { Button } from '../ui/button';
import 'leaflet/dist/leaflet.css';

// Extended interface for Mock display
interface MockIntersection extends Intersection {
  congestion?: 'High' | 'Medium' | 'Low';
}

// Mock Data for Fallback - Addis Ababa Locations
const MOCK_INTERSECTIONS: MockIntersection[] = [
  // Piazza (Arada)
  { intersection_id: 'aa_01', name: 'Piazza (Arada)', latitude: 9.0300, longitude: 38.7500, status: 'Online', traffic_light_controller_id: 'ctrl_01', congestion: 'High' },
  { intersection_id: 'aa_02', name: 'Arat Kilo', latitude: 9.0350, longitude: 38.7620, status: 'Online', traffic_light_controller_id: 'ctrl_02', congestion: 'Medium' },
  { intersection_id: 'aa_03', name: 'Sidist Kilo', latitude: 9.0450, longitude: 38.7650, status: 'Online', traffic_light_controller_id: 'ctrl_03', congestion: 'Low' },
  { intersection_id: 'aa_04', name: 'Leghar', latitude: 9.0100, longitude: 38.7520, status: 'Online', traffic_light_controller_id: 'ctrl_04', congestion: 'High' },
  { intersection_id: 'aa_05', name: 'Mexico', latitude: 9.0100, longitude: 38.7400, status: 'Online', traffic_light_controller_id: 'ctrl_05', congestion: 'High' },
  { intersection_id: 'aa_06', name: 'Meskel Square', latitude: 9.0110, longitude: 38.7600, status: 'Online', traffic_light_controller_id: 'ctrl_06', congestion: 'High' },
  { intersection_id: 'aa_07', name: 'Kazanchis', latitude: 9.0200, longitude: 38.7650, status: 'Online', traffic_light_controller_id: 'ctrl_07', congestion: 'Medium' },
  { intersection_id: 'aa_08', name: 'Stadium', latitude: 9.0120, longitude: 38.7550, status: 'Online', traffic_light_controller_id: 'ctrl_08', congestion: 'Medium' },

  // Bole & East Addis
  { intersection_id: 'aa_09', name: 'Megenagna', latitude: 9.0200, longitude: 38.8000, status: 'Online', traffic_light_controller_id: 'ctrl_09', congestion: 'High' },
  { intersection_id: 'aa_10', name: 'Hayahulet', latitude: 9.0150, longitude: 38.7850, status: 'Online', traffic_light_controller_id: 'ctrl_10', congestion: 'Medium' },
  { intersection_id: 'aa_11', name: 'Bole Medhanealem', latitude: 8.9950, longitude: 38.7800, status: 'Online', traffic_light_controller_id: 'ctrl_11', congestion: 'High' },
  { intersection_id: 'aa_12', name: 'Bole Michael', latitude: 8.9800, longitude: 38.7700, status: 'Online', traffic_light_controller_id: 'ctrl_12', congestion: 'Low' },
  { intersection_id: 'aa_13', name: 'Gerji', latitude: 8.9900, longitude: 38.8100, status: 'Online', traffic_light_controller_id: 'ctrl_13', congestion: 'Low' },
  { intersection_id: 'aa_14', name: 'Urael', latitude: 9.0100, longitude: 38.7700, status: 'Online', traffic_light_controller_id: 'ctrl_14', congestion: 'Medium' },
  { intersection_id: 'aa_15', name: 'CMC (St. Michael)', latitude: 9.0250, longitude: 38.8200, status: 'Online', traffic_light_controller_id: 'ctrl_15', congestion: 'Medium' },
  { intersection_id: 'aa_16', name: 'Gurd Shola', latitude: 9.0200, longitude: 38.8100, status: 'Online', traffic_light_controller_id: 'ctrl_16', congestion: 'Low' },
  { intersection_id: 'aa_17', name: 'Ayat', latitude: 9.0300, longitude: 38.8400, status: 'Online', traffic_light_controller_id: 'ctrl_17', congestion: 'Low' },

  // South & Southwest
  { intersection_id: 'aa_18', name: 'Saris Abo', latitude: 8.9700, longitude: 38.7600, status: 'Online', traffic_light_controller_id: 'ctrl_18', congestion: 'High' },
  { intersection_id: 'aa_19', name: 'Gotera', latitude: 8.9800, longitude: 38.7550, status: 'Online', traffic_light_controller_id: 'ctrl_19', congestion: 'Medium' },
  { intersection_id: 'aa_20', name: 'Kera', latitude: 8.9900, longitude: 38.7450, status: 'Online', traffic_light_controller_id: 'ctrl_20', congestion: 'Medium' },
  { intersection_id: 'aa_21', name: 'Kaliti', latitude: 8.9500, longitude: 38.7600, status: 'Online', traffic_light_controller_id: 'ctrl_21', congestion: 'High' },
  { intersection_id: 'aa_22', name: 'Lafto', latitude: 8.9600, longitude: 38.7300, status: 'Online', traffic_light_controller_id: 'ctrl_22', congestion: 'Low' },
  { intersection_id: 'aa_23', name: 'Tor Hailoch', latitude: 9.0050, longitude: 38.7200, status: 'Online', traffic_light_controller_id: 'ctrl_23', congestion: 'High' },
  { intersection_id: 'aa_24', name: 'Ayer Tena', latitude: 9.0000, longitude: 38.7000, status: 'Online', traffic_light_controller_id: 'ctrl_24', congestion: 'Medium' },
  { intersection_id: 'aa_25', name: 'Gofa Sefer', latitude: 8.9800, longitude: 38.7500, status: 'Online', traffic_light_controller_id: 'ctrl_25', congestion: 'Low' },

  // West & Northwest
  { intersection_id: 'aa_26', name: 'Kolfe', latitude: 9.0300, longitude: 38.7100, status: 'Online', traffic_light_controller_id: 'ctrl_26', congestion: 'Medium' },
  { intersection_id: 'aa_27', name: 'Asko', latitude: 9.0400, longitude: 38.7000, status: 'Online', traffic_light_controller_id: 'ctrl_27', congestion: 'High' },
  { intersection_id: 'aa_28', name: 'Jemo', latitude: 8.9600, longitude: 38.7100, status: 'Online', traffic_light_controller_id: 'ctrl_28', congestion: 'High' },
  { intersection_id: 'aa_29', name: 'Shiro Meda', latitude: 9.0500, longitude: 38.7600, status: 'Online', traffic_light_controller_id: 'ctrl_29', congestion: 'Low' },
  { intersection_id: 'aa_30', name: 'Entoto Road', latitude: 9.0600, longitude: 38.7700, status: 'Online', traffic_light_controller_id: 'ctrl_30', congestion: 'Low' },
];

interface IntersectionStats {
  total: number;
  online: number;
  offline: number;
  warning: number;
}

export function IntersectionsPage() {
  const [viewMode, setViewMode] = useState<'list' | 'map'>('list');
  const [searchQuery, setSearchQuery] = useState('');
  const [isAddModalOpen, setIsAddModalOpen] = useState(false);
  const [usingMockData, setUsingMockData] = useState(false);
  const queryClient = useQueryClient();

  const { data: intersections = [], isLoading, error } = useQuery({
    queryKey: ['intersections'],
    queryFn: async () => {
      try {
        const response = await api.get<Intersection[]>('/intersections');
        if (Array.isArray(response.data)) return response.data;
        if (response.data && Array.isArray((response.data as any).data)) {
          return (response.data as any).data;
        }
        return [];
      } catch (err) {
        console.warn('Failed to fetch intersections, falling back to mock data:', err);
        setUsingMockData(true);
        return MOCK_INTERSECTIONS;
      }
    }
  });

  const createMutation = useMutation({
    mutationFn: async (newIntersection: Partial<Intersection>) => {
      return api.post('/intersections', newIntersection);
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['intersections'] });
      setIsAddModalOpen(false);
    }
  });

  const stats: IntersectionStats = useMemo(() => {
    return intersections.reduce((acc: IntersectionStats, curr: Intersection) => {
      if (!curr) return acc;
      return {
        total: acc.total + 1,
        online: acc.online + (curr.status === 'Online' ? 1 : 0),
        offline: acc.offline + (curr.status === 'Offline' ? 1 : 0),
        warning: acc.warning + (curr.status === 'Error' ? 1 : 0),
      };
    }, { total: 0, online: 0, offline: 0, warning: 0 });
  }, [intersections]);

  const filteredIntersections = useMemo(() => {
    return intersections.filter((i: Intersection) => {
      if (!i) return false;
      const nameMatch = i.name?.toLowerCase().includes(searchQuery.toLowerCase());
      const idMatch = i.intersection_id?.includes(searchQuery);
      return nameMatch || idMatch;
    });
  }, [intersections, searchQuery]);

  // Mock form submission
  const handleCreate = (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    const formData = new FormData(e.currentTarget);
    createMutation.mutate({
      name: formData.get('name') as string,
      latitude: parseFloat(formData.get('latitude') as string),
      longitude: parseFloat(formData.get('longitude') as string),
      status: 'Online' // Default
    });
  };

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-[50vh]">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary"></div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="p-6 text-center text-red-500 bg-red-50 rounded-lg">
        <AlertTriangle className="h-12 w-12 mx-auto mb-2" />
        <h3 className="text-lg font-bold">Failed to load intersections</h3>
        <p>Please try again later.</p>
      </div>
    );
  }

  return (
    <div className="space-y-6 animate-in fade-in duration-500">
      {/* Header Section */}
      <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4">
        <div>
          <h1 className="text-3xl font-bold tracking-tight text-gray-900">Intersections</h1>
          <p className="text-muted-foreground mt-1">Manage and monitor traffic intersections across the network.</p>
        </div>
        <div className="flex items-center gap-2">
          <div className="flex bg-muted rounded-lg p-1">
            <button
              onClick={() => setViewMode('list')}
              className={`p-2 rounded-md text-sm font-medium transition-all ${viewMode === 'list' ? 'bg-white shadow text-primary' : 'text-muted-foreground hover:text-foreground'
                }`}
            >
              <ListIcon className="h-4 w-4" />
            </button>
            <button
              onClick={() => setViewMode('map')}
              className={`p-2 rounded-md text-sm font-medium transition-all ${viewMode === 'map' ? 'bg-white shadow text-primary' : 'text-muted-foreground hover:text-foreground'
                }`}
            >
              <MapIcon className="h-4 w-4" />
            </button>
          </div>
          <Button onClick={() => setIsAddModalOpen(true)} className="gap-2">
            <Plus className="h-4 w-4" /> Add Intersection
          </Button>
        </div>
      </div>

      {usingMockData && (
        <div className="bg-amber-100 border-l-4 border-amber-500 text-amber-700 p-4 rounded" role="alert">
          <p className="font-bold">Demo Mode Active</p>
          <p>Unable to connect to the backend. Showing specific coverage data for Addis Ababa.</p>
        </div>
      )}

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatsCard
          title="Total Intersections"
          value={stats.total}
          icon={Navigation}
          description="Active nodes"
        />
        <StatsCard
          title="Online"
          value={stats.online}
          icon={Signal}
          className="text-green-600"
          description="Operational"
        />
        <StatsCard
          title="Avg. Efficiency"
          value="94%"
          icon={Activity}
          className="text-blue-600"
          description="Traffic flow score"
        />
        <StatsCard
          title="Issues Detected"
          value={stats.offline + stats.warning}
          icon={AlertTriangle}
          className="text-amber-600"
          description="Requires attention"
        />
      </div>

      {/* Search and Filter Bar */}
      <div className="flex items-center gap-4 bg-card p-4 rounded-lg border shadow-sm">
        <div className="relative flex-1 max-w-sm">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
          <input
            type="text"
            placeholder="Search intersections..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="w-full pl-9 pr-4 py-2 text-sm border rounded-md focus:outline-none focus:ring-2 focus:ring-primary/20 bg-background"
          />
        </div>
      </div>

      {/* Main Content Area */}
      <div className="min-h-[500px]">
        {viewMode === 'list' ? (
          <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-6">
            {filteredIntersections.map((intersection: Intersection | MockIntersection) => (
              <IntersectionCard key={intersection.intersection_id} intersection={intersection} />
            ))}
            {filteredIntersections.length === 0 && (
              <div className="col-span-full py-12 text-center text-muted-foreground">
                No intersections found matching your search.
              </div>
            )}
          </div>
        ) : (
          <div className="h-[600px] rounded-xl overflow-hidden border shadow-lg relative z-0">
            <MapContainer
              center={[9.0300, 38.7500]} // Center on Addis Ababa
              zoom={13}
              style={{ height: '100%', width: '100%' }}
            >
              <TileLayer
                url="https://{s}.basemaps.cartocdn.com/rastertiles/voyager/{z}/{x}/{y}{r}.png"
                attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors &copy; <a href="https://carto.com/attributions">CARTO</a>'
              />
              {filteredIntersections.map((intersection: Intersection | MockIntersection) => (
                intersection.latitude && intersection.longitude && (
                  <CircleMarker
                    key={intersection.intersection_id}
                    center={[intersection.latitude, intersection.longitude]}
                    radius={8}
                    pathOptions={{
                      color: intersection.status === 'Online' ? '#16a34a' : '#dc2626',
                      fillColor: intersection.status === 'Online' ? '#22c55e' : '#ef4444',
                      fillOpacity: 0.7
                    }}
                  >
                    <Popup>
                      <div className="p-2">
                        <h3 className="font-bold">{intersection.name}</h3>
                        <p className="text-sm text-gray-600">{intersection.status}</p>
                        {'congestion' in intersection && (
                          <p className="text-sm font-semibold mt-1">
                            Congestion: <span className={
                              (intersection as MockIntersection).congestion === 'High' ? 'text-red-500' :
                                (intersection as MockIntersection).congestion === 'Medium' ? 'text-amber-500' : 'text-green-500'
                            }>{(intersection as MockIntersection).congestion}</span>
                          </p>
                        )}
                      </div>
                    </Popup>
                  </CircleMarker>
                )
              ))}
            </MapContainer>
          </div>
        )}
      </div>

      {/* Add Modal */}
      {isAddModalOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 backdrop-blur-sm animate-in fade-in duration-200">
          <div className="bg-card w-full max-w-md p-6 rounded-lg shadow-xl border m-4 animate-in zoom-in-95 duration-200">
            <h2 className="text-xl font-bold mb-4">Add New Intersection</h2>
            <form onSubmit={handleCreate} className="space-y-4">
              <div className="space-y-2">
                <label className="text-sm font-medium">Intersection Name</label>
                <input required name="name" className="w-full p-2 border rounded-md bg-background" placeholder="e.g. Main St & 5th Ave" />
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div className="space-y-2">
                  <label className="text-sm font-medium">Latitude</label>
                  <input required name="latitude" type="number" step="any" className="w-full p-2 border rounded-md bg-background" placeholder="40.7128" />
                </div>
                <div className="space-y-2">
                  <label className="text-sm font-medium">Longitude</label>
                  <input required name="longitude" type="number" step="any" className="w-full p-2 border rounded-md bg-background" placeholder="-74.0060" />
                </div>
              </div>
              <div className="flex justify-end gap-3 pt-4">
                <Button type="button" variant="outline" onClick={() => setIsAddModalOpen(false)}>Cancel</Button>
                <Button type="submit" disabled={createMutation.isPending}>
                  {createMutation.isPending ? 'Creating...' : 'Create Intersection'}
                </Button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}

function StatsCard({ title, value, icon: Icon, description, className }: {
  title: string;
  value: string | number;
  icon: any;
  description?: string;
  className?: string;
}) {
  return (
    <Card>
      <CardContent className="p-6">
        <div className="flex items-center justify-between space-y-0 pb-2">
          <p className="text-sm font-medium text-muted-foreground">{title}</p>
          <Icon className={`h-4 w-4 ${className || 'text-muted-foreground'}`} />
        </div>
        <div className="flex flex-col">
          <div className={`text-2xl font-bold ${className}`}>{value}</div>
          {description && (
            <p className="text-xs text-muted-foreground mt-1">{description}</p>
          )}
        </div>
      </CardContent>
    </Card>
  );
}

function IntersectionCard({ intersection }: { intersection: Intersection | MockIntersection }) {
  const isOnline = intersection.status === 'Online';
  const isError = intersection.status === 'Error';
  const isOffline = intersection.status === 'Offline';

  let statusColor = 'bg-gray-500';
  let statusText = 'text-gray-600';

  if (isOnline) {
    statusColor = 'bg-green-500';
    statusText = 'text-green-600';
  } else if (isError) {
    statusColor = 'bg-amber-500';
    statusText = 'text-amber-600';
  } else if (isOffline) {
    statusColor = 'bg-red-500';
    statusText = 'text-red-600';
  }

  // Handle Mock Congestion
  const mockInt = intersection as MockIntersection;
  let congestionColor = 'bg-gray-100 text-gray-800';

  if (mockInt.congestion === 'High') congestionColor = 'bg-red-100 text-red-800';
  if (mockInt.congestion === 'Medium') congestionColor = 'bg-yellow-100 text-yellow-800';
  if (mockInt.congestion === 'Low') congestionColor = 'bg-green-100 text-green-800';

  return (
    <Card className="hover:shadow-md transition-shadow cursor-pointer group">
      <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
        <CardTitle className="text-base font-medium truncate pr-4">
          {intersection.name}
        </CardTitle>
        <div className={`h-2.5 w-2.5 rounded-full ${statusColor} ${isOnline ? 'shadow-[0_0_8px_rgba(34,197,94,0.6)]' : ''}`} />
      </CardHeader>
      <CardContent>
        <div className="space-y-3 mt-2">
          {/* Status Row */}
          <div className="flex justify-between items-center text-sm">
            <span className="text-muted-foreground">Status</span>
            <span className={`font-medium ${statusText}`}>{intersection.status}</span>
          </div>

          {/* Congestion Row (Only for Mock/Enhanced Data) */}
          {mockInt.congestion && (
            <div className="flex justify-between items-center text-sm">
              <span className="text-muted-foreground">Traffic</span>
              <span className={`px-2 py-0.5 rounded-full text-xs font-semibold ${congestionColor}`}>
                {mockInt.congestion} Congestion
              </span>
            </div>
          )}

          {/* Controller Row */}
          <div className="flex justify-between items-center text-sm">
            <span className="text-muted-foreground">Controller</span>
            <span className="font-medium text-foreground">
              {intersection.traffic_light_controller_id ? 'Connected' : 'N/A'}
            </span>
          </div>
        </div>

        <div className="mt-4 pt-4 border-t flex justify-between items-center opacity-0 group-hover:opacity-100 transition-opacity">
          <span className="text-xs text-muted-foreground">ID: {intersection.intersection_id.slice(0, 8)}...</span>
          <Button variant="ghost" size="sm" className="h-8">View Details</Button>
        </div>
      </CardContent>
    </Card>
  );
}
