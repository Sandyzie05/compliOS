import type { RiskLevel } from "../types/api";

const COLORS: Record<RiskLevel, string> = {
  low: "badge-low",
  medium: "badge-medium",
  high: "badge-high",
};

export function RiskBadge({ level }: { level: RiskLevel }) {
  return <span className={`badge ${COLORS[level]}`}>{level}</span>;
}
