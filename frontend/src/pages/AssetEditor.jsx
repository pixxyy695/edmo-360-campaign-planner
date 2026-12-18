import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import api, { errorMessage } from "../api";
import CampaignFrame from "../components/CampaignFrame";
import { AssetPreview } from "../components/Preview";
import { Banner, Button, Card, Field, StatusBadge, inputClass } from "../components/ui";

export default function AssetEditor() {
  const { id, assetId } = useParams();
  const [campaign, setCampaign] = useState(null);
  const [draft, setDraft] = useState(null);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [busy, setBusy] = useState("");
  const [confirmRegen, setConfirmRegen] = useState(false);

  async function load() {
    const response = await api.get(`/api/campaigns/${id}`);
    const asset = response.data.assets.find((item) => String(item.id) === String(assetId));
    setCampaign(response.data);
    setDraft(asset ? structuredClone(asset.content) : null);
    return response.data;
  }

  useEffect(() => {
    load().catch((err) => setError(errorMessage(err)));
  }, [id, assetId]);

  const asset = campaign?.assets?.find((item) => String(item.id) === String(assetId));
  const locked = campaign?.status === "launched";

  function setContent(patch) {
    setDraft((current) => ({ ...current, ...patch }));
  }

  function contentToSave() {
    if (asset.kind === "ad" && asset.channel === "google_search") {
      return { ...draft, primary_text: draft.description };
    }
    return draft;
  }

  async function save() {
    setBusy("save");
    setError("");
    setNotice("");
    try {
      await api.put(`/api/assets/${asset.id}`, { content: contentToSave() });
      await load();
      setNotice("Edits saved. Approval was cleared and the asset must be approved again.");
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setBusy("");
    }
  }

  async function regenerate() {
    setBusy("regen");
    setError("");
    setNotice("");
    try {
      await api.post(`/api/assets/${asset.id}/regenerate`);
      await load();
      setConfirmRegen(false);
      setNotice("A different template variation replaced this draft. Review it before approving.");
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setBusy("");
    }
  }

  async function approve() {
    setBusy("approve");
    setError("");
    setNotice("");
    try {
      await api.put(`/api/assets/${asset.id}`, { content: contentToSave() });
      await api.post(`/api/assets/${asset.id}/approve`);
      await load();
      setNotice("Asset approved.");
    } catch (err) {
      await load();
      setError(errorMessage(err));
    } finally {
      setBusy("");
    }
  }

  if (!campaign) return <p className="text-sm text-slate-500">{error || "Loading asset…"}</p>;
  if (!asset || !draft) {
    return (
      <CampaignFrame campaign={campaign}>
        <Banner tone="error">This asset is not part of the campaign.</Banner>
      </CampaignFrame>
    );
  }

  const previewAsset = { ...asset, content: contentToSave() };

  return (
    <CampaignFrame campaign={campaign}>
      <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
        <div>
          <div className="flex items-center gap-2">
            <h2 className="text-lg font-semibold">{asset.title}</h2>
            <StatusBadge status={asset.status} />
          </div>
          <p className="text-sm text-slate-500">Variation {asset.variation}</p>
        </div>
        <Link to={`/campaigns/${campaign.id}/review`} className="text-sm font-medium text-indigo-700">
          Back to review
        </Link>
      </div>
      <div className="space-y-4">
        {error ? <Banner tone="error">{error}</Banner> : null}
        {notice ? <Banner tone="success">{notice}</Banner> : null}
        {asset.validation_errors?.length ? (
          <Banner tone="warning">
            <p className="font-medium">Server validation</p>
            <ul className="mt-1 list-disc pl-5">
              {asset.validation_errors.map((item) => (
                <li key={item}>{item}</li>
              ))}
            </ul>
          </Banner>
        ) : null}
        <div className="grid gap-4 lg:grid-cols-2">
          <Card>
            <h3 className="text-sm font-semibold uppercase tracking-wide text-slate-500">Edit</h3>
            <div className="mt-4 space-y-4">
              {asset.kind === "ad" ? <AdFields asset={asset} draft={draft} setContent={setContent} locked={locked} /> : null}
              {asset.kind === "landing_page" ? <LandingFields draft={draft} setContent={setContent} locked={locked} /> : null}
              {asset.kind === "registration_form" ? <FormFields draft={draft} setContent={setContent} locked={locked} /> : null}
            </div>
            {locked ? (
              <p className="mt-4 text-sm text-slate-500">Launched campaigns are read-only.</p>
            ) : (
              <div className="mt-5 flex flex-wrap gap-2">
                <Button variant="secondary" busy={busy === "save"} onClick={save}>
                  Save edits
                </Button>
                <Button variant="subtle" onClick={() => setConfirmRegen(true)}>
                  Regenerate
                </Button>
                <Button busy={busy === "approve"} onClick={approve}>
                  Approve asset
                </Button>
              </div>
            )}
            {confirmRegen && !locked ? (
              <div className="mt-4 rounded-lg border border-slate-200 bg-slate-50 p-3 text-sm">
                <p>Replace this draft with a different template variation? Saved edits on this version will be cleared.</p>
                <div className="mt-3 flex gap-2">
                  <Button busy={busy === "regen"} onClick={regenerate}>
                    Replace draft
                  </Button>
                  <Button variant="secondary" onClick={() => setConfirmRegen(false)}>
                    Cancel
                  </Button>
                </div>
              </div>
            ) : null}
          </Card>
          <div>
            <AssetPreview asset={previewAsset} />
          </div>
        </div>
      </div>
    </CampaignFrame>
  );
}

function AdFields({ asset, draft, setContent, locked }) {
  const google = asset.channel === "google_search";
  return (
    <>
      <Field label={google ? "Headline" : "Headline"} hint={google ? `${(draft.headline || "").length}/30 characters` : "Shown as the ad title"}>
        <input className={inputClass} value={draft.headline || ""} disabled={locked} onChange={(event) => setContent({ headline: event.target.value })} />
        {google && (draft.headline || "").length > 30 ? <p className="mt-1 text-sm text-rose-700">Over the 30-character Google limit.</p> : null}
      </Field>
      <Field label="Description" hint={google ? `${(draft.description || "").length}/90 characters` : "Supporting line"}>
        <textarea
          className={inputClass}
          rows={3}
          value={draft.description || ""}
          disabled={locked}
          onChange={(event) => setContent({ description: event.target.value })}
        />
        {google && (draft.description || "").length > 90 ? <p className="mt-1 text-sm text-rose-700">Over the 90-character Google limit.</p> : null}
      </Field>
      {google ? null : (
        <Field label="Primary text">
          <textarea
            className={inputClass}
            rows={5}
            value={draft.primary_text || ""}
            disabled={locked}
            onChange={(event) => setContent({ primary_text: event.target.value })}
          />
        </Field>
      )}
      <Field label="Call to action">
        <input className={inputClass} value={draft.cta || ""} disabled={locked} onChange={(event) => setContent({ cta: event.target.value })} />
      </Field>
    </>
  );
}

function LandingFields({ draft, setContent, locked }) {
  return (
    <>
      <Field label="Headline">
        <input className={inputClass} value={draft.headline || ""} disabled={locked} onChange={(event) => setContent({ headline: event.target.value })} />
      </Field>
      <Field label="Subheadline">
        <input className={inputClass} value={draft.subheadline || ""} disabled={locked} onChange={(event) => setContent({ subheadline: event.target.value })} />
      </Field>
      <Field label="Intro">
        <textarea className={inputClass} rows={3} value={draft.intro || ""} disabled={locked} onChange={(event) => setContent({ intro: event.target.value })} />
      </Field>
      <Field label="Paragraphs" hint="One paragraph per line.">
        <textarea
          className={inputClass}
          rows={4}
          value={(draft.paragraphs || []).join("\n")}
          disabled={locked}
          onChange={(event) => setContent({ paragraphs: event.target.value.split("\n").filter((line) => line.trim()) })}
        />
      </Field>
      <Field label="Bullets" hint="One bullet per line.">
        <textarea
          className={inputClass}
          rows={4}
          value={(draft.bullets || []).join("\n")}
          disabled={locked}
          onChange={(event) => setContent({ bullets: event.target.value.split("\n").filter((line) => line.trim()) })}
        />
      </Field>
      <Field label="Registration call to action">
        <input className={inputClass} value={draft.cta || ""} disabled={locked} onChange={(event) => setContent({ cta: event.target.value })} />
      </Field>
    </>
  );
}

function FormFields({ draft, setContent, locked }) {
  const fields = draft.fields || [];

  function updateField(index, patch) {
    const next = fields.map((field, fieldIndex) => (fieldIndex === index ? { ...field, ...patch } : field));
    setContent({ fields: next });
  }

  function removeField(index) {
    setContent({ fields: fields.filter((_, fieldIndex) => fieldIndex !== index) });
  }

  return (
    <>
      <Field label="Form title">
        <input className={inputClass} value={draft.title || ""} disabled={locked} onChange={(event) => setContent({ title: event.target.value })} />
      </Field>
      <Field label="Intro">
        <textarea className={inputClass} rows={3} value={draft.intro || ""} disabled={locked} onChange={(event) => setContent({ intro: event.target.value })} />
      </Field>
      <div className="space-y-3">
        {fields.map((field, index) => (
          <div key={`${field.name}-${index}`} className="rounded-lg border border-slate-200 p-3">
            <div className="flex items-center justify-between gap-2">
              <p className="text-xs font-medium uppercase tracking-wide text-slate-500">
                {field.name}
                {field.name === "email_consent" ? " · required for approval" : ""}
              </p>
              {locked ? null : (
                <button type="button" className="text-xs font-medium text-rose-700" onClick={() => removeField(index)}>
                  Remove
                </button>
              )}
            </div>
            <input
              className={`${inputClass} mt-2`}
              value={field.label || ""}
              disabled={locked}
              onChange={(event) => updateField(index, { label: event.target.value })}
            />
          </div>
        ))}
      </div>
      <Field label="Submit button label">
        <input
          className={inputClass}
          value={draft.submit_label || ""}
          disabled={locked}
          onChange={(event) => setContent({ submit_label: event.target.value })}
        />
      </Field>
    </>
  );
}
