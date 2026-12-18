export function AdPreview({ content, channelLabel }) {
  return (
    <article className="rounded-xl border border-slate-200 bg-white p-4">
      <p className="text-xs font-semibold uppercase tracking-wide text-indigo-600">{channelLabel || "Ad"} preview</p>
      <h3 className="mt-2 text-lg font-semibold text-slate-900">{content.headline || "Untitled ad"}</h3>
      <p className="mt-2 whitespace-pre-wrap text-sm leading-6 text-slate-700">
        {content.primary_text || content.description || "No ad copy yet."}
      </p>
      {content.description && content.description !== content.primary_text ? (
        <p className="mt-2 text-sm text-slate-500">{content.description}</p>
      ) : null}
      {content.cta ? (
        <span className="mt-4 inline-flex rounded-full bg-indigo-600 px-3 py-1 text-sm font-medium text-white">{content.cta}</span>
      ) : null}
    </article>
  );
}

export function LandingPreview({ content }) {
  const event = content.event || {};
  return (
    <article className="overflow-hidden rounded-xl border border-slate-200 bg-white">
      <div className="border-b border-slate-200 bg-slate-900 px-5 py-6 text-white">
        <p className="text-xs font-semibold uppercase tracking-wide text-indigo-200">{content.subheadline}</p>
        <h3 className="mt-2 text-2xl font-semibold">{content.headline}</h3>
        <p className="mt-3 max-w-2xl text-sm leading-6 text-slate-200">{content.intro}</p>
      </div>
      <div className="space-y-4 px-5 py-5 text-sm leading-6 text-slate-700">
        {(content.paragraphs || []).map((paragraph) => (
          <p key={paragraph}>{paragraph}</p>
        ))}
        <ul className="list-disc space-y-1 pl-5">
          {(content.bullets || []).map((bullet) => (
            <li key={bullet}>{bullet}</li>
          ))}
        </ul>
        <dl className="grid gap-2 rounded-lg bg-slate-50 p-3 sm:grid-cols-2">
          <div>
            <dt className="text-xs uppercase tracking-wide text-slate-500">Date</dt>
            <dd>{event.date}</dd>
          </div>
          <div>
            <dt className="text-xs uppercase tracking-wide text-slate-500">Time</dt>
            <dd>{event.time}</dd>
          </div>
          <div>
            <dt className="text-xs uppercase tracking-wide text-slate-500">Program</dt>
            <dd>{event.program}</dd>
          </div>
          <div>
            <dt className="text-xs uppercase tracking-wide text-slate-500">Audience</dt>
            <dd>{event.audience}</dd>
          </div>
        </dl>
        <span className="inline-flex rounded-lg bg-indigo-600 px-4 py-2 text-sm font-medium text-white">
          {content.cta || "Register"}
        </span>
      </div>
    </article>
  );
}

export function FormPreview({ content }) {
  return (
    <article className="rounded-xl border border-slate-200 bg-white p-5">
      <h3 className="text-lg font-semibold text-slate-900">{content.title || "Registration form"}</h3>
      <p className="mt-2 text-sm leading-6 text-slate-600">{content.intro}</p>
      <div className="mt-4 space-y-3">
        {(content.fields || []).map((field) => (
          <div key={field.name}>
            <p className="text-sm font-medium text-slate-800">
              {field.label} {field.required ? <span className="text-rose-600">*</span> : null}
            </p>
            {field.type === "checkbox" ? (
              <label className="mt-1 flex items-start gap-2 text-sm text-slate-700">
                <input type="checkbox" disabled className="mt-1" />
                <span>{field.consent ? "Email consent" : "Checkbox"}</span>
              </label>
            ) : (
              <div className="mt-1 rounded-lg border border-dashed border-slate-300 px-3 py-2 text-sm text-slate-400">
                {field.type}
              </div>
            )}
          </div>
        ))}
      </div>
      <span className="mt-4 inline-flex rounded-lg bg-indigo-600 px-4 py-2 text-sm font-medium text-white">
        {content.submit_label || "Submit"}
      </span>
    </article>
  );
}

export function AssetPreview({ asset }) {
  if (asset.kind === "landing_page") return <LandingPreview content={asset.content} />;
  if (asset.kind === "registration_form") return <FormPreview content={asset.content} />;
  return <AdPreview content={asset.content} channelLabel={asset.channel_label} />;
}
