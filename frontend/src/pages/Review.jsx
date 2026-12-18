import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import api, { errorMessage } from "../api";
import CampaignFrame from "../components/CampaignFrame";
import { Banner, Button, Card, StatusBadge } from "../components/ui";

export default function Review() {
  const { id } = useParams();
  const [campaign, setCampaign] = useState(null);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [busyId, setBusyId] = useState(null);
  const [loading, setLoading] = useState(true);

  async function load() {
    const response = await api.get(`/api/campaigns/${id}`);
    setCampaign(response.data);
  }

  useEffect(() => {
    load()
      .catch((err) => setError(errorMessage(err)))
      .finally(() => setLoading(false));
  }, [id]);

  async function approve(asset) {
    setBusyId(asset.id);
    setError("");
    setNotice("");
    try {
      await api.post(`/api/assets/${asset.id}/approve`);
      await load();
      setNotice(`${asset.title} approved.`);
    } catch (err) {
      setError(errorMessage(err));
      await load();
    } finally {
      setBusyId(null);
    }
  }

  if (loading) return <p className="text-sm text-slate-500">Loading validation…</p>;
  if (!campaign) return <Banner tone="error">{error || "Campaign not found."}</Banner>;

  const assets = campaign.assets || [];
  const approvedCount = assets.filter((asset) => asset.status === "approved").length;

  return (
    <CampaignFrame campaign={campaign}>
      <div className="space-y-4">
        <Card>
          <h2 className="text-lg font-semibold">Validation and approval</h2>
          <p className="mt-2 text-sm leading-6 text-slate-600">
            Approval is checked on the server. Google headlines must be 30 characters or fewer and descriptions 90 or fewer.
            Copy that promises guaranteed admission, outcomes, or employment is rejected. The registration form must include
            explicit email consent. {approvedCount} of {assets.length} assets are approved.
          </p>
        </Card>
        {error ? <Banner tone="error">{error}</Banner> : null}
        {notice ? <Banner tone="success">{notice}</Banner> : null}
        {assets.length === 0 ? <Banner tone="warning">Generate drafts before reviewing them.</Banner> : null}
        {assets.map((asset) => (
          <Card key={asset.id}>
            <div className="flex flex-wrap items-start justify-between gap-3">
              <div>
                <div className="flex items-center gap-2">
                  <h3 className="font-semibold text-slate-900">{asset.title}</h3>
                  <StatusBadge status={asset.status} />
                </div>
                <p className="mt-1 text-sm text-slate-500">{asset.channel_label || asset.kind.replaceAll("_", " ")}</p>
              </div>
              <div className="flex gap-2">
                <Link to={`/campaigns/${campaign.id}/assets/${asset.id}`} className="rounded-lg border border-slate-300 px-3 py-2 text-sm font-medium">
                  Edit
                </Link>
                <Button
                  busy={busyId === asset.id}
                  disabled={asset.status === "approved" || campaign.status === "launched" || asset.validation_errors.length > 0}
                  onClick={() => approve(asset)}
                >
                  {asset.status === "approved" ? "Approved" : "Approve"}
                </Button>
              </div>
            </div>
            {asset.validation_errors.length > 0 ? (
              <ul className="mt-3 list-disc space-y-1 pl-5 text-sm text-rose-700">
                {asset.validation_errors.map((item) => (
                  <li key={item}>{item}</li>
                ))}
              </ul>
            ) : (
              <p className="mt-3 text-sm text-emerald-700">No validation issues on the current content.</p>
            )}
          </Card>
        ))}
        {assets.length > 0 && approvedCount === assets.length ? (
          <div className="flex justify-end">
            <Link to={`/campaigns/${campaign.id}/launch`} className="rounded-lg bg-indigo-600 px-3.5 py-2 text-sm font-medium text-white">
              Continue to launch
            </Link>
          </div>
        ) : null}
      </div>
    </CampaignFrame>
  );
}
