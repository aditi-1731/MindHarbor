import { LogOut, Sparkles } from "lucide-react";
import { useAuth } from "../context/contexts";
import { Card } from "../components/ui/Card";
import { Button } from "../components/ui/Button";

export default function DashboardStub() {
  const { user, logout } = useAuth();

  return (
    <div className="flex min-h-screen items-center justify-center bg-[#f6f8f7] p-6 dark:bg-[#0f171a]">
      <Card className="max-w-lg text-center">
        <div className="mx-auto mb-3 flex h-12 w-12 items-center justify-center rounded-2xl bg-[#def2f1] text-[#2b7a78] dark:bg-[#193538] dark:text-[#5eead4]">
          <Sparkles className="h-6 w-6" />
        </div>
        <h1 className="text-2xl font-bold text-[#1e2d2b] dark:text-white">
          Welcome, {user?.full_name || user?.email}
        </h1>
        <p className="mt-2 text-sm text-[#5b6e6b] dark:text-[#98b0ac]">
          Your authenticated MindHarbor session is active. Full Dashboard, Companion Chat, and Wellness modules are coming in the next milestone.
        </p>
        <div className="mt-6 flex justify-center">
          <Button variant="outline" onClick={logout}>
            <LogOut className="h-4 w-4" />
            Sign Out
          </Button>
        </div>
      </Card>
    </div>
  );
}
