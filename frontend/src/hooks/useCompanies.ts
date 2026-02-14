import { listCompanies } from "../api/companies";
import type { CompanyListResponse } from "../types/api";
import { useAsync } from "./useAsync";

export function useCompanies(params?: { risk?: string; due_before?: string }) {
  return useAsync<CompanyListResponse>(
    () => listCompanies(params),
    [params?.risk, params?.due_before],
  );
}
