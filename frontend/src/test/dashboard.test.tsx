import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";
import { DashboardLayout } from "../components/DashboardLayout";
import { AuthContext, ThemeContext, type AuthContextValue } from "../context/contexts";
import OverviewPage from "../pages/OverviewPage";

describe("DashboardLayout shell", () => {
  it("renders all six navigation items, marks the active item, shows disclaimer, and logs out", async () => {
    const user = userEvent.setup();
    const logoutMock = vi.fn().mockResolvedValue(undefined);

    const authValue: AuthContextValue = {
      user: {
        id: 1,
        email: "aarav@example.com",
        full_name: "Aarav Sharma",
        is_active: true,
        created_at: "2027-01-01T00:00:00Z",
      },
      isLoading: false,
      isAuthenticated: true,
      login: vi.fn(),
      register: vi.fn(),
      logout: logoutMock,
      refreshUser: vi.fn(),
    };

    render(
      <ThemeContext.Provider
        value={{ theme: "light", toggleTheme: vi.fn(), setTheme: vi.fn() }}
      >
        <AuthContext.Provider value={authValue}>
          <MemoryRouter initialEntries={["/app"]}>
            <Routes>
              <Route path="/login" element={<div>Login Page</div>} />
              <Route path="/app" element={<DashboardLayout />}>
                <Route index element={<OverviewPage />} />
              </Route>
            </Routes>
          </MemoryRouter>
        </AuthContext.Provider>
      </ThemeContext.Provider>
    );

    const sidebarNav = screen.getByRole("navigation", { name: /primary navigation/i });
    const expectedItems = [
      "Overview",
      "AI Companion",
      "My Check-ins",
      "Activities",
      "Learn",
      "Support Centre",
    ];

    for (const label of expectedItems) {
      expect(within(sidebarNav).getByRole("link", { name: label })).toBeInTheDocument();
    }

    expect(
      within(sidebarNav).getByRole("link", { name: "Overview" })
    ).toHaveAttribute("aria-current", "page");

    expect(screen.getByText("Hello, Aarav Sharma")).toBeInTheDocument();
    expect(
      screen.getAllByRole("link", {
        name: /mindharbor is an awareness tool, not a healthcare provider/i,
      }).length
    ).toBeGreaterThanOrEqual(1);

    await user.click(screen.getByRole("button", { name: /open profile menu/i }));
    await user.click(screen.getByRole("menuitem", { name: /logout/i }));

    expect(logoutMock).toHaveBeenCalledTimes(1);
    expect(await screen.findByText("Login Page")).toBeInTheDocument();
  });
});
