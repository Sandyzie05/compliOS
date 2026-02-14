import { Link } from "react-router-dom";

export function NotFoundPage() {
  return (
    <div className="page-center">
      <h1>404</h1>
      <p>Page not found.</p>
      <Link to="/dashboard" className="btn">
        Back to Dashboard
      </Link>
    </div>
  );
}
