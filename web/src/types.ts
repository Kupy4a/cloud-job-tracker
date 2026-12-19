export type ApplicationStatus =
  | 'saved'
  | 'applied'
  | 'screening'
  | 'technical_interview'
  | 'offer'
  | 'rejected'
  | 'archived';

export interface TokenResponse {
  access_token: string;
  token_type: string;
}

export interface LoginRequest {
  email: string;
  password: string;
}

export interface RegisterRequest {
  email: string;
  password: string;
  full_name: string;
}

export interface UserRead {
  id: string;
  email: string;
  full_name: string;
  created_at: string;
}

export interface ApplicationRead {
  id: string;
  company: string;
  position: string;
  job_url: string | null;
  status: ApplicationStatus;
  applied_at: string | null;
  notes: string | null;
  created_at: string;
  updated_at: string;
}

export interface ApplicationFormData {
  company: string;
  position: string;
  job_url: string;
  status: ApplicationStatus;
  applied_at: string;
  notes: string;
}

export interface ApplicationWritePayload {
  company: string;
  position: string;
  job_url: string | null;
  status: ApplicationStatus;
  applied_at: string | null;
  notes: string | null;
}

export interface StatsSummary {
  total: number;
  saved: number;
  applied: number;
  screening: number;
  technical_interview: number;
  offer: number;
  rejected: number;
  archived: number;
}

export interface DashboardCard {
  status: ApplicationStatus;
  label: string;
  count: number;
}

export interface DashboardSummary {
  total: number;
  cards: DashboardCard[];
}
