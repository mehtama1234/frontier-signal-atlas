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
    review_status?: string;
    claims_allowed?: boolean;
  } | null;
  deep_survey_md?: string;
  labs: Lab[];
};
type MeaningReview = {
  id: string;
  theme_id: string;
  decision: "accept" | "revise" | "reject";
  reviewer: string;
  rationale: string;
  disproof_verified: boolean;
  review_status: string;
  claims_allowed: boolean;
  created_at: string;
  review_ledger_entry?: {
    packet_id: string;
    decision: string;
    self_grade: string;
    reviewer_note: string;
    timestamp_utc: string;
    next_revisit_utc: string;
  };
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
function MeaningReviewPanel({
  themes,
  selectedId,
  onSelectId,
  onError,
}: {
  themes: Theme[];
  selectedId: string;
  onSelectId: (id: string) => void;
  onError: (msg: string) => void;
}) {
  const activeId = themes.some((t) => t.id === selectedId)
    ? selectedId
    : themes[0].id;
  const { data: fetchedDetail, error } = useData<Detail>(
    "/atlas/themes/" + encodeURIComponent(activeId),
  );
  const [detailOverride, setDetailOverride] = useState<Detail | null>(null);
  const [decision, setDecision] = useState<"accept" | "revise" | "reject">(
    "accept",
  );
  const [reviewer, setReviewer] = useState("");
  const [rationale, setRationale] = useState("");
  const [disproofVerified, setDisproofVerified] = useState(false);
  const [busy, setBusy] = useState(false);
  const [lastReview, setLastReview] = useState<MeaningReview | null>(null);

  const detail =
    detailOverride && detailOverride.id === activeId
      ? detailOverride
      : fetchedDetail;
  const m = detail?.mml_json;
  const claimsAllowed = Boolean(m?.claims_allowed);
  const why = m?.why_ladder || {};

  return (
    <section className="panel" aria-label="Meaning Review">
      <div className="row">
        <div>
          <div className="eyebrow">Human Gate</div>
          <h2>Meaning Review</h2>
        </div>
        <div className="row">
          <span
            className="tag"
            style={{
              borderColor: claimsAllowed ? "#6ed4b2" : "#eebc72",
              color: claimsAllowed ? "#6ed4b2" : "#eebc72",
            }}
          >
            {claimsAllowed ? "Claims allowed" : "Claims blocked"}
          </span>
          {m?.review_status && (
            <span className="tag">{words(m.review_status)}</span>
          )}
        </div>
      </div>
      {error && <p className="error">{error}</p>}
      <label>
        Theme to review
        <select
          aria-label="Review theme"
          value={activeId}
          onChange={(e) => {
            onSelectId(e.target.value);
            setDetailOverride(null);
            setLastReview(null);
          }}
        >
          {themes.map((t) => (
            <option key={t.id} value={t.id}>
              {t.title} ({t.repo_id})
            </option>
          ))}
        </select>
      </label>
      <Fields
        items={[
          ["Layer 1 plain answer", m?.layer_1_plain_answer],
          [
            "Layer 2 analogy break",
            m?.familiar_situation?.what_analogy_does_not_preserve,
          ],
          ["What changed (Rung 1)", why.what_changed],
          ["Why it helps (Rung 2)", why.why_it_helps],
          ["Why that matters (Rung 3)", why.why_that_matters],
          ["Fundamental limit", why.fundamental_limit],
          ["Simple picture (Rung 4)", why.simple_picture],
          ["Disproof test (Rung 5)", why.disproof_test],
        ]}
      />
      <form
        onSubmit={async (ev) => {
          ev.preventDefault();
          setBusy(true);
          onError("");
          try {
            const saved = await request<MeaningReview>("/atlas/reviews", "POST", {
              theme_id: activeId,
              decision,
              reviewer: reviewer.trim() || "atlas-reviewer",
              rationale: rationale.trim() || `${decision} via AtlasOS`,
              disproof_verified: disproofVerified,
            });
            setLastReview(saved);
            const refreshed = await request<Detail>(
              "/atlas/themes/" + encodeURIComponent(activeId),
            );
            setDetailOverride(refreshed);
            setRationale("");
          } catch (e) {
            onError(String(e));
          } finally {
            setBusy(false);
          }
        }}
      >
        <div className="columns">
          <div>
            <label>
              Decision
              <select
                aria-label="Meaning review decision"
                value={decision}
                onChange={(e) =>
                  setDecision(e.target.value as "accept" | "revise" | "reject")
                }
              >
                <option value="accept">Accept (allow claims)</option>
                <option value="revise">Revise (needs revision)</option>
                <option value="reject">Reject (block claims)</option>
              </select>
            </label>
            <label>
              Reviewer
              <input
                aria-label="Reviewer"
                placeholder="Your name or handle"
                value={reviewer}
                onChange={(e) => setReviewer(e.target.value)}
              />
            </label>
          </div>
          <div>
            <label>
              Rationale
              <input
                aria-label="Review rationale"
                placeholder="Plain-language check & boundary note"
                value={rationale}
                onChange={(e) => setRationale(e.target.value)}
              />
            </label>
            <label>
              <input
                type="checkbox"
                checked={disproofVerified}
                onChange={(e) => setDisproofVerified(e.target.checked)}
              />{" "}
              Disproof test verified against source
            </label>
          </div>
        </div>
        <div className="row">
          <button className="primary" disabled={busy}>
            {busy ? "Recording…" : "Submit meaning review"}
          </button>
          {lastReview?.review_ledger_entry && (
            <span className="tag">
              Ledger: {lastReview.review_ledger_entry.decision} (
              {lastReview.review_ledger_entry.self_grade}) · revisit{" "}
              {lastReview.review_ledger_entry.next_revisit_utc.slice(0, 10)}
            </span>
          )}
        </div>
      </form>
    </section>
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
    [lastEval, setLastEval] = useState<EvalResult["evaluation"] | null>(null),
    [reviewThemeId, setReviewThemeId] = useState("");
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
      {tab === "themes" && theme.data && theme.data.length > 0 && (
        <MeaningReviewPanel
          themes={theme.data}
          selectedId={reviewThemeId}
          onSelectId={setReviewThemeId}
          onError={F}
        />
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
              <button
                className="card click"
                key={t.id}
                onClick={() => {
                  O(t.id);
                  setReviewThemeId(t.id);
                }}
              >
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
