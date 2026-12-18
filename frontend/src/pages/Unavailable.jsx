import { ShieldOff } from "lucide-react";
import { useAuth } from "../auth";
import { Button } from "../components/ui";

export default function Unavailable() {
  const { user, logout } = useAuth();
  return (
    <div className="grid min-h-screen place-items-center bg-slate-50 px-4">
      <div className="w-full max-w-lg rounded-2xl border border-slate-200 bg-white p-8 text-center shadow-sm">
        <ShieldOff className="mx-auto h-8 w-8 text-indigo-600" />
        <h1 className="mt-4 text-2xl font-semibold text-slate-900">Campaign planner is unavailable</h1>
        <p className="mt-3 text-sm leading-6 text-slate-600">
          {user?.email || "This account"} is an Admissions Advisor account. Advisors cannot create briefs, approve
          assets, or launch campaigns. The API rejects those requests with HTTP 403.
        </p>
        <Button className="mt-6" variant="secondary" onClick={logout}>
          Sign out
        </Button>
      </div>
    </div>
  );
}
