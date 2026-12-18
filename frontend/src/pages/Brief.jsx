import { useState } from "react";
import { useNavigate } from "react-router-dom";
import api, { errorMessage } from "../api";
import { Banner, Button, Card, Field, inputClass } from "../components/ui";

const EVENT_TYPES = ["Open house", "Webinar", "Information session", "Campus tour", "Application workshop", "Alumni panel"];
const PROGRAMS = ["Online MBA", "MS in Computer Science", "BS in Nursing", "Undergraduate Admissions", "MS in Data Science"];

const EMPTY = {
  event_type: "Webinar",
  program: "Online MBA",
  title: "Online MBA Admissions Webinar",
  event_date: "2026-01-14",
  event_time: "18:00",
  target_audience: "Working professionals exploring graduate business programs",
  registration_goal: "80",
  paid_budget: "4000",
};

export default function Brief() {
  const navigate = useNavigate();
  const [form, setForm] = useState(EMPTY);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  function setField(name, value) {
    setForm((current) => ({ ...current, [name]: value }));
  }

  async function onSubmit(event) {
    event.preventDefault();
    setError("");
    const goal = Number(form.registration_goal);
    const budget = Number(form.paid_budget);
    if (!form.title.trim() || !form.program.trim() || !form.target_audience.trim()) {
      setError("Event title, program, and target audience are required.");
      return;
    }
    if (!form.event_date) {
      setError("Choose an event date.");
      return;
    }
    if (!/^\d{2}:\d{2}$/.test(form.event_time)) {
      setError("Enter a valid time.");
      return;
    }
    if (!Number.isFinite(goal) || goal < 0) {
      setError("Registration goal cannot be negative.");
      return;
    }
    if (!Number.isFinite(budget) || budget < 0) {
      setError("Paid advertising budget cannot be negative.");
      return;
    }
    setBusy(true);
    try {
      const response = await api.post("/api/campaigns", {
        ...form,
        registration_goal: goal,
        paid_budget: budget,
      });
      navigate(`/campaigns/${response.data.id}/recommendations`);
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="mx-auto max-w-3xl">
      <h1 className="text-2xl font-semibold tracking-tight">Event brief</h1>
      <p className="mt-1 text-sm text-slate-600">
        This brief is saved before any recommendations are created. The sample values match a January webinar for the Online MBA.
      </p>
      <form onSubmit={onSubmit} className="mt-6">
        <Card>
          <div className="grid gap-4 sm:grid-cols-2">
            {error ? (
              <div className="sm:col-span-2">
                <Banner tone="error">{error}</Banner>
              </div>
            ) : null}
            <Field label="Event type">
              <select className={inputClass} value={form.event_type} onChange={(event) => setField("event_type", event.target.value)}>
                {EVENT_TYPES.map((type) => (
                  <option key={type}>{type}</option>
                ))}
              </select>
            </Field>
            <Field label="Program">
              <input className={inputClass} list="programs" value={form.program} onChange={(event) => setField("program", event.target.value)} required />
              <datalist id="programs">
                {PROGRAMS.map((program) => (
                  <option key={program} value={program} />
                ))}
              </datalist>
            </Field>
            <Field label="Event title" className="sm:col-span-2">
              <input className={inputClass} value={form.title} onChange={(event) => setField("title", event.target.value)} required />
            </Field>
            <Field label="Date">
              <input className={inputClass} type="date" value={form.event_date} onChange={(event) => setField("event_date", event.target.value)} required />
            </Field>
            <Field label="Time">
              <input className={inputClass} type="time" value={form.event_time} onChange={(event) => setField("event_time", event.target.value)} required />
            </Field>
            <div className="sm:col-span-2">
              <Field label="Target audience">
                <textarea
                  className={inputClass}
                  rows={3}
                  value={form.target_audience}
                  onChange={(event) => setField("target_audience", event.target.value)}
                  required
                />
              </Field>
            </div>
            <Field label="Registration goal" hint="Whole number. Zero is allowed. Negative values are rejected.">
              <input
                className={inputClass}
                type="number"
                min="0"
                step="1"
                value={form.registration_goal}
                onChange={(event) => setField("registration_goal", event.target.value)}
                required
              />
            </Field>
            <Field label="Paid advertising budget (USD)" hint="Organic and email planning amounts are separate from this cap.">
              <input
                className={inputClass}
                type="number"
                min="0"
                step="0.01"
                value={form.paid_budget}
                onChange={(event) => setField("paid_budget", event.target.value)}
                required
              />
            </Field>
          </div>
          <div className="mt-6 flex justify-end">
            <Button type="submit" busy={busy}>
              Save brief and continue
            </Button>
          </div>
        </Card>
      </form>
    </div>
  );
}
