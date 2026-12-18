import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import api, { errorMessage, money, STATUS_LABELS } from "../api";
import { Banner, Button, StatusBadge } from "../components/ui";

function continuePath(campaign) {
  if (campaign.status === "launched") return `/campaigns/${campaign.id}/results`;
  if (campaign.status === "drafts_ready") return `/campaigns/${campaign.id}/review`;
  if (campaign.status === "plan_approved") return `/campaigns/${campaign.id}/drafts`;
  return `/campaigns/${campaign.id}/recommendations`;
}

export default function Dashboard() {
  const [campaigns, setCampaigns] = useState([]);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .get("/api/campaigns")
      .then((response) => setCampaigns(response.data))
      .catch((err) => setError(errorMessage(err)))
      .finally(() => setLoading(false));
  }, []);

  return (
    <div>
      <div className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight">Campaigns</h1>
          <p className="mt-1 text-sm text-slate-600">Event plans for Connected University. Launch stays simulated.</p>
        </div>
        <Link to="/brief">
          <Button>New event brief</Button>
        </Link>
      </div>
      {error ? (
        <div className="mt-4">
          <Banner tone="error">{error}</Banner>
        </div>
      ) : null}
      {loading ? <p className="mt-8 text-sm text-slate-500">Loading campaigns…</p> : null}
      {!loading && campaigns.length === 0 ? (
        <div className="mt-8 rounded-xl border border-dashed border-slate-300 bg-white p-8 text-center">
          <p className="font-medium text-slate-800">No campaigns yet</p>
          <p className="mt-1 text-sm text-slate-500">Start with an event brief. Recommendations are generated from that brief.</p>
        </div>
      ) : null}
      <div className="mt-6 overflow-x-auto rounded-xl border border-slate-200 bg-white shadow-sm">
        {campaigns.length > 0 ? (
          <table className="min-w-full text-left text-sm">
            <thead className="bg-slate-50 text-xs uppercase tracking-wide text-slate-500">
              <tr>
                <th className="px-4 py-3 font-medium">Event</th>
                <th className="px-4 py-3 font-medium">Status</th>
                <th className="px-4 py-3 font-medium">Goal</th>
                <th className="px-4 py-3 font-medium">Paid budget</th>
                <th className="px-4 py-3 font-medium"></th>
              </tr>
            </thead>
            <tbody>
              {campaigns.map((campaign) => (
                <tr key={campaign.id} className="border-t border-slate-100">
                  <td className="px-4 py-3">
                    <p className="font-medium text-slate-900">{campaign.title}</p>
                    <p className="text-xs text-slate-500">
                      {campaign.program} · {campaign.event_date}
                    </p>
                  </td>
                  <td className="px-4 py-3">
                    <StatusBadge status={campaign.status} />
                    <span className="sr-only">{STATUS_LABELS[campaign.status]}</span>
                  </td>
                  <td className="px-4 py-3 text-slate-700">
                    {campaign.estimated_registrations} / {campaign.registration_goal}
                  </td>
                  <td className="px-4 py-3 text-slate-700">{money(campaign.paid_budget)}</td>
                  <td className="px-4 py-3 text-right">
                    <Link className="font-medium text-indigo-700 hover:text-indigo-800" to={continuePath(campaign)}>
                      Continue
                    </Link>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        ) : null}
      </div>
    </div>
  );
}
