import { useNavigate } from "react-router-dom";
import type { FormEvent } from "react";

/**
 * Placeholder login page – no real auth for MVP.
 * Clicking "Sign in" navigates to the dashboard.
 */
export function LoginPage() {
  const navigate = useNavigate();

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault();
    navigate("/dashboard");
  };

  return (
    <div className="page-center">
      <form className="login-form" onSubmit={handleSubmit}>
        <h1>CompliOS</h1>
        <p className="subtitle">Compliance management, simplified.</p>

        <label htmlFor="email">Email</label>
        <input
          id="email"
          type="email"
          placeholder="you@firm.com"
          autoComplete="email"
          required
        />

        <label htmlFor="password">Password</label>
        <input
          id="password"
          type="password"
          placeholder="••••••••"
          autoComplete="current-password"
          required
        />

        <button type="submit" className="btn btn-primary">
          Sign in
        </button>

        <p className="hint">MVP placeholder — no authentication is enforced.</p>
      </form>
    </div>
  );
}
