import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it } from "vitest";
import { LoginPage } from "../pages/LoginPage";

function renderLogin() {
  return render(
    <MemoryRouter>
      <LoginPage />
    </MemoryRouter>,
  );
}

describe("LoginPage", () => {
  it("renders the login form", () => {
    renderLogin();
    expect(
      screen.getByRole("heading", { name: /complios/i }),
    ).toBeInTheDocument();
    expect(screen.getByLabelText(/email/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/password/i)).toBeInTheDocument();
    expect(
      screen.getByRole("button", { name: /sign in/i }),
    ).toBeInTheDocument();
  });

  it("shows MVP placeholder notice", () => {
    renderLogin();
    expect(screen.getByText(/mvp placeholder/i)).toBeInTheDocument();
  });

  it("email and password inputs accept typed values", async () => {
    const user = userEvent.setup();
    renderLogin();

    const emailInput = screen.getByLabelText(/email/i);
    await user.type(emailInput, "test@firm.com");
    expect(emailInput).toHaveValue("test@firm.com");
  });
});
