import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { ErrorMessage } from "../components/ErrorMessage";

describe("ErrorMessage", () => {
  it("renders nothing when error is null", () => {
    const { container } = render(<ErrorMessage error={null} />);
    expect(container.firstChild).toBeNull();
  });

  it("renders error message", () => {
    render(<ErrorMessage error={new Error("Something broke")} />);
    expect(screen.getByRole("alert")).toHaveTextContent("Something broke");
  });
});
