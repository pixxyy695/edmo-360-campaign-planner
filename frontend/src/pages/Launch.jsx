import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import api, { errorMessage } from "../api";
import CampaignFrame from "../components/CampaignFrame";
import { Banner, Button, Card, StatusBadge } from "../components/ui";

export default function Launch() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [campaign, setCampaign] = useState(null);
  const [confirmed, setConfirmed] = useState(false);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .get(`/api/campaigns/${id}`)
      .then((response) => {
        if (response.data.status === "launched") {
          navigate(`/campaigns/${id}/results`, { replace: true });
          return;
        }
        setCampaign(response.data);
      })
      .catch((err) => setError(errorMessage(err)))
      .finally(() => setLoading(false));
  }, [id, navigate]);

  async function launch() {
    setBusy(true);
    setError("");
    try {
      await api.post(`/api/campaigns/${id}/launch`, { confirmed: true });
      navigate(`/campaigns/${id}/results`);
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setBusy(false);
    }
  }

  if (loading) return <p className="text-sm text-slate-500">Checking launch requirements…</p>;
  if (!campaign) return <Banner tone="error">{error || "Campaign not found."}</Banner>;

  const assets = campaign.assets || [];
  const pending = assets.filter((asset) => asset.status !== "approved");
  const ready = assets.length > 0 && pending.length === 0;

  return (
    <CampaignFrame campaign={campaign}>
      <div className="space-y-4">
        {error ? <Banner tone="error">{error}</Banner> : null}
        <Card>
          <h2 className="text-lg font-semibold">Confirm simulated launch</h2>
          <p className="mt-2 text-sm leading-6 text-slate-600">
            Nothing is sent to Meta, LinkedIn, Google, or an email platform. The launch record lists the approved assets and
            changes the campaign status to Launched. Every asset must already be approved.
          </p>
        </Card>
        {assets.length === 0 ? <Banner tone="warning">There are no drafts to launch.</Banner> : null}
        <div className="grid gap-3">
          {assets.map((asset) => (
            <div key={asset.id} className="flex items-center justify-between rounded-xl border border-slate-200 bg-white px-4 py-3">
              <div>
                <p className="font-medium text-slate-900">{asset.title}</p>
                <p className="text-xs text-slate-500">{asset.channel_label || asset.kind.replaceAll("_", " ")}</p>
              </div>
              <StatusBadge status={asset.status} />
            </div>
          ))}
        </div>
        {pending.length > 0 ? (
          <Banner tone="warning">
            Launch is blocked until these are approved: {pending.map((asset) => asset.title).join(", ")}.{" "}
            <Link className="font-medium underline" to={`/campaigns/${campaign.id}/review`}>
              Open review
            </Link>
          </Banner>
        ) : null}
        <Card>
          <label className="flex items-start gap-3 text-sm text-slate-800">
            <input
              type="checkbox"
              className="mt-1 h-4 w-4 accent-indigo-600"
              checked={confirmed}
              onChange={(event) => setConfirmed(event.target.checked)}
              disabled={!ready}
            />
            <span>I confirm this simulated launch. I understand it does not publish live advertising.</span>
          </label>
          <Button className="mt-4" busy={busy} disabled={!ready || !confirmed} onClick={launch}>
            Launch campaign
          </Button>
        </Card>
      </div>
    </CampaignFrame>
  );
}
