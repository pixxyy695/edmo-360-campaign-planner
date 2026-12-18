import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import api, { errorMessage } from "../api";
import CampaignFrame from "../components/CampaignFrame";
import { Banner, Button, Card, StatusBadge } from "../components/ui";

function excerpt(asset) {
  const content = asset.content || {};
  return content.headline || content.intro || content.title || asset.title;
}

export default function Drafts() {
  const { id } = useParams();
  const [campaign, setCampaign] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);

  async function load() {
    const response = await api.get(`/api/campaigns/${id}`);
    setCampaign(response.data);
  }

  useEffect(() => {
    load()
      .catch((err) => setError(errorMessage(err)))
      .finally(() => setLoading(false));
  }, [id]);

  async function generate() {
    setBusy(true);
    setError("");
    try {
      const response = await api.post(`/api/campaigns/${id}/assets/generate`);
      setCampaign(response.data);
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setBusy(false);
    }
  }

  if (loading) return <p className="text-sm text-slate-500">Loading drafts…</p>;
  if (!campaign) return <Banner tone="error">{error || "Campaign not found."}</Banner>;

  const assets = campaign.assets || [];

  return (
    <CampaignFrame campaign={campaign}>
      <div className="space-y-4">
        {error ? <Banner tone="error">{error}</Banner> : null}
        {assets.length === 0 ? (
          <Card>
            <h2 className="text-lg font-semibold">Generate marketing drafts</h2>
            <p className="mt-2 text-sm leading-6 text-slate-600">
              One ad is created for each selected channel, plus a landing page and a registration form with an email-consent field.
              Copy comes from the offline template generator unless an LLM key is configured on the server.
            </p>
            <Button className="mt-4" busy={busy} onClick={generate} disabled={campaign.status === "draft" || campaign.status === "recommended"}>
              Generate drafts
            </Button>
          </Card>
        ) : (
          <div className="grid gap-4">
            {assets.map((asset) => (
              <Card key={asset.id} className="flex flex-wrap items-center justify-between gap-3">
                <div>
                  <div className="flex items-center gap-2">
                    <h2 className="font-semibold text-slate-900">{asset.title}</h2>
                    <StatusBadge status={asset.status} />
                  </div>
                  <p className="mt-1 text-sm text-slate-500">
                    {asset.kind === "ad" ? asset.channel_label : asset.kind.replaceAll("_", " ")} · variation {asset.variation}
                  </p>
                  <p className="mt-2 max-w-2xl text-sm text-slate-700">{excerpt(asset)}</p>
                </div>
                <Link
                  to={`/campaigns/${campaign.id}/assets/${asset.id}`}
                  className="rounded-lg bg-indigo-600 px-3.5 py-2 text-sm font-medium text-white hover:bg-indigo-700"
                >
                  Edit draft
                </Link>
              </Card>
            ))}
            <div className="flex justify-end">
              <Link to={`/campaigns/${campaign.id}/review`} className="text-sm font-medium text-indigo-700">
                Go to validation and approval
              </Link>
            </div>
          </div>
        )}
      </div>
    </CampaignFrame>
  );
}
