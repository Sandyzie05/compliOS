/* ---------------------------------------------------------------
 * TypeScript types mirroring the backend Pydantic schemas.
 * Keep in sync with backend/app/schemas/*.py
 * ------------------------------------------------------------- */

// ── Company ──────────────────────────────────────────────────

export type RiskLevel = "low" | "medium" | "high";

export interface Company {
  id: string;
  cin: string;
  name: string;
  reg_date: string; // ISO date
  risk_level: RiskLevel;
  created_at: string;
  updated_at: string;
}

export interface CompanyCreate {
  cin: string;
  name: string;
  reg_date: string;
  risk_level?: RiskLevel;
}

export interface CompanyListResponse {
  items: Company[];
  total: number;
  skip: number;
  limit: number;
}

// ── Director ─────────────────────────────────────────────────

export interface Director {
  id: string;
  company_id: string;
  din: string;
  name: string;
  email: string | null;
  appointment_date: string | null;
  cessation_date: string | null;
  created_at: string;
}

export interface DirectorCreate {
  din: string;
  name: string;
  email?: string | null;
  appointment_date?: string | null;
  cessation_date?: string | null;
}

// ── Filing ───────────────────────────────────────────────────

export interface Filing {
  id: string;
  company_id: string;
  filing_type: string;
  due_date: string;
  status: string;
  filed_date: string | null;
  created_at: string;
  updated_at: string;
}

export interface FilingListResponse {
  items: Filing[];
  total: number;
}

// ── Workflow Event ───────────────────────────────────────────

export interface WorkflowEvent {
  id: string;
  company_id: string;
  filing_id: string | null;
  workflow_type: string;
  triggered_by: string;
  due_date: string;
  status: string;
  created_at: string;
}

export interface WorkflowEventCreate {
  type: string;
  triggered_by: string;
  due_date: string;
}

export interface WorkflowCreateResponse {
  filing: Filing;
  workflow_event: WorkflowEvent;
}

// ── Health ───────────────────────────────────────────────────

export interface HealthResponse {
  status: string;
  database: string;
}
