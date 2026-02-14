import { Link } from "react-router-dom";
import { ErrorMessage } from "../components/ErrorMessage";
import { RiskBadge } from "../components/RiskBadge";
import { Spinner } from "../components/Spinner";
import { useCompanies } from "../hooks/useCompanies";

export function DashboardPage() {
  const { data, error, is_loading } = useCompanies();

  return (
    <section>
      <h1>Firms Dashboard</h1>

      {is_loading && <Spinner />}
      <ErrorMessage error={error} />

      {data && data.items.length === 0 && (
        <p>No companies found. Create one via the API.</p>
      )}

      {data && data.items.length > 0 && (
        <table className="data-table">
          <thead>
            <tr>
              <th>CIN</th>
              <th>Company Name</th>
              <th>Registration Date</th>
              <th>Risk</th>
              <th />
            </tr>
          </thead>
          <tbody>
            {data.items.map((c) => (
              <tr key={c.id}>
                <td>
                  <code>{c.cin}</code>
                </td>
                <td>{c.name}</td>
                <td>{c.reg_date}</td>
                <td>
                  <RiskBadge level={c.risk_level} />
                </td>
                <td>
                  <Link to={`/companies/${c.id}`} className="btn btn-sm">
                    View
                  </Link>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}

      {data && (
        <p className="meta">
          Showing {data.items.length} of {data.total} companies
        </p>
      )}
    </section>
  );
}
