import { apiClient } from "./client";
import type {
  Company,
  CompanyListResponse,
  Director,
  DirectorCreate,
  Filing,
  FilingListResponse,
  WorkflowCreateResponse,
  WorkflowEventCreate,
} from "../types/api";

// ── Companies ────────────────────────────────────────────────

export function listCompanies(params?: {
  risk?: string;
  due_before?: string;
  skip?: number;
  limit?: number;
}): Promise<CompanyListResponse> {
  const qs = new URLSearchParams();
  if (params?.risk) qs.set("risk", params.risk);
  if (params?.due_before) qs.set("due_before", params.due_before);
  if (params?.skip != null) qs.set("skip", String(params.skip));
  if (params?.limit != null) qs.set("limit", String(params.limit));
  const query = qs.toString();
  return apiClient.get<CompanyListResponse>(
    `/api/companies${query ? `?${query}` : ""}`,
  );
}

export function getCompany(id: string): Promise<Company> {
  return apiClient.get<Company>(`/api/companies/${id}`);
}

// ── Directors ────────────────────────────────────────────────

export function listDirectors(companyId: string): Promise<Director[]> {
  return apiClient.get<Director[]>(`/api/companies/${companyId}/directors`);
}

export function createDirector(
  companyId: string,
  data: DirectorCreate,
): Promise<Director> {
  return apiClient.post<Director>(
    `/api/companies/${companyId}/directors`,
    data,
  );
}

// ── Filings ──────────────────────────────────────────────────

export function listFilings(
  companyId: string,
  status?: string,
): Promise<FilingListResponse> {
  const qs = status ? `?status=${encodeURIComponent(status)}` : "";
  return apiClient.get<FilingListResponse>(
    `/api/companies/${companyId}/filings${qs}`,
  );
}

// Keep a flat alias for convenience
export function listFilingsFlat(
  companyId: string,
  status?: string,
): Promise<Filing[]> {
  return listFilings(companyId, status).then((r) => r.items);
}

// ── Workflows ────────────────────────────────────────────────

export function createWorkflowEvent(
  companyId: string,
  data: WorkflowEventCreate,
): Promise<WorkflowCreateResponse> {
  return apiClient.post<WorkflowCreateResponse>(
    `/api/companies/${companyId}/workflows/event`,
    data,
  );
}
