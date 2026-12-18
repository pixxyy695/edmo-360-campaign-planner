import { NavLink } from "react-router-dom";
import { money } from "../api";
import { StatusBadge } from "./ui";

const steps = [
  { key: "plan", label: "Plan", path: "recommendations", ready: () => true },
  { key: "drafts", label: "Drafts", path: "drafts", ready: (status) => ["plan_approved", "drafts_ready", "launched"].includes(status) },
  { key: "review", label: "Review", path: "review", ready: (status) => ["drafts_ready", "launched"].includes(status) },
  { key: "launch", label: "Launch", path: "launch", ready: (status) => ["drafts_ready", "launched"].includes(status) },
];

export default function CampaignFrame({ campaign, children }) {
  return (
    <div>
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <p className="text-sm text-slate-500">
            {campaign.program} · {campaign.event_type}
          </p>
          <h1 className="mt-1 text-2xl font-semibold tracking-tight text-slate-900">{campaign.title}</h1>
          <p className="mt-1 text-sm text-slate-600">
            {campaign.event_date} at {campaign.event_time} · Goal {campaign.registration_goal} registrations · Paid budget{" "}
            {money(campaign.paid_budget)}
          </p>
        </div>
        <StatusBadge status={campaign.status} />
      </div>
      <nav className="mt-5 flex flex-wrap gap-2">
        {steps.map((step) => {
          const enabled = step.ready(campaign.status);
          if (!enabled) {
            return (
              <span
                key={step.key}
                className="cursor-not-allowed rounded-full border border-slate-200 bg-slate-100 px-3 py-1.5 text-sm text-slate-400"
              >
                {step.label}
              </span>
            );
          }
          return (
            <NavLink
              key={step.key}
              to={`/campaigns/${campaign.id}/${step.path}`}
              className={({ isActive }) =>
                isActive
                  ? "rounded-full border border-indigo-700 bg-indigo-700 px-3 py-1.5 text-sm font-medium text-white"
                  : "rounded-full border border-slate-200 bg-white px-3 py-1.5 text-sm font-medium text-slate-700 hover:border-indigo-300 hover:text-indigo-800"
              }
            >
              {step.label}
            </NavLink>
          );
        })}
        {campaign.status === "launched" ? (
          <NavLink
            to={`/campaigns/${campaign.id}/results`}
            className={({ isActive }) =>
              `rounded-full border px-3 py-1.5 text-sm font-medium ${
                isActive ? "border-indigo-600 bg-indigo-600 text-white" : "border-slate-200 bg-white text-slate-700"
              }`
            }
          >
            Results
          </NavLink>
        ) : null}
      </nav>
      <div className="mt-6">{children}</div>
    </div>
  );
}
