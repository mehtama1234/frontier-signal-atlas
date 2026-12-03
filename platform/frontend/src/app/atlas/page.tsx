"use client";
import { useState } from "react";
import { request, useData, colors, limits, words, Lab } from "../../lib/api";
type Theme = {
  id: string;
  slug: string;
  repo_id: string;
  title: string;
  fundamental_limit: string;
  academia_signal: string;
  industrial_lab_signal: string;
  industry_signal: string;
  gap_diagnosis: string;
};
type Detail = Theme & {
  mml_json: {
    layer_1_plain_answer?: string;
    why_ladder?: Record<string, string>;
    familiar_situation?: { what_analogy_does_not_preserve?: string };
    evidence?: { source_sha256?: string };
  } | null;
  deep_survey_md?: string;
  labs: Lab[];
};
type Row = Record<string, string>;
type EvalResult = Row & {
  evaluation?: {
    signal_id: string;
    previous_status: string;
    status: string;
    observed_metric: string;
    evidence: string;
    evaluated_at: string;
  };
};
function Fields({ items }: { items: [string, string | undefined][] }) {
  return (
    <dl>
      {items
        .filter(([, v]) => v)
        .map(([k, v]) => (
          <div key={k}>
            <dt>{words(k)}</dt>
            <dd>{v}</dd>
          </div>
        ))}
    </dl>
  );
}
function PaperDrawer({ id, close }: { id: string; close: () => void }) {
  const { data: t, error } = useData<Detail>(
    "/atlas/themes/" + encodeURIComponent(id),
  );
  const m = t?.mml_json;
  return (
    <section role="dialog" aria-label="Theme evidence" className="drawer">
      <div className="row">
        <div className="eyebrow">Theme evidence</div>
        <button onClick={close}>Close ×</button>
      </div>
      {error}
      <h2>{t?.title}</h2>
      <Fields
        items={[
          ["Everyday answer", m?.layer_1_plain_answer],
          ...(Object.entries(m?.why_ladder || {}) as [string, string][]),
          [
            "Analogy break point",
            m?.familiar_situation?.what_analogy_does_not_preserve,
          ],
          ["Evidence SHA-256", m?.evidence?.source_sha256],
        ]}
      />
      {t?.labs.map((l) => (
        <div key={l.id}>
          <h3>Zero-GPU lab metrics</h3>
          <pre>{JSON.stringify(l.last_metrics_json, null, 2)}</pre>
        </div>
      ))}
      {t?.deep_survey_md && (
        <details>
          <summary>Full deep survey</summary>
          <pre>{t.deep_survey_md}</pre>
        </details>
      )}
    </section>
  );
}
export default function Atlas() {
  const [tab, T] = useState("themes"),
    [repo, R] = useState(""),
    [limit, L] = useState(""),
    [q, Q] = useState(""),
    [open, O] = useState(""),
    [edited, E] = useState<Record<string, string>>({}),
    [err, F] = useState(""),
    [watchlistOverride, setWatchlistOverride] = useState<Row[] | null>(null),
    [evalSignalId, setEvalSignalId] = useState(""),
    [evalStatus, setEvalStatus] = useState<
      "watching" | "confirmed" | "falsified" | "inconclusive"
    >("watching"),
    [observedMetric, setObservedMetric] = useState(""),
    [evidence, setEvidence] = useState(""),
    [evalBusy, setEvalBusy] = useState(false),
    [lastEval, setLastEval] = useState<EvalResult["evaluation"] | null>(null);
  const all = useData<Theme[]>("/atlas/themes"),
    theme = useData<Theme[]>(
      "/atlas/themes?" + new URLSearchParams({ repo_id: repo, limit, q }),
    ),
    rows = useData<Row[]>(
      "/atlas/" +
        (tab === "themes" ? "papers" : tab) +
        (tab === "papers"
          ? "?" + new URLSearchParams({ repo_id: repo, limit })
          : ""),
    );
  const displayRows =
    tab === "watchlist" && watchlistOverride ? watchlistOverride : rows.data;
  const names = [
    "Themes & 3-lens matrix",
    "Paper findings",
    "Red-team claim audit",
    "2027 watchlist",
  ];
  return (
    <>
      <div className="eyebrow">AtlasOS</div>
      <h1>Evidence radar</h1>
      <p className="intro">
        Inspect source-pinned findings, competing explanations and falsifiable
        thresholds.
      </p>
      <div className="tabs">
        {["themes", "papers", "claims", "watchlist"].map((v, i) => (
          <button
            className={v === tab ? "sel" : ""}
            onClick={() => T(v)}
            key={v}
          >
            {names[i]}
          </button>
        ))}
      </div>
      {["themes", "papers"].includes(tab) && (
        <section className="panel">
          <div className="row">
            <select
              aria-label="Repository"
              value={repo}
              onChange={(e) => R(e.target.value)}
            >
              <option value="">All repositories</option>
              {Array.from(new Set(all.data?.map((t) => t.repo_id))).map((r) => (
                <option key={r}>{r}</option>
              ))}
            </select>
            {tab === "themes" && (
              <input
                aria-label="Search themes"
                placeholder="Find a theme…"
                value={q}
                onChange={(e) => Q(e.target.value)}
              />
            )}
          </div>
          <div className="pills">
            {limits.map((v, i) => (
              <button
                key={v}
                style={{
                  color: colors[i],
                  borderColor: limit === v ? colors[i] : undefined,
                }}
                aria-pressed={v === limit}
                onClick={() => L(v === limit ? "" : v)}
              >
                {words(v)}
              </button>
            ))}
          </div>
        </section>
      )}
      {tab === "watchlist" && (
        <section className="panel">
          <div className="row">
            <h2>Watchlist signal evaluator</h2>
            {lastEval && (
              <span className="tag">
                {lastEval.signal_id}: {words(lastEval.previous_status)} →{" "}
                {words(lastEval.status)}
              </span>
            )}
          </div>
          <form
            onSubmit={async (ev) => {
              ev.preventDefault();
              const targetId = evalSignalId || displayRows?.[0]?.id || "";
              if (!targetId) return;
              setEvalBusy(true);
              F("");
              try {
                await request<EvalResult>("/atlas/watchlist/evaluate", "POST", {
                  signal_id: targetId,
                  status: evalStatus,
                  observed_metric: observedMetric,
                  evidence,
                });
                const refreshed = await request<Row[]>("/atlas/watchlist");
                setWatchlistOverride(refreshed);
                E((old) => {
                  const next = { ...old };
                  delete next[targetId];
                  return next;
                });
                setLastEval({
                  signal_id: targetId,
                  previous_status:
                    displayRows?.find((r) => r.id === targetId)?.status || "",
                  status: evalStatus,
                  observed_metric: observedMetric,
                  evidence,
                  evaluated_at: new Date().toISOString(),
                });
                setObservedMetric("");
                setEvidence("");
              } catch (e) {
                F(String(e));
              } finally {
                setEvalBusy(false);
              }
            }}
          >
            <div className="columns">
              <div>
                <label>
                  Signal
                  <select
                    aria-label="Evaluate signal"
                    value={evalSignalId || displayRows?.[0]?.id || ""}
                    onChange={(e) => setEvalSignalId(e.target.value)}
                  >
                    {(displayRows || []).map((s) => (
                      <option key={s.id} value={s.id}>
                        {s.id} · {s.kpi || s.title || s.status}
                      </option>
                    ))}
                  </select>
                </label>
                <label>
                  Evaluation status
                  <select
                    aria-label="Evaluation status"
                    value={evalStatus}
                    onChange={(e) =>
                      setEvalStatus(
                        e.target.value as
                          | "watching"
                          | "confirmed"
                          | "falsified"
                          | "inconclusive",
                      )
                    }
                  >
                    {(
                      [
                        "watching",
                        "confirmed",
                        "falsified",
                        "inconclusive",
                      ] as const
                    ).map((st) => (
                      <option key={st} value={st}>
                        {words(st)}
                      </option>
                    ))}
                  </select>
                </label>
              </div>
              <div>
                <label>
                  Observed metric
                  <input
                    aria-label="Observed metric"
                    placeholder="e.g. 2.77 tok/step, 14.2% pass rate"
                    value={observedMetric}
                    onChange={(e) => setObservedMetric(e.target.value)}
                  />
                </label>
                <label>
                  Evidence / citation
                  <input
                    aria-label="Evidence"
                    placeholder="Source URL, run ID, or measurement note"
                    value={evidence}
                    onChange={(e) => setEvidence(e.target.value)}
                  />
                </label>
              </div>
            </div>
            <button
              className="primary"
              disabled={evalBusy || !(evalSignalId || displayRows?.[0]?.id)}
            >
              {evalBusy ? "Evaluating…" : "Evaluate signal"}
            </button>
          </form>
        </section>
      )}
      <p className="error">{err || rows.error || theme.error}</p>
      <div className="grid">
        {tab === "themes"
          ? theme.data?.map((t) => (
              <button className="card click" key={t.id} onClick={() => O(t.id)}>
                <span
                  className="eyebrow"
                  style={{ color: colors[limits.indexOf(t.fundamental_limit)] }}
                >
                  {words(t.fundamental_limit || "")}
                </span>
                <h2>{t.title}</h2>
                <Fields
                  items={[
                    ["Academia", t.academia_signal],
                    ["Industrial lab", t.industrial_lab_signal],
                    ["Production", t.industry_signal],
                    ["Gap diagnosis", t.gap_diagnosis],
                  ]}
                />
                <small>{t.repo_id}</small>
              </button>
            ))
          : displayRows?.map((r) => (
              <section className="card" key={r.id}>
                <div className="eyebrow">{r.lens || r.id}</div>
                <h2>{r.title || r.kpi || r.claim_text}</h2>
                {tab === "papers" ? (
                  <>
                    <p>{r.quantitative_finding}</p>
                    <a
                      className="tag"
                      title={r.source_sha256}
                      href={r.source_url}
                      target="_blank"
                      rel="noreferrer"
                    >
                      SHA-256 · {r.source_sha256?.slice(0, 16)} ↗
                    </a>
                  </>
                ) : tab === "claims" ? (
                  <Fields
                    items={[
                      ["Steelman", r.supporting_evidence],
                      ["Red team", r.counter_evidence],
                      ["2027 flip condition", r.flip_condition],
                    ]}
                  />
                ) : (
                  <>
                    <Fields
                      items={[
                        ["Baseline", r.baseline_dec_2026],
                        ["Bull confirmation", r.bull_confirmation_2027],
                        ["Bear disproof", r.bear_disproof_2027],
                        ["Cadence", r.cadence],
                      ]}
                    />
                    <select
                      aria-label={"Status " + r.id}
                      value={edited[r.id] || r.status}
                      onChange={async (e) => {
                        const status = e.target.value;
                        try {
                          await request("/atlas/watchlist/" + r.id, "PATCH", {
                            status,
                          });
                          E((old) => ({ ...old, [r.id]: status }));
                          F("");
                        } catch (e) {
                          F(String(e));
                        }
                      }}
                    >
                      {[
                        "watch",
                        "on_track",
                        "bull_confirmed",
                        "bear_disproved",
                        "watching",
                        "confirmed",
                        "falsified",
                        "inconclusive",
                      ].map((v) => (
                        <option key={v} value={v}>
                          {words(v)}
                        </option>
                      ))}
                    </select>
                  </>
                )}
              </section>
            ))}
      </div>
      {(tab === "themes" ? theme.data : displayRows)?.length === 0 && (
        <p className="empty">No matching records.</p>
      )}
      {open && <PaperDrawer id={open} close={() => O("")} />}
    </>
  );
}
