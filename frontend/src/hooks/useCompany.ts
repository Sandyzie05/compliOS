import { getCompany, listDirectors, listFilingsFlat } from "../api/companies";
import type { Company, Director, Filing } from "../types/api";
import { useAsync } from "./useAsync";

export function useCompanyDetail(companyId: string) {
  const company = useAsync<Company>(() => getCompany(companyId), [companyId]);
  const directors = useAsync<Director[]>(
    () => listDirectors(companyId),
    [companyId],
  );
  const filings = useAsync<Filing[]>(
    () => listFilingsFlat(companyId),
    [companyId],
  );

  return { company, directors, filings };
}
