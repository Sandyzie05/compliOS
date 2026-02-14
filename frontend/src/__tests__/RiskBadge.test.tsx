import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { RiskBadge } from "../components/RiskBadge";

describe("RiskBadge", () => {
  it.each(["low", "medium", "high"] as const)(
    'renders badge for risk level "%s"',
    (level) => {
      render(<RiskBadge level={level} />);
      const badge = screen.getByText(level);
      expect(badge).toBeInTheDocument();
      expect(badge.className).toContain(`badge-${level}`);
    },
  );
});
