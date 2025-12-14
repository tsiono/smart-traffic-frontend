export interface User {
  user_id: string;
  username: string;
  email: string;
  full_name: string;
  role: 'Admin' | 'Operator' | 'Viewer';
  is_active: boolean;
  created_at: string;
}

export interface Intersection {
  intersection_id: string;
  name: string;
  latitude?: number;
  longitude?: number;
  status: 'Online' | 'Offline' | 'Error';
  traffic_light_controller_id?: string;
}

export interface Alert {
  alert_id: string;
  intersection_id: string;
  alert_type: string;
  severity: 'Low' | 'Medium' | 'High' | 'Critical';
  title: string;
  description?: string;
  threshold_value?: number;
  actual_value?: number;
  status: 'Active' | 'Acknowledged' | 'Resolved';
  created_at: string;
  acknowledged_at?: string;
  resolved_at?: string;
  acknowledged_by?: string;
  resolved_by?: string;
}

export interface TrafficData {
  data_point_id: string;
  timestamp: string;
  intersection_id: string;
  vehicle_count_inbound?: number;
  vehicle_count_outbound?: number;
  avg_speed_inbound?: number;
  avg_speed_outbound?: number;
  congestion_level?: 'Low' | 'Moderate' | 'High' | 'Severe';
  current_signal_phase?: string;
  predicted_congestion_15min?: 'Low' | 'Moderate' | 'High' | 'Severe';
  predicted_delay_min?: number;
  data_source?: string;
}

export interface AIModel {
  model_id: string;
  name: string;
  model_type: 'prediction' | 'rl' | 'cv';
  version: string;
  description?: string;
  file_path?: string;
  config?: Record<string, any>;
  performance_metrics?: Record<string, any>;
  status: 'Training' | 'Active' | 'Deprecated';
  created_at: string;
  trained_at?: string;
  last_used_at?: string;
  created_by?: string;
}

export interface Prediction {
  prediction_id: string;
  model_id: string;
  intersection_id: string;
  prediction_type: string;
  prediction_value?: number;
  prediction_category?: string;
  confidence_score?: number;
  prediction_horizon_minutes: number;
  created_at: string;
  actual_value?: number;
  accuracy_score?: number;
}

export interface RLAction {
  action_id: string;
  model_id: string;
  intersection_id: string;
  recommended_action: string;
  action_value?: number;
  confidence_score?: number;
  applied: 'Pending' | 'Applied' | 'Rejected';
  created_at: string;
  applied_at?: string;
  reward?: number;
  reasoning?: string;
}

export interface Camera {
  camera_id: string;
  intersection_id: string;
  location_description?: string;
  ip_address?: string;
  resolution?: string;
  status: 'Active' | 'Inactive' | 'Faulty';
  stream_url?: string;
}

export interface Sensor {
  sensor_id: string;
  intersection_id: string;
  type: 'Loop Detector' | 'Radar' | 'Lidar' | 'Acoustic';
  status: 'Active' | 'Inactive' | 'Faulty';
  installation_date?: string;
  last_calibration?: string;
}

export interface ApiResponse<T> {
  data?: T;
  message?: string;
  error?: string;
}

export interface DashboardStats {
  total_intersections: number;
  active_intersections: number;
  total_alerts: number;
  critical_alerts: number;
  avg_traffic_flow: number;
  system_uptime: string;
}
