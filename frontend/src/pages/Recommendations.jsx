import { useEffect, useMemo, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import api, { errorMessage, estimateRegistrations, money } from "../api";
import CampaignFrame from "../components/CampaignFrame";
import { Banner, Button, Card, inputClass } from "../components/ui";

export default function Recommendations() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [campaign, setCampaign] = useState(null);
  const [rows, setRows] = useState([]);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState("");

  async function load() {
    const response = await api.get(`/api/campaigns/${id}`);
    setCampaign(response.data);
    setRows(response.data.recommendations.map((row) => ({ ...row, budget: String(row.budget) })));
  }

  useEffect(() => {
    load()
      .catch((err) => setError(errorMessage(err)))
      .finally(() => setLoading(false));
  }, [id]);

  const totals = useMemo(() => {
    let paid = 0;
    let owned = 0;
    let registrations = 0;
    let selected = 0;
    rows.forEach((row) => {
      const budget = Number(row.budget);
      const amount = Number.isFinite(budget) ? budget : 0;
      if (!row.selected) return;
      selected += 1;
      if (row.is_paid) paid += amount;
      else owned += amount;
      registrations += estimateRegistrations(amount, row.cost_per_registration);
    });
    return { paid, owned, registrations, selected };
  }, [rows]);

  const overBudget = campaign ? totals.paid - campaign.paid_budget > 0.009 : false;
  const negative = rows.some((row) => Number(row.budget) < 0 || row.budget === "");
  const editable = campaign?.status === "recommended";

  function updateRow(rowId, patch) {
    setRows((current) => current.map((row) => (row.id === rowId ? { ...row, ...patch } : row)));
  }

  function payload() {
    return {
      recommendations: rows.map((row) => ({
        id: row.id,
        budget: Number(row.budget),
        selected: row.selected,
      })),
    };
  }

  async function generate() {
    setBusy("generate");
    setError("");
    try {
      const response = await api.post(`/api/campaigns/${id}/recommendations`);
      setCampaign(response.data);
      setRows(response.data.recommendations.map((row) => ({ ...row, budget: String(row.budget) })));
      setNotice("Recommendations are ready. Adjust budgets, then approve the plan.");
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setBusy("");
    }
  }

  async function save() {
    setBusy("save");
    setError("");
    setNotice("");
    try {
      const response = await api.put(`/api/campaigns/${id}/recommendations`, payload());
      setCampaign(response.data);
      setRows(response.data.recommendations.map((row) => ({ ...row, budget: String(row.budget) })));
      setNotice("Budgets saved.");
      return response.data;
    } catch (err) {
      setError(errorMessage(err));
      return null;
    } finally {
      setBusy("");
    }
  }

  async function approve() {
    setBusy("approve");
    setError("");
    try {
      const saved = await api.put(`/api/campaigns/${id}/recommendations`, payload());
      setCampaign(saved.data);
      const approved = await api.post(`/api/campaigns/${id}/approve-plan`);
      navigate(`/campaigns/${approved.data.id}/drafts`);
    } catch (err) {
      setError(errorMessage(err));
      setBusy("");
    }
  }

  if (loading) return <p className="text-sm text-slate-500">Loading the brief…</p>;
  if (!campaign) return <Banner tone="error">{error || "Campaign not found."}</Banner>;

  return (
    <CampaignFrame campaign={campaign}>
      <div className="space-y-4">
        {error ? <Banner tone="error">{error}</Banner> : null}
        {notice ? <Banner tone="success">{notice}</Banner> : null}
        <Banner tone="info">{campaign.assumption_note}</Banner>

        {campaign.recommendations.length === 0 ? (
          <Card>
            <h2 className="text-lg font-semibold">Generate recommendations</h2>
            <p className="mt-2 text-sm leading-6 text-slate-600">
              The planner will propose 4 to 6 channels from this brief. Paid channels split the {money(campaign.paid_budget)}{" "}
              advertising budget. Organic and email use separate planning amounts.
            </p>
            <Button className="mt-4" busy={busy === "generate"} onClick={generate}>
              Generate recommendations
            </Button>
          </Card>
        ) : (
          <>
            <div className="grid gap-3 sm:grid-cols-3">
              <Metric
                label="Selected paid spend"
                value={money(totals.paid)}
                detail={`of ${money(campaign.paid_budget)} paid budget`}
                warn={overBudget}
              />
              <Metric label="Owned-channel budgets" value={money(totals.owned)} detail="Not counted against paid media" />
              <Metric
                label="Estimated registrations"
                value={`${totals.registrations} / ${campaign.registration_goal}`}
                detail="Planning estimate versus the goal"
              />
            </div>
            {overBudget ? (
              <Banner tone="warning">
                Selected paid budgets exceed the paid advertising budget. Lower a paid budget or deselect a paid channel.
              </Banner>
            ) : null}
            <div className="grid gap-4">
              {rows.map((row) => {
                const estimate = estimateRegistrations(row.budget, row.cost_per_registration);
                return (
                  <Card key={row.id} className={row.selected ? "" : "opacity-70"}>
                    <div className="flex flex-wrap items-start justify-between gap-3">
                      <label className="flex items-start gap-3">
                        <input
                          type="checkbox"
                          className="mt-1 h-4 w-4 accent-indigo-600"
                          checked={row.selected}
                          disabled={!editable}
                          onChange={(event) => updateRow(row.id, { selected: event.target.checked })}
                        />
                        <span>
                          <span className="block text-base font-semibold text-slate-900">{row.channel_label}</span>
                          <span className="text-xs font-medium uppercase tracking-wide text-slate-500">
                            {row.is_paid ? "Paid media" : "Owned channel"} · ${row.cost_per_registration} per registration
                          </span>
                        </span>
                      </label>
                      <div className="text-right">
                        <p className="text-2xl font-semibold text-slate-900">{estimate}</p>
                        <p className="text-xs text-slate-500">estimated registrations</p>
                      </div>
                    </div>
                    <p className="mt-3 text-sm text-slate-700">{row.reason}</p>
                    <p className="mt-2 text-sm text-slate-500">Audience: {row.audience}</p>
                    <div className="mt-4 max-w-xs">
                      <label className="text-xs font-medium text-slate-600" htmlFor={`budget-${row.id}`}>
                        Budget (USD)
                      </label>
                      <input
                        id={`budget-${row.id}`}
                        className={`${inputClass} mt-1`}
                        type="number"
                        min="0"
                        step="0.01"
                        value={row.budget}
                        disabled={!editable}
                        onChange={(event) => updateRow(row.id, { budget: event.target.value })}
                      />
                      <p className="mt-1 text-xs text-slate-500">
                        floor({row.budget || 0} / {row.cost_per_registration}) = {estimate}
                      </p>
                    </div>
                  </Card>
                );
              })}
            </div>
            {editable ? (
              <div className="flex flex-wrap justify-end gap-2">
                <Button variant="secondary" busy={busy === "save"} disabled={negative || overBudget} onClick={save}>
                  Save budgets
                </Button>
                <Button busy={busy === "approve"} disabled={negative || overBudget || totals.selected === 0} onClick={approve}>
                  Approve selected plan
                </Button>
              </div>
            ) : (
              <Banner tone="success">This plan is already approved. Continue to drafts when you are ready.</Banner>
            )}
          </>
        )}
      </div>
    </CampaignFrame>
  );
}

function Metric({ label, value, detail, warn = false }) {
  return (
    <div className={`rounded-xl border bg-white p-4 shadow-sm ${warn ? "border-amber-300" : "border-slate-200"}`}>
      <p className="text-xs font-medium uppercase tracking-wide text-slate-500">{label}</p>
      <p className={`mt-1 text-xl font-semibold ${warn ? "text-amber-800" : "text-slate-900"}`}>{value}</p>
      <p className="mt-1 text-xs text-slate-500">{detail}</p>
    </div>
  );
}
