export interface RTOData {
  // null means the provider did not say
  owner_count: number | null;
  registration_date: string | null;
  insurance_expiry: string | null;
  hypothecation: boolean | null;
  challan_count: number | null;
  challan_amount: number | null;
  blacklist_status: boolean | null;
  fitness_upto: string | null;
  fuel_type: string;
  make: string;
  model: string;
  year: number | null;
  color: string;
  rto_location: string;
  vehicle_class: string;
  is_mock: boolean;
}

export interface DamageDetection {
  class_name: string;
  confidence?: number;
  location?: string;
  severity: 'minor' | 'moderate' | 'severe';
  bbox?: [number, number, number, number];
  repair_cost_min: number;
  repair_cost_max: number;
}

export interface DamageData {
  overall_damage_score: number;
  total_repair_estimate_min: number;
  total_repair_estimate_max: number;
  detections_per_photo: DamageDetection[][];
  annotated_photo_urls: string[];
  photos_checked: number;
  total_detections: number;
  severe_detections: number;
  unavailable?: boolean;
}

export interface SimilarListing {
  make: string;
  model: string;
  year: number;
  mileage: number;
  asking_price: number;
  city: string;
  platform: string;
  listing_url: string;
}

export interface PriceData {
  fair_price_inr: number;
  asking_price_inr: number | null;
  asking_vs_market_pct: number | null;
  verdict: 'underpriced' | 'fair' | 'overpriced';
  market_percentile: number | null;
  similar_listings: SimilarListing[];
  confidence: 'high' | 'medium' | 'low';
}

export interface KnownFault {
  description: string;
  severity: 'minor' | 'moderate' | 'severe';
  avg_fix_cost_inr: number;
}

export interface MaintenanceData {
  yr1_cost: number;
  yr2_cost: number;
  yr3_cost: number;
  total_3yr_cost: number;
  known_faults: KnownFault[];
  breakdown: {
    routine_service: number;
    parts_replacement: number;
    major_service: number;
  };
}

export interface TrustScore {
  grade: 'A' | 'B+' | 'B' | 'C' | 'D' | 'F';
  numeric_score: number;
  rto_score: number;
  price_score: number;
  damage_score: number;
  maintenance_score: number;
}

export interface Report {
  report_id: string;
  vehicle_number: string;
  status: 'processing' | 'completed' | 'failed';
  trust_score: TrustScore | null;
  rto_data: RTOData | null;
  damage_data: DamageData | null;
  price_data: PriceData | null;
  maintenance_data: MaintenanceData | null;
  negotiation_script: string | null;
  created_at: string;
  share_token: string | null;
  processing_started_at: string | null;
  processing_completed_at: string | null;
}

export interface CreateReportRequest {
  vehicle_number: string;
  asking_price?: number;
  photo_urls?: string[];
}

export interface ApiResponse<T> {
  success: boolean;
  data: T;
  error: string | null;
}
