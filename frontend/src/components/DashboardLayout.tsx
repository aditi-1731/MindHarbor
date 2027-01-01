import { useEffect, useRef, useState } from "react";
import { Link, NavLink, Outlet, useNavigate } from "react-router-dom";
import {
  Anchor,
  BookOpen,
  ChevronDown,
  ClipboardCheck,
  LayoutDashboard,
  LifeBuoy,
  LogOut,
  MessageCircleHeart,
  Moon,
  ShieldCheck,
  Sun,
  User,
  Wind,
} from "lucide-react";
import type { LucideIcon } from "lucide-react";
import { useAuth, useTheme } from "../context/contexts";

interface NavItem {
  to: string;
  label: string;
  shortLabel: string;
  icon: LucideIcon;
  end?: boolean;
}

const NAV_ITEMS: NavItem[] = [
  { to: "/app", label: "Overview", shortLabel: "Home", icon: LayoutDashboard, end: true },
  { to: "/app/companion", label: "AI Companion", shortLabel: "Chat", icon: MessageCircleHeart },
  { to: "/app/check-ins", label: "My Check-ins", shortLabel: "Check-in", icon: ClipboardCheck },
  { to: "/app/activities", label: "Activities", shortLabel: "Activity", icon: Wind },
  { to: "/app/learn", label: "Learn", shortLabel: "Learn", icon: BookOpen },
  { to: "/app/support", label: "Support Centre", shortLabel: "Support", icon: LifeBuoy },
];

function getDisplayName(fullName: string | null | undefined, email: string | undefined): string {
  const trimmed = fullName?.trim();
  if (trimmed) return trimmed;
  const emailPrefix = email?.split("@")[0]?.trim();
  return emailPrefix || "Friend";
}

function getInitials(displayName: string): string {
  const parts = displayName.split(/\s+/).filter(Boolean);
  if (parts.length === 0) return "M";
  if (parts.length === 1) return parts[0].slice(0, 2).toUpperCase();
  return `${parts[0][0]}${parts[1][0]}`.toUpperCase();
}

export function DashboardLayout() {
  const { user, logout } = useAuth();
  const { theme, toggleTheme } = useTheme();
  const navigate = useNavigate();
  const [menuOpen, setMenuOpen] = useState(false);
  const menuContainerRef = useRef<HTMLDivElement>(null);

  const displayName = getDisplayName(user?.full_name, user?.email);
  const initials = getInitials(displayName);

  useEffect(() => {
    if (!menuOpen) return;

    function handleClickOutside(event: MouseEvent) {
      if (
        menuContainerRef.current &&
        !menuContainerRef.current.contains(event.target as Node)
      ) {
        setMenuOpen(false);
      }
    }

    function handleEscape(event: KeyboardEvent) {
      if (event.key === "Escape") {
        setMenuOpen(false);
      }
    }

    document.addEventListener("mousedown", handleClickOutside);
    document.addEventListener("keydown", handleEscape);
    return () => {
      document.removeEventListener("mousedown", handleClickOutside);
      document.removeEventListener("keydown", handleEscape);
    };
  }, [menuOpen]);

  async function handleLogout() {
    setMenuOpen(false);
    await logout();
    navigate("/login", { replace: true });
  }

  return (
    <div className="flex min-h-screen w-full overflow-x-hidden bg-[#F7F6F0] text-[#243A32] dark:bg-[#101916] dark:text-[#EDF2EE]">
      {/* Persistent Desktop Sidebar */}
      <aside
        aria-label="Workspace sidebar"
        className="hidden md:sticky md:top-0 md:flex md:h-screen md:w-64 md:shrink-0 md:flex-col md:border-r md:border-[#DCE9DF] md:bg-white/90 md:px-4 md:py-6 md:backdrop-blur-sm dark:border-[#243A32] dark:bg-[#15221D]"
      >
        <Link
          to="/app"
          className="mb-8 flex items-center gap-3 rounded-xl px-2 py-1 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[#243A32] dark:focus-visible:outline-[#DCE9DF]"
        >
          <span className="flex h-10 w-10 items-center justify-center rounded-2xl bg-[#243A32] text-[#F7F6F0] shadow-xs dark:bg-[#DCE9DF] dark:text-[#243A32]">
            <Anchor className="h-5 w-5" aria-hidden="true" />
          </span>
          <div className="min-w-0">
            <span className="block truncate text-lg font-bold tracking-tight text-[#243A32] dark:text-[#F7F6F0]">
              MindHarbor
            </span>
            <span className="block truncate text-[11px] font-medium text-[#526B60] dark:text-[#A4B9AE]">
              Reflection Space
            </span>
          </div>
        </Link>

        <nav aria-label="Primary navigation" className="flex-1 space-y-1.5">
          {NAV_ITEMS.map(({ to, label, icon: Icon, end }) => (
            <NavLink
              key={to}
              to={to}
              end={end}
              className={({ isActive }) =>
                `flex items-center gap-3 rounded-2xl px-3.5 py-2.5 text-sm font-medium transition-colors focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[#243A32] dark:focus-visible:outline-[#DCE9DF] ${
                  isActive
                    ? "bg-[#DCE9DF] text-[#243A32] shadow-2xs dark:bg-[#243A32] dark:text-[#F7F6F0]"
                    : "text-[#496358] hover:bg-[#F7F6F0] hover:text-[#243A32] dark:text-[#B1C4BA] dark:hover:bg-[#1D2D27] dark:hover:text-[#F7F6F0]"
                }`
              }
            >
              <Icon className="h-5 w-5 shrink-0" aria-hidden="true" />
              <span className="truncate">{label}</span>
            </NavLink>
          ))}
        </nav>

        <div className="mt-6 rounded-2xl border border-[#DCE9DF] bg-[#F7F6F0] p-3.5 text-xs leading-relaxed text-[#3F594E] dark:border-[#2A4239] dark:bg-[#101916] dark:text-[#B8CBC1]">
          <div className="flex items-start gap-2">
            <ShieldCheck className="mt-0.5 h-4 w-4 shrink-0 text-[#547566] dark:text-[#A7C5B6]" aria-hidden="true" />
            <Link
              to="/about-safety"
              className="font-medium underline decoration-[#779786] underline-offset-2 hover:text-[#243A32] focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[#243A32] dark:hover:text-white dark:focus-visible:outline-[#DCE9DF]"
            >
              MindHarbor is an awareness tool, not a healthcare provider
            </Link>
          </div>
        </div>
      </aside>

      {/* Right Column: Top Header + Main Content + Mobile Bottom Nav */}
      <div className="flex min-w-0 flex-1 flex-col">
        <header className="sticky top-0 z-30 border-b border-[#DCE9DF] bg-[#F7F6F0]/90 px-4 py-3 backdrop-blur-md sm:px-6 lg:px-8 dark:border-[#243A32] dark:bg-[#101916]/90">
          <div className="mx-auto flex w-full max-w-5xl items-center justify-between gap-3">
            {/* Mobile Brand */}
            <Link
              to="/app"
              className="flex min-w-0 items-center gap-2 md:hidden focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[#243A32] dark:focus-visible:outline-[#DCE9DF]"
            >
              <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-xl bg-[#243A32] text-[#F7F6F0] dark:bg-[#DCE9DF] dark:text-[#243A32]">
                <Anchor className="h-4 w-4" aria-hidden="true" />
              </span>
              <span className="truncate text-base font-bold tracking-tight text-[#243A32] dark:text-[#F7F6F0]">
                MindHarbor
              </span>
            </Link>

            <div className="hidden md:block">
              <p className="text-xs font-medium uppercase tracking-wider text-[#547265] dark:text-[#9CB3A7]">
                Personal Sanctuary
              </p>
            </div>

            <div className="flex items-center gap-2 sm:gap-3">
              <button
                type="button"
                onClick={toggleTheme}
                aria-label={theme === "light" ? "Switch to dark mode" : "Switch to light mode"}
                className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl border border-[#DCE9DF] bg-white text-[#243A32] transition-colors hover:bg-[#DCE9DF]/60 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[#243A32] dark:border-[#2A4239] dark:bg-[#15221D] dark:text-[#E2EDE7] dark:hover:bg-[#1F322B] dark:focus-visible:outline-[#DCE9DF] cursor-pointer"
              >
                {theme === "light" ? (
                  <Moon className="h-4 w-4" aria-hidden="true" />
                ) : (
                  <Sun className="h-4 w-4" aria-hidden="true" />
                )}
              </button>

              {/* Profile Menu */}
              <div ref={menuContainerRef} className="relative">
                <button
                  type="button"
                  onClick={() => setMenuOpen((prev) => !prev)}
                  aria-haspopup="menu"
                  aria-expanded={menuOpen}
                  aria-label="Open profile menu"
                  className="flex items-center gap-2 rounded-2xl border border-[#DCE9DF] bg-white px-2.5 py-1.5 text-left text-sm text-[#243A32] transition-colors hover:bg-[#DCE9DF]/50 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[#243A32] dark:border-[#2A4239] dark:bg-[#15221D] dark:text-[#F7F6F0] dark:hover:bg-[#1F322B] dark:focus-visible:outline-[#DCE9DF] cursor-pointer"
                >
                  <span className="flex h-7 w-7 shrink-0 items-center justify-center rounded-xl bg-[#DCE9DF] text-xs font-bold text-[#243A32] dark:bg-[#243A32] dark:text-[#DCE9DF]">
                    {initials}
                  </span>
                  <span className="hidden max-w-[140px] truncate text-xs font-semibold sm:inline">
                    {displayName}
                  </span>
                  <ChevronDown
                    className={`h-4 w-4 shrink-0 text-[#547265] transition-transform dark:text-[#A4B9AE] ${
                      menuOpen ? "rotate-180" : ""
                    }`}
                    aria-hidden="true"
                  />
                </button>

                {menuOpen && (
                  <div
                    role="menu"
                    aria-label="Profile menu"
                    className="absolute right-0 mt-2 w-60 rounded-2xl border border-[#DCE9DF] bg-white p-2 shadow-lg dark:border-[#2A4239] dark:bg-[#15221D]"
                  >
                    <div className="flex items-center gap-2.5 border-b border-[#EDF2EE] px-3 py-2.5 dark:border-[#243A32]">
                      <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-xl bg-[#DCE9DF] text-[#243A32] dark:bg-[#243A32] dark:text-[#DCE9DF]">
                        <User className="h-4 w-4" aria-hidden="true" />
                      </span>
                      <div className="min-w-0">
                        <p className="truncate text-xs font-semibold text-[#243A32] dark:text-[#F7F6F0]">
                          {displayName}
                        </p>
                        {user?.email && (
                          <p className="truncate text-[11px] text-[#547265] dark:text-[#9CB3A7]">
                            {user.email}
                          </p>
                        )}
                      </div>
                    </div>

                    <button
                      type="button"
                      role="menuitem"
                      onClick={handleLogout}
                      className="mt-1.5 flex w-full items-center gap-2.5 rounded-xl px-3 py-2 text-left text-sm font-medium text-[#8B2626] transition-colors hover:bg-[#FDF2F2] focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[#243A32] dark:text-[#FCA5A5] dark:hover:bg-[#3A1E1E] dark:focus-visible:outline-[#DCE9DF] cursor-pointer"
                    >
                      <LogOut className="h-4 w-4 shrink-0" aria-hidden="true" />
                      <span>Logout</span>
                    </button>
                  </div>
                )}
              </div>
            </div>
          </div>
        </header>

        {/* Main Content Area */}
        <main className="mx-auto flex w-full max-w-5xl flex-1 flex-col px-4 py-6 pb-28 sm:px-6 md:pb-8 lg:px-8 lg:py-8">
          <div className="flex-1">
            <Outlet />
          </div>

          {/* Persistent visible disclaimer link on every page inside the shell */}
          <footer className="mt-10 border-t border-[#DCE9DF] pt-4 text-center md:hidden dark:border-[#243A32]">
            <Link
              to="/about-safety"
              className="inline-flex items-center justify-center gap-1.5 text-xs font-medium text-[#3F594E] underline decoration-[#779786] underline-offset-2 hover:text-[#243A32] focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[#243A32] dark:text-[#B8CBC1] dark:hover:text-white dark:focus-visible:outline-[#DCE9DF]"
            >
              <ShieldCheck className="h-3.5 w-3.5 shrink-0" aria-hidden="true" />
              <span>MindHarbor is an awareness tool, not a healthcare provider</span>
            </Link>
          </footer>
        </main>
      </div>

      {/* Compact Mobile Bottom Navigation */}
      <nav
        aria-label="Mobile navigation"
        className="fixed inset-x-0 bottom-0 z-40 border-t border-[#DCE9DF] bg-white/95 px-1 pb-[max(0.4rem,env(safe-area-inset-bottom))] pt-1.5 backdrop-blur-md md:hidden dark:border-[#243A32] dark:bg-[#15221D]/95"
      >
        <div className="mx-auto flex w-full max-w-lg items-center justify-between">
          {NAV_ITEMS.map(({ to, label, shortLabel, icon: Icon, end }) => (
            <NavLink
              key={to}
              to={to}
              end={end}
              aria-label={label}
              className={({ isActive }) =>
                `flex min-w-0 flex-1 flex-col items-center justify-center gap-0.5 rounded-xl px-0.5 py-1.5 text-[10px] font-medium transition-colors focus-visible:outline-2 focus-visible:outline-offset-1 focus-visible:outline-[#243A32] dark:focus-visible:outline-[#DCE9DF] ${
                  isActive
                    ? "bg-[#DCE9DF] text-[#243A32] dark:bg-[#243A32] dark:text-[#F7F6F0]"
                    : "text-[#4D685C] hover:text-[#243A32] dark:text-[#A4B9AE] dark:hover:text-[#F7F6F0]"
                }`
              }
            >
              <Icon className="h-4 w-4 shrink-0" aria-hidden="true" />
              <span className="max-w-full truncate">{shortLabel}</span>
            </NavLink>
          ))}
        </div>
      </nav>
    </div>
  );
}
