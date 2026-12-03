import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import LandingPage from "./page";

describe("LandingPage", () => {
  it("renders the landing heading with the institution name", () => {
    render(<LandingPage />);
    expect(
      screen.getByRole("heading", { level: 1, name: "Northbridge University: AI ACTION" }),
    ).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Sign in" })).toHaveAttribute("href", "/login");
  });
});
