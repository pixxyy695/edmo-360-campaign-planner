import { useState } from "react";
import { Navigate, useNavigate } from "react-router-dom";
import { errorMessage } from "../api";
import { useAuth } from "../auth";
import { Banner, Button, Field, inputClass } from "../components/ui";

const DEMOS = [
  { label: "Marketing user", email: "marketing@example.edu", password: "Marketing123!" },
  { label: "Admissions advisor", email: "advisor@example.edu", password: "Advisor123!" },
];

export default function Login() {
  const { user, loading, login } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState("marketing@example.edu");
  const [password, setPassword] = useState("Marketing123!");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  if (loading) {
    return <div className="grid min-h-screen place-items-center text-sm text-slate-500">Checking your session…</div>;
  }
  if (user) {
    return <Navigate to={user.role === "marketing" ? "/" : "/unavailable"} replace />;
  }

  async function onSubmit(event) {
    event.preventDefault();
    setBusy(true);
    setError("");
    try {
      const signedIn = await login(email, password);
      navigate(signedIn.role === "marketing" ? "/" : "/unavailable", { replace: true });
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="grid min-h-screen lg:grid-cols-2">
      <section className="hidden bg-indigo-700 px-12 py-16 text-white lg:block">
        <p className="text-sm font-medium text-indigo-200">Connected University</p>
        <h1 className="mt-3 text-4xl font-semibold tracking-tight">EDMO 360</h1>
        <p className="mt-4 max-w-md text-indigo-100">
          Turn an event brief into a selected media plan, review the drafts, and record a simulated launch.
        </p>
        <ol className="mt-10 space-y-3 text-sm text-indigo-50">
          {[
            "Write the event brief",
            "Choose 4–6 campaign recommendations",
            "Edit and approve every draft",
            "Launch only after confirmation",
          ].map((step, index) => (
            <li key={step} className="flex gap-3">
              <span className="grid h-6 w-6 place-items-center rounded-full bg-indigo-500 text-xs">{index + 1}</span>
              {step}
            </li>
          ))}
        </ol>
      </section>
      <section className="flex items-center justify-center px-4 py-12">
        <form onSubmit={onSubmit} className="w-full max-w-md rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
          <h2 className="text-xl font-semibold text-slate-900">Sign in</h2>
          <p className="mt-1 text-sm text-slate-500">Use a fictional demo account. Passwords stay on the server.</p>
          <div className="mt-5 space-y-4">
            {error ? <Banner tone="error">{error}</Banner> : null}
            <Field label="Email">
              <input className={inputClass} type="email" value={email} onChange={(event) => setEmail(event.target.value)} required />
            </Field>
            <Field label="Password">
              <input
                className={inputClass}
                type="password"
                value={password}
                onChange={(event) => setPassword(event.target.value)}
                required
              />
            </Field>
            <Button type="submit" busy={busy} className="w-full">
              Sign in
            </Button>
          </div>
          <div className="mt-5 grid gap-2 sm:grid-cols-2">
            {DEMOS.map((demo) => (
              <button
                key={demo.email}
                type="button"
                onClick={() => {
                  setEmail(demo.email);
                  setPassword(demo.password);
                }}
                className="rounded-lg border border-slate-200 px-3 py-2 text-left text-sm hover:border-indigo-300"
              >
                <span className="block font-medium text-slate-800">{demo.label}</span>
                <span className="text-xs text-slate-500">{demo.email}</span>
              </button>
            ))}
          </div>
        </form>
      </section>
    </div>
  );
}
