import { useState } from "react";
import type { FormEvent } from "react";
import { useParams } from "react-router-dom";
import { createWorkflowEvent } from "../api/companies";
import { ErrorMessage } from "../components/ErrorMessage";
import { RiskBadge } from "../components/RiskBadge";
import { Spinner } from "../components/Spinner";
import { useCompanyDetail } from "../hooks/useCompany";
import type { WorkflowEventCreate } from "../types/api";

export function CompanyPage() {
  const { companyId } = useParams<{ companyId: string }>();
  const { company, directors, filings } = useCompanyDetail(companyId!);

  // ── Workflow creation form state ──────────────────────────
  const [wfForm, setWfForm] = useState<WorkflowEventCreate>({
    type: "",
    triggered_by: "",
    due_date: "",
  });
  const [wfBusy, setWfBusy] = useState(false);
  const [wfError, setWfError] = useState<Error | null>(null);
  const [wfSuccess, setWfSuccess] = useState(false);

  const handleCreateWorkflow = async (e: FormEvent) => {
    e.preventDefault();
    setWfBusy(true);
    setWfError(null);
    setWfSuccess(false);
    try {
      await createWorkflowEvent(companyId!, wfForm);
      setWfSuccess(true);
      setWfForm({ type: "", triggered_by: "", due_date: "" });
      filings.refetch();
    } catch (err: unknown) {
      setWfError(err instanceof Error ? err : new Error(String(err)));
    } finally {
      setWfBusy(false);
    }
  };

  // ── Render ────────────────────────────────────────────────

  if (company.is_loading) return <Spinner />;
  if (company.error) return <ErrorMessage error={company.error} />;
  if (!company.data) return <p>Company not found.</p>;

  const c = company.data;

  return (
    <section>
      {/* ── Company header ─────────────────────────────────── */}
      <h1>{c.name}</h1>
      <dl className="detail-grid">
        <dt>CIN</dt>
        <dd>
          <code>{c.cin}</code>
        </dd>
        <dt>Registration Date</dt>
        <dd>{c.reg_date}</dd>
        <dt>Risk Level</dt>
        <dd>
          <RiskBadge level={c.risk_level} />
        </dd>
      </dl>

      {/* ── Directors ──────────────────────────────────────── */}
      <h2>Directors</h2>
      {directors.is_loading && <Spinner />}
      <ErrorMessage error={directors.error} />
      {directors.data && directors.data.length === 0 && (
        <p>No directors on file.</p>
      )}
      {directors.data && directors.data.length > 0 && (
        <table className="data-table">
          <thead>
            <tr>
              <th>DIN</th>
              <th>Name</th>
              <th>Email</th>
              <th>Appointed</th>
            </tr>
          </thead>
          <tbody>
            {directors.data.map((d) => (
              <tr key={d.id}>
                <td>
                  <code>{d.din}</code>
                </td>
                <td>{d.name}</td>
                <td>{d.email ?? "—"}</td>
                <td>{d.appointment_date ?? "—"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}

      {/* ── Filings ────────────────────────────────────────── */}
      <h2>Filings</h2>
      {filings.is_loading && <Spinner />}
      <ErrorMessage error={filings.error} />
      {filings.data && filings.data.length === 0 && <p>No filings yet.</p>}
      {filings.data && filings.data.length > 0 && (
        <table className="data-table">
          <thead>
            <tr>
              <th>Type</th>
              <th>Due Date</th>
              <th>Status</th>
              <th>Filed</th>
            </tr>
          </thead>
          <tbody>
            {filings.data.map((f) => (
              <tr key={f.id}>
                <td>{f.filing_type}</td>
                <td>{f.due_date}</td>
                <td>
                  <span className={`status status-${f.status}`}>
                    {f.status}
                  </span>
                </td>
                <td>{f.filed_date ?? "—"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}

      {/* ── Create Event-Workflow ──────────────────────────── */}
      <h2>Create Event Workflow</h2>
      <form className="inline-form" onSubmit={handleCreateWorkflow}>
        <label htmlFor="wf-type">Type</label>
        <input
          id="wf-type"
          placeholder="e.g. AOC-4"
          required
          value={wfForm.type}
          onChange={(e) => setWfForm({ ...wfForm, type: e.target.value })}
        />

        <label htmlFor="wf-triggered-by">Triggered By</label>
        <input
          id="wf-triggered-by"
          placeholder="e.g. admin@firm.com"
          required
          value={wfForm.triggered_by}
          onChange={(e) =>
            setWfForm({ ...wfForm, triggered_by: e.target.value })
          }
        />

        <label htmlFor="wf-due-date">Due Date</label>
        <input
          id="wf-due-date"
          type="date"
          required
          value={wfForm.due_date}
          onChange={(e) => setWfForm({ ...wfForm, due_date: e.target.value })}
        />

        <button type="submit" className="btn btn-primary" disabled={wfBusy}>
          {wfBusy ? "Creating…" : "Create Workflow"}
        </button>
      </form>

      <ErrorMessage error={wfError} />
      {wfSuccess && (
        <p className="success-message" role="status">
          Workflow created successfully!
        </p>
      )}
    </section>
  );
}
