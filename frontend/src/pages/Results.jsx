import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import api, { errorMessage } from "../api";
import CampaignFrame from "../components/CampaignFrame";
import { Banner, Card } from "../components/ui";

export default function Results() {
  const { id } = useParams();
  const [campaign, setCampaign] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    api
      .get(`/api/campaigns/${id}`)
      .then((response) => setCampaign(response.data))
      .catch((err) => setError(errorMessage(err)));
  }, [id]);

  if (!campaign && !error) return <p className="text-sm text-slate-500">Loading launch results…</p>;
  if (!campaign) return <Banner tone="error">{error}</Banner>;
  if (campaign.status !== "launched") {
    return (
      <CampaignFrame campaign={campaign}>
        <Banner tone="warning">
          This campaign has not launched.{" "}
          <Link className="font-medium underline" to={`/campaigns/${campaign.id}/launch`}>
            Go to launch confirmation
          </Link>
        </Banner>
      </CampaignFrame>
    );
  }

  const summary = campaign.launch_summary || { items: [], note: "" };

  return (
    <CampaignFrame campaign={campaign}>
      <div className="space-y-4">
        <Banner tone="success">{summary.note}</Banner>
        <Card>
          <h2 className="text-lg font-semibold">What went live</h2>
          <p className="mt-1 text-sm text-slate-500">
            Recorded {campaign.launched_at ? new Date(campaign.launched_at).toLocaleString() : "just now"} by {summary.launched_by}.
          </p>
          <ul className="mt-4 divide-y divide-slate-100">
            {(summary.items || []).map((item) => (
              <li key={item.asset_id} className="py-3">
                <p className="font-medium text-slate-900">{item.title}</p>
                <p className="text-sm text-slate-500">
                  {(item.channel || item.kind || "").toString().replaceAll("_", " ")}
                  {item.headline ? ` · ${item.headline}` : ""}
                </p>
              </li>
            ))}
          </ul>
        </Card>
        <Link to="/audit" className="text-sm font-medium text-indigo-700">
          View audit history
        </Link>
      </div>
    </CampaignFrame>
  );
}
