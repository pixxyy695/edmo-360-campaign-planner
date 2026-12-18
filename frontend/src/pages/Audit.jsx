import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import api, { errorMessage } from "../api";
import { Banner, Card } from "../components/ui";

const ACTION_LABELS = {
  approve: "Approval",
  edit: "Edit",
  launch: "Launch",
};

function detailText(row) {
  const details = row.details || {};
  if (row.action === "launch") return "Simulated launch recorded.";
  if (details.type === "plan") return `Plan approved with ${(details.selected || []).length} channels.`;
  if (details.type === "regenerate") return `Regenerated ${details.asset_title || "an asset"} (variation ${details.variation}).`;
  if (details.type === "save") return `Edited ${details.asset_title || "an asset"}.`;
  if (details.type === "asset") return `Approved ${details.asset_title || "an asset"}.`;
  return details.asset_title || "Recorded action";
}

export default function Audit() {
  const [rows, setRows] = useState([]);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);
  const [action, setAction] = useState("all");

  useEffect(() => {
    api
      .get("/api/audit-logs")
      .then((response) => setRows(response.data))
      .catch((err) => setError(errorMessage(err)))
      .finally(() => setLoading(false));
  }, []);

  const visible = rows.filter((row) => action === "all" || row.action === action);

  return (
    <div>
      <h1 className="text-2xl font-semibold tracking-tight">Audit history</h1>
      <p className="mt-1 text-sm text-slate-600">Approvals, edits, and launches are written by the API with the acting user and time.</p>
      {error ? (
        <div className="mt-4">
          <Banner tone="error">{error}</Banner>
        </div>
      ) : null}
      <div className="mt-4 flex gap-2">
        {["all", "approve", "edit", "launch"].map((value) => (
          <button
            key={value}
            onClick={() => setAction(value)}
            className={`rounded-full px-3 py-1.5 text-sm font-medium ${
              action === value ? "bg-indigo-600 text-white" : "bg-white text-slate-700 ring-1 ring-slate-200"
            }`}
          >
            {value === "all" ? "All" : ACTION_LABELS[value]}
          </button>
        ))}
      </div>
      {loading ? <p className="mt-6 text-sm text-slate-500">Loading audit history…</p> : null}
      {!loading && visible.length === 0 ? (
        <Card className="mt-6">
          <p className="text-sm text-slate-600">No matching audit entries yet. Approve a plan or edit a draft to create one.</p>
        </Card>
      ) : null}
      <div className="mt-4 space-y-3">
        {visible.map((row) => (
          <Card key={row.id} className="py-4">
            <div className="flex flex-wrap items-start justify-between gap-3">
              <div>
                <p className="text-sm font-semibold text-slate-900">
                  {ACTION_LABELS[row.action] || row.action}
                  <span className="font-normal text-slate-500"> · {detailText(row)}</span>
                </p>
                <p className="mt-1 text-sm text-slate-600">
                  {row.user_name} ({row.user_email})
                </p>
              </div>
              <div className="text-right text-xs text-slate-500">
                <p>{new Date(row.created_at).toLocaleString()}</p>
                {row.campaign_id ? (
                  <Link className="mt-1 inline-block font-medium text-indigo-700" to={`/campaigns/${row.campaign_id}/recommendations`}>
                    {row.campaign_title}
                  </Link>
                ) : null}
              </div>
            </div>
          </Card>
        ))}
      </div>
    </div>
  );
}
