export interface User {
  id: string;
  username: string;
  role: 'admin' | 'analyst' | 'viewer';
  is_active: boolean;
  created_at?: string;
}

export interface LogEvent {
  id: string;
  source_type: string;
  event_type: string;
  severity: 'low' | 'medium' | 'high' | 'critical';
  timestamp: string;
  source_ip?: string;
  source_port?: number;
  dest_ip?: string;
  dest_port?: number;
  protocol?: string;
  username?: string;
  hostname?: string;
  message?: string;
  raw?: Record<string, unknown>;
  normalized?: Record<string, unknown>;
}

export interface Alert {
  id: string;
  rule_id: string;
  rule_name: string;
  severity: 'low' | 'medium' | 'high' | 'critical';
  status: 'open' | 'acknowledged' | 'resolved';
  description: string;
  source_ip?: string;
  username?: string;
  hostname?: string;
  matched_event_ids: string[];
  created_at: string;
}

export interface TimelineBucket {
  timestamp: string;
  count: number;
  critical: number;
  high: number;
  medium: number;
  low: number;
}
