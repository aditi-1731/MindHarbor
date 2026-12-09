import { useState } from "react";
import { Link, NavLink, Outlet } from "react-router-dom";
import { Anchor, Moon, Sun, LifeBuoy, Menu, X, ShieldCheck } from "lucide-react";
import { useTheme, useAuth } from "../context/contexts";
import { Button } from "./ui/Button";
import { CrisisModal } from "./CrisisModal";

export function PublicLayout() {
  const { theme, toggleTheme } = useTheme();
  const { isAuthenticated } = useAuth();
  const [crisisOpen, setCrisisOpen] = useState(false);
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  const navLinkClass = ({ isActive }: { isActive: boolean }) =>
    `text-sm font-medium transition-colors ${
      isActive
        ? "text-[#2b7a78] dark:text-[#5eead4]"
        : "text-[#4c615e] hover:text-[#1e2d2b] dark:text-[#a6beb9] dark:hover:text-white"
    }`;

  return (
    <div className="flex min-h-screen flex-col">
      {/* Subtle Non-Clinical Top Notice */}
      <div className="border-b border-[#dfeae7] bg-[#edf6f5] px-4 py-1.5 text-center text-xs text-[#285755] dark:border-[#1e3336] dark:bg-[#102224] dark:text-[#98d6d2]">
        <span className="inline-flex items-center gap-1.5">
          <ShieldCheck className="h-3.5 w-3.5 shrink-0" />
          MindHarbor is a non-clinical self-reflection companion — not therapy or medical advice. In distress?{" "}
          <button
            type="button"
            onClick={() => setCrisisOpen(true)}
            className="font-semibold underline underline-offset-2 hover:text-[#163a38] dark:hover:text-white cursor-pointer"
          >
            Tele-MANAS 14416 (24/7)
          </button>
        </span>
      </div>

      {/* Main Navigation */}
      <header className="sticky top-0 z-40 border-b border-[#e2eae8]/80 bg-[#f6f8f7]/90 backdrop-blur-md dark:border-[#1f3136] dark:bg-[#0f171a]/90">
        <div className="mx-auto flex h-16 max-w-6xl items-center justify-between px-4 sm:px-6">
          <Link to="/" className="flex items-center gap-2.5">
            <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-[#2b7a78] text-white shadow-xs dark:bg-[#3aaea9] dark:text-[#0b1517]">
              <Anchor className="h-5 w-5" />
            </div>
            <div>
              <span className="text-lg font-bold tracking-tight text-[#1e2d2b] dark:text-white">
                MindHarbor
              </span>
            </div>
          </Link>

          <nav className="hidden items-center gap-7 md:flex" aria-label="Main navigation">
            <NavLink to="/" end className={navLinkClass}>
              Home
            </NavLink>
            <NavLink to="/about-safety" className={navLinkClass}>
              About &amp; Safety
            </NavLink>
            {isAuthenticated && (
              <NavLink to="/app" className={navLinkClass}>
                Dashboard
              </NavLink>
            )}
          </nav>

          <div className="hidden items-center gap-2.5 md:flex">
            <Button
              variant="crisis"
              size="sm"
              onClick={() => setCrisisOpen(true)}
              aria-label="Open urgent crisis helplines"
            >
              <LifeBuoy className="h-4 w-4" />
              Need urgent help?
            </Button>

            <button
              type="button"
              onClick={toggleTheme}
              aria-label={`Switch to ${theme === "light" ? "dark" : "light"} mode`}
              className="flex h-9 w-9 items-center justify-center rounded-xl border border-[#d6e1df] bg-white text-[#4c615e] hover:bg-[#edf3f2] dark:border-[#24373c] dark:bg-[#142024] dark:text-[#b4c7c4] dark:hover:bg-[#1d2e33] cursor-pointer"
            >
              {theme === "light" ? <Moon className="h-4 w-4" /> : <Sun className="h-4 w-4" />}
            </button>

            {isAuthenticated ? (
              <Link to="/app">
                <Button size="sm">Open App</Button>
              </Link>
            ) : (
              <>
                <Link to="/login">
                  <Button variant="ghost" size="sm">
                    Sign In
                  </Button>
                </Link>
                <Link to="/register">
                  <Button size="sm">Get Started</Button>
                </Link>
              </>
            )}
          </div>

          {/* Mobile Controls */}
          <div className="flex items-center gap-2 md:hidden">
            <button
              type="button"
              onClick={() => setCrisisOpen(true)}
              aria-label="Urgent crisis support"
              className="inline-flex items-center gap-1 rounded-lg bg-[#b91c1c] px-2.5 py-1.5 text-xs font-semibold text-white"
            >
              <LifeBuoy className="h-3.5 w-3.5" />
              Help
            </button>
            <button
              type="button"
              onClick={toggleTheme}
              aria-label="Toggle dark mode"
              className="flex h-9 w-9 items-center justify-center rounded-lg border border-[#d6e1df] bg-white dark:border-[#24373c] dark:bg-[#142024]"
            >
              {theme === "light" ? <Moon className="h-4 w-4" /> : <Sun className="h-4 w-4" />}
            </button>
            <button
              type="button"
              onClick={() => setMobileMenuOpen((v) => !v)}
              aria-label={mobileMenuOpen ? "Close menu" : "Open menu"}
              aria-expanded={mobileMenuOpen}
              className="flex h-9 w-9 items-center justify-center rounded-lg border border-[#d6e1df] bg-white dark:border-[#24373c] dark:bg-[#142024]"
            >
              {mobileMenuOpen ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
            </button>
          </div>
        </div>

        {/* Mobile Dropdown */}
        {mobileMenuOpen && (
          <div className="border-t border-[#e2eae8] bg-white px-4 py-4 md:hidden dark:border-[#1f3136] dark:bg-[#121c20]">
            <div className="flex flex-col gap-3">
              <NavLink
                to="/"
                end
                className={navLinkClass}
                onClick={() => setMobileMenuOpen(false)}
              >
                Home
              </NavLink>
              <NavLink
                to="/about-safety"
                className={navLinkClass}
                onClick={() => setMobileMenuOpen(false)}
              >
                About &amp; Safety
              </NavLink>
              <div className="flex gap-2 pt-2">
                {isAuthenticated ? (
                  <Link
                    to="/app"
                    className="w-full"
                    onClick={() => setMobileMenuOpen(false)}
                  >
                    <Button className="w-full">Open Dashboard</Button>
                  </Link>
                ) : (
                  <>
                    <Link
                      to="/login"
                      className="flex-1"
                      onClick={() => setMobileMenuOpen(false)}
                    >
                      <Button variant="outline" className="w-full">
                        Sign In
                      </Button>
                    </Link>
                    <Link
                      to="/register"
                      className="flex-1"
                      onClick={() => setMobileMenuOpen(false)}
                    >
                      <Button className="w-full">Get Started</Button>
                    </Link>
                  </>
                )}
              </div>
            </div>
          </div>
        )}
      </header>

      <main className="flex-1">
        <Outlet />
      </main>

      {/* Footer with Verified Helplines & Non-Clinical Disclaimer */}
      <footer className="border-t border-[#dce6e4] bg-white py-10 dark:border-[#1f3136] dark:bg-[#0c1316]">
        <div className="mx-auto max-w-6xl px-4 sm:px-6">
          <div className="grid gap-8 md:grid-cols-3">
            <div>
              <div className="flex items-center gap-2">
                <Anchor className="h-5 w-5 text-[#2b7a78] dark:text-[#5eead4]" />
                <span className="font-bold text-[#1e2d2b] dark:text-white">MindHarbor</span>
              </div>
              <p className="mt-3 text-xs leading-relaxed text-[#5b6e6b] dark:text-[#98b0ac]">
                A calm, non-clinical mental wellness awareness and self-reflection space built for students and young adults in India. Not a substitute for professional mental health care.
              </p>
            </div>

            <div>
              <h4 className="text-sm font-semibold text-[#1e2d2b] dark:text-white">Platform</h4>
              <ul className="mt-3 space-y-2 text-xs text-[#5b6e6b] dark:text-[#98b0ac]">
                <li>
                  <Link to="/" className="hover:text-[#2b7a78] dark:hover:text-[#5eead4]">
                    Home
                  </Link>
                </li>
                <li>
                  <Link to="/about-safety" className="hover:text-[#2b7a78] dark:hover:text-[#5eead4]">
                    About &amp; Safety Architecture
                  </Link>
                </li>
                <li>
                  <Link to="/login" className="hover:text-[#2b7a78] dark:hover:text-[#5eead4]">
                    Sign In
                  </Link>
                </li>
                <li>
                  <Link to="/register" className="hover:text-[#2b7a78] dark:hover:text-[#5eead4]">
                    Create Free Account
                  </Link>
                </li>
              </ul>
            </div>

            <div>
              <h4 className="text-sm font-semibold text-[#1e2d2b] dark:text-white">
                Verified India Helplines (24/7)
              </h4>
              <ul className="mt-3 space-y-2 text-xs text-[#5b6e6b] dark:text-[#98b0ac]">
                <li>
                  <strong>Tele-MANAS:</strong>{" "}
                  <a href="tel:14416" className="font-semibold text-[#2b7a78] underline dark:text-[#5eead4]">
                    14416
                  </a>{" "}
                  / 1800-891-4416
                </li>
                <li>
                  <strong>Emergency Services:</strong>{" "}
                  <a href="tel:112" className="font-semibold text-red-700 underline dark:text-red-400">
                    112
                  </a>
                </li>
                <li>
                  <strong>KIRAN Helpline:</strong> 1800-599-0019
                </li>
                <li>
                  <button
                    type="button"
                    onClick={() => setCrisisOpen(true)}
                    className="font-semibold text-[#2b7a78] hover:underline dark:text-[#5eead4] cursor-pointer"
                  >
                    View all support resources &rarr;
                  </button>
                </li>
              </ul>
            </div>
          </div>

          <div className="mt-8 border-t border-[#e7efed] pt-6 text-center text-xs text-[#6c807d] dark:border-[#1c2d31] dark:text-[#7f9894]">
            &copy; {new Date().getFullYear()} MindHarbor. Non-clinical self-reflection &amp; wellness awareness tool. Never diagnoses, treats, or prescribes.
          </div>
        </div>
      </footer>

      <CrisisModal open={crisisOpen} onClose={() => setCrisisOpen(false)} />
    </div>
  );
}
