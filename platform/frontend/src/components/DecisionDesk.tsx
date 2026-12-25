"use client";
import { useEffect, useRef, useState } from "react";
import { BookOpen, GitBranch, Play, Scale } from "lucide-react";
import { request, useData } from "../lib/api";
import "./decision.css";
import { CostPreview, CostReceipt, CostTable, ReviewCosts } from "./ReviewCosts";
import DecisionOutcomes from "./DecisionOutcomes";
type Policy = "baseline" | "candidate";
type Trace = {
  cpu_seconds?: number | null;
  elapsed_seconds?: number | null;
  verified_quote?: string | null;
  text: string;
  citation: string;
  route: string;
  passed: boolean;
  reasons: string[];
  charge_usd: number;
  review_minutes: number;
  attempts: number;
  total_usd: number;
};
type Row = {
  span_key?: { sufficient_line: string | null; source_lines?: Record<string, number> | null } | null;
  id: string;
  kind: string;
  question: string;
  source: string;
  passage: string;
  passage_sha256: string;
  required_terms: string[];
  baseline: Trace;
  candidate: Trace;
};
type Claim = {
  title: string;
  authors: string;
  url: string;
  claim: string;
  boundary: string;
};
type Evidence = {
  factorial_control?: {reference_model:string; reference_sufficient:number; reference_answerable:number; plan_sha256:string; results_sha256:string};
  quality_gates?: Record<string, boolean>;
  assessment?: {action:string;reason:string;case_id:string|null} | null;
  cost_scope?: string;
  dataset?: string;
  baseline_model?: string;
  cheaper_model?: string;
  claim: Claim;
  rules: string[];
  origin: string;
  scope: string;
  rate: number;
  rows: Row[];
};
type Review = {
  summary?: {human_economics?: CostReceipt};
  action: string;
  reviewer: string;
  rationale: string;
  reopen_when: string;
  max_unsupported_pct?: number | null;
  at: string;
  vetoes: string[];
  inspected_cases?: string[];
};
type Run = {
  id: string;
  created_at: string;
  evidence: Evidence;
  review: Review | null;
};
type Desk = {
  claim: Claim;
  rules: string[];
  template: unknown[];
  latest: Run | null;
  published?: { id: string; title: string } | null;
  history: {
    id: string;
    created_at: string;
    origin: string;
    scope: string;
    status: string;
  }[];
};
const url = "/decisions/extraction",
  policies: Policy[] = ["baseline", "candidate"];
const slices: Record<string, string> = {
  single_source: "Single source",
  contested: "Contested claim",
  insufficient: "Missing evidence",
};
const outcomes: Record<string, string> = {
  pilot: "Approve scoped pilot",
  hold: "Hold for evidence",
  reject: "Reject change",
};
const money = (n: number | null) => (n === null ? "—" : "$" + n.toFixed(3));
const scopeLabel = (s: string) =>
  s === "routine" ? "Single-source extraction" : "All case types";
const reference = (s: string) =>
  /^https?:\/\//i.test(s) ? (
    <a href={s} target="_blank" rel="noreferrer">
      {s} ↗
    </a>
  ) : (
    s
  );

function sourceSelection(row: Row, selection: string) {
  const line = row.span_key?.source_lines?.[selection];
  if (!line || !row.source.startsWith("https://github.com/")) return selection;
  return <a href={row.source.split("#")[0] + "#L" + line} target="_blank" rel="noreferrer">{selection} · line {line}</a>;
}

export default function DecisionDesk() {
  const deskQuery = useData<Desk>(url);
  const [desk, D] = useState<Desk>(),
    [run, R] = useState<Run | null>(null),
    [scope, S] = useState("routine"),
    [rate, F] = useState("60"),
    [origin, O] = useState("example"),
    [dataset, setDataset] = useState(""),
    [deep, setDeep] = useState(""),
    [cheap, setCheap] = useState(""),
    [input, I] = useState(""),
    [busy, B] = useState(false),
    [err, E] = useState(""),
    [owner, N] = useState(""),
    [why, W] = useState(""),
    [trigger, T] = useState(""),
    [threshold, setThreshold] = useState(""),
    [action, A] = useState("hold"),
    [veto, V] = useState<string[]>([]);
  const [costPreview, setCostPreview] = useState<CostPreview | null>(null);
  const [inspected, mark] = useState<string[]>([]);
  const [linkedRunId, setLinkedRunId] = useState<string | null>(null);
  const [routeReady, setRouteReady] = useState(false);
  const [openingLinkedRun, setOpeningLinkedRun] = useState(false);
  const selectedRunId = useRef<string | null>(null);
  useEffect(() => {
    const readRunFromLocation = () => setLinkedRunId(new URLSearchParams(window.location.search).get("run"));
    readRunFromLocation();
    setRouteReady(true);
    window.addEventListener("popstate", readRunFromLocation);
    return () => window.removeEventListener("popstate", readRunFromLocation);
  }, []);
  function select(r: Run | null, updateLocation = false) {
    selectedRunId.current = r?.id ?? null;
    setCostPreview(null);
    mark(r?.review?.inspected_cases || []);
    R(r);
    V(r?.review?.vetoes || []);
    N("");
    W("");
    T("");
    setThreshold("");
    A("hold");
    if (updateLocation) {
      const next = new URL(window.location.href);
      if (r) next.searchParams.set("run", r.id);
      else next.searchParams.delete("run");
      window.history.pushState({}, "", next.pathname + next.search + next.hash);
      setLinkedRunId(r?.id ?? null);
    }
  }
  async function load() {
    const d = await request<Desk>(url);
    D(d);
    select(d.latest, true);
    I("");
  }
  useEffect(() => {
    if (!routeReady) return;
    if (deskQuery.loading) {
      D(undefined);
      select(null);
      setOpeningLinkedRun(Boolean(linkedRunId));
      return;
    }
    if (!deskQuery.data) return;
    D(deskQuery.data);
    I("");
    if (!linkedRunId) {
      setOpeningLinkedRun(false);
      E("");
      select(deskQuery.data.latest);
      return;
    }
    if (selectedRunId.current === linkedRunId) {
      setOpeningLinkedRun(false);
      return;
    }
    let current = true;
    setOpeningLinkedRun(true);
    E("");
    select(null);
    request<Run>(url + "/runs/" + encodeURIComponent(linkedRunId))
      .then((selected) => {
        if (!current) return;
        select(selected);
        setOpeningLinkedRun(false);
      })
      .catch(() => {
        if (!current) return;
        select(null);
        setOpeningLinkedRun(false);
        E("This decision run is unavailable to the connected reviewer. Choose a run from Decision history.");
      });
    return () => { current = false; };
  }, [deskQuery.data, deskQuery.loading, linkedRunId, routeReady]);
  if (deskQuery.loading) return <section className="panel" aria-label="Decision desk loading">
    <h1>Decision desk</h1><p className="muted" role="status">Loading decision workspace…</p>
  </section>;
  if (deskQuery.error) return <section className="panel" aria-label="Decision desk unavailable">
    <h1>Decision desk</h1><div className="error request-error" role="alert">
      <span>Decision workspace unavailable: {deskQuery.error}</span>
      <button type="button" onClick={deskQuery.retry}>Retry decision workspace</button>
    </div>
  </section>;
  async function perform(fn: () => Promise<void>) {
    B(true);
    E("");
    try {
      await fn();
    } catch (e) {
      E(String(e));
    } finally {
      B(false);
    }
  }
  const e = run?.evidence,
    claim = e?.claim || desk?.claim,
    rules = e?.rules || desk?.rules,
    review = run?.review;
  const counter = e?.rows.find(row => row.id === e.assessment?.case_id);
  function score(p: Policy) {
    const rows = e?.rows || [],
      accepted = rows.filter(
        (r) => r[p].passed && !veto.includes(r.id + ":" + p),
      ),
      cost = rows.reduce((s, r) => s + r[p].total_usd, 0);
    return {
      n: accepted.length,
      cost,
      unit: accepted.length ? cost / accepted.length : null,
      count: (kind: string) => accepted.filter((r) => r.kind === kind).length,
    };
  }
  const answerable = e?.rows.filter(r => r.kind !== "insufficient") ?? [];
  const baseline = score("baseline"),
    candidate = score("candidate"),
    eligible = e?.factorial_control ? (
      !!costPreview?.receipt.lower_cost && !!e.quality_gates?.reference_valid &&
      baseline.n - baseline.count("insufficient") >= 34 && candidate.count("single_source") >= 18 &&
      candidate.count("insufficient") >= 18 && !!e.quality_gates?.routine_false_abstention
    ) :
      (!e?.rows.every(r => r.span_key) || (answerable.length > 0 && (baseline.n - baseline.count("insufficient")) / answerable.length >= 0.80)) &&
      e?.cost_scope !== "provider_fees_only" &&
      (e?.rows ?? []).every(
        (r) =>
          !r.span_key ||
          r.candidate.route !== "cheap" ||
          (r.candidate.passed && !veto.includes(r.id + ":candidate")),
      ) &&
      baseline.unit !== null &&
      candidate.unit !== null &&
      candidate.unit < baseline.unit &&
      Object.keys(slices).every(
        (k) => candidate.count(k) >= Math.max(1, baseline.count(k)),
      );
  return (
    <div className="decision">
      <div className="row">
        <span className="eyebrow">Research engineering · Decision desk</span>
        <span className="state">
          {review
            ? "Review recorded"
            : run
              ? "Awaiting review"
              : "Open decision"}
        </span>
      </div>
      <h1>Can we route routine extraction to a cheaper model?</h1>
      <p className="intro">
        Keep deep reasoning for contested evidence. Test whether the team spends
        less per accepted brief while preserving the qualifications in each
        source.
      </p>
      {openingLinkedRun && <p className="muted" role="status">Opening linked decision run…</p>}
      <div className="row" style={{ gap: "10px", flexWrap: "wrap", justifyContent: "flex-start", marginBottom: "14px" }}>
        {desk?.published && desk.published.id !== run?.id && (
          <button disabled={busy} onClick={()=>perform(async()=>{
            const opened = await request<Run>(url + "/published", "POST", {});
            await load(); select(opened, true);
          })}>Open published {desk.published.title}</button>
        )}
        <button
          disabled={busy}
          onClick={() =>
            perform(async () => {
              const opened = await request<Run>(url + "/published-v4", "POST", {});
              await load();
              select(opened, true);
            })
          }
        >
          Load Cascade v4
        </button>
      </div>
      {e?.assessment && (
        <section className="panel">
          <div className="eyebrow">Experiment recommendation</div>
          {run && <a href={"/blind?run=" + encodeURIComponent(run.id)}>Open blinded reviewer session</a>}
          <h2>{e.assessment.action === "reject" ? "Reject this routing configuration" : e.assessment.action === "hold" ? "Hold this routing configuration" : "Review a scoped pilot"}</h2>
          <p>{e.assessment.reason}</p>
          {e.factorial_control && <details><summary>Preregistered controls and evidence</summary>
            <p>Reference control · {e.factorial_control.reference_sufficient}/{e.factorial_control.reference_answerable} answerable questions · {e.factorial_control.reference_model}</p>
            <ul>{Object.entries(e.quality_gates || {}).map(([key,passed])=><li key={key}>{key.replaceAll("_"," ")} · {passed ? "Pass" : "Fail"}</li>)}</ul>
            <p>Plan verified source fingerprint · {e.factorial_control.plan_sha256}</p>
            <p>Results verified source fingerprint · {e.factorial_control.results_sha256}</p>
          </details>}
          <p>Answerable: {candidate.n - candidate.count("insufficient")}/{answerable.length} passed · Correct abstentions: {candidate.count("insufficient")}/{e.rows.length - answerable.length}</p>
          {answerable.length > 0 && answerable.every(r => r.baseline.text === "ABSENT") && <strong>Abstention collapse warning: the baseline abstained on every answerable question.</strong>}
          {counter && <details><summary>Inspect the counterexample · {counter.id}</summary>
            <p>{counter.question}</p>
            <p>Candidate selected {sourceSelection(counter, counter.candidate.text)}. The frozen answer is {sourceSelection(counter, counter.span_key?.sufficient_line ?? "ABSENT")}.</p>
            <pre>{counter.passage}</pre>
            <p>{reference(counter.source)}</p>
          </details>}
        </section>
      )}
      {err && (
        <div role="alert" className="panel error">
          {err}{" "}
          <button disabled={busy} onClick={() => perform(load)}>
            Reload decision
          </button>
        </div>
      )}
      <div className="decision-grid">
        <section className="panel source">
          <div className="eyebrow">
            <BookOpen size={15} /> Paper claim
          </div>
          <h2>{claim?.title || "FrugalGPT"}</h2>
          <p>{claim?.claim}</p>
          <p className="muted">{claim?.boundary}</p>
          {claim && (
            <a href={claim.url} target="_blank" rel="noreferrer">
              {claim.authors} ↗
            </a>
          )}
        </section>
        <section className="panel">
          <div className="eyebrow">
            <Scale size={15} /> Acceptance criteria
          </div>
          <h2>What would justify a pilot?</h2>
          <ol>
            {rules?.map((r) => (
              <li key={r}>{r}</li>
            ))}
          </ol>
        </section>
      </div>
      <section className="panel">
        <div className="eyebrow">
          <GitBranch size={15} /> Paired comparison
        </div>
        <h2>Replay the same briefs under both policies</h2>
        <p>
          The baseline uses deep reasoning for every brief. The candidate
          switches to the cheaper output for the selected scope.
        </p>
        <form
          onSubmit={(ev) => {
            ev.preventDefault();
            void perform(async () => {
              const r = await request<Run>(url + "/runs", "POST", {
                origin,
                scope,
                reviewer_hourly_usd: Number(rate),
                dataset: origin === "team" ? dataset : null,
                baseline_model: origin === "team" ? deep : null,
                cheaper_model: origin === "team" ? cheap : null,
                cases: origin === "team" ? JSON.parse(input) : null,
              });
              select(r, true);
              D(await request<Desk>(url));
            });
          }}
        >
          <div className="controls">
            <label>
              Evidence set
              <select value={origin} onChange={(ev) => O(ev.target.value)}>
                <option value="example">Worked example</option>
                <option value="team">Team traces</option>
              </select>
            </label>
            <label>
              Use cheaper extraction for
              <select value={scope} onChange={(ev) => S(ev.target.value)}>
                <option value="routine">Single-source briefs</option>
                <option value="all">All cases · stress test</option>
              </select>
            </label>
            <label>
              Reviewer cost ($/hour)
              <input
                required
                type="number"
                min="0"
                max="1000"
                step=".01"
                value={rate}
                onChange={(ev) => F(ev.target.value)}
              />
            </label>
          </div>
          {origin === "team" && (
            <div className="controls">
              <label>
                Dataset / revision
                <input
                  required
                  value={dataset}
                  onChange={(ev) => setDataset(ev.target.value)}
                />
              </label>
              <label>
                Baseline model / revision
                <input
                  required
                  value={deep}
                  onChange={(ev) => setDeep(ev.target.value)}
                />
              </label>
              <label>
                Cheaper model / revision
                <input
                  required
                  value={cheap}
                  onChange={(ev) => setCheap(ev.target.value)}
                />
              </label>
            </div>
          )}
          {origin === "team" ? (
            <label>
              Paired trace JSON{" "}
              <small>
                Supply observed outputs, total charges across all attempts and
                review minutes. Include all three slices.
              </small>
              <button
                type="button"
                onClick={() => {
                  const a = document.createElement("a");
                  const objectUrl = URL.createObjectURL(
                    new Blob([JSON.stringify(desk?.template, null, 2)], {
                      type: "application/json",
                    }),
                  );
                  a.href = objectUrl;
                  a.download = "paired-trace-example.json";
                  a.click();
                  setTimeout(() => URL.revokeObjectURL(objectUrl), 1000);
                }}
              >
                Download example format
              </button>
              <textarea
                required
                rows={7}
                value={input}
                onChange={(ev) => I(ev.target.value)}
              />
            </label>
          ) : (
            <p className="note">
              Four authored cases with illustrative outputs, charges and review
              times. This replay makes no model calls.
            </p>
          )}
          <button className="primary" disabled={busy || !desk}>
            <Play size={15} />
            {busy ? "Working…" : "Run paired comparison"}
          </button>
        </form>
      </section>
      {e && run && (
        <>
          <section className="panel">
            <div className="row">
              <span className="eyebrow">Comparison record</span>
              <span className="tag">
                {e.origin === "example"
                  ? "Worked example"
                  : "Team-supplied traces"}
              </span>
            </div>
            <h2>{scopeLabel(e.scope)}</h2>
            {e.dataset && (
              <p>
                {e.dataset} · {e.baseline_model} → {e.cheaper_model}
              </p>
            )}
            <p className="note" data-testid="decision-run-id">
              {e.cost_scope === "provider_fees_only"
                ? "Human correction cost unmeasured"
                : "Reviewer rate · $" + e.rate + "/hour"}{" "}
              · {new Date(run.created_at).toLocaleString()} ·{" "}
              {run.id.slice(0, 8)}
            </p>
            <div className="decision-grid">
              {policies.map((p) => {
                const s = score(p);
                return (
                  <div className="result" key={p}>
                    <div className="eyebrow">{p}</div>
                    <div className="big">
                      {e.cost_scope === "provider_fees_only"
                        ? e.rows
                            .reduce(
                              (sum, r) => sum + (r[p].cpu_seconds ?? 0),
                              0,
                            )
                            .toFixed(1) + " s"
                        : money(s.unit)}
                    </div>
                    <div>
                      {e.cost_scope === "provider_fees_only"
                        ? "measured server CPU"
                        : inspected.length === e.rows.length
                          ? "per accepted brief"
                          : "per provisionally accepted brief"}
                    </div>
                    <small>
                      {s.n} of {e.rows.length} passed · {money(s.cost)}{" "}
                      {e.cost_scope === "provider_fees_only"
                        ? "provider fees"
                        : "total"}
                    </small>
                  </div>
                );
              })}
            </div>
            <div className="scroll">
              <table>
                <thead>
                  <tr>
                    <th>Accepted by workload</th>
                    <th>Baseline</th>
                    <th>Candidate</th>
                  </tr>
                </thead>
                <tbody>
                  {Object.entries(slices).map(([k, v]) => (
                    <tr key={k}>
                      <td>{v}</td>
                      <td>{baseline.count(k)}</td>
                      <td>{candidate.count(k)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <h3>Inspect the evidence</h3>
            <p className="note">
              {e.rows.some((row) => row.span_key)
                ? "Compare each model selection with the frozen source line or expected abstention."
                : "The check compares citations and required wording. Inspect meaning and flag unsupported outputs before signing."}
              {e.cost_scope === "provider_fees_only" &&
                " Dollar amounts cover provider fees only. Human correction, energy and hardware costs are unmeasured."}
            </p>
            {e.rows.map((row) => (
              <details key={run.id + row.id} className="case">
                <summary>
                  {row.question}{" "}
                  <small>
                    · {row.candidate.passed ? "Checks passed" : "Check failed"}
                  </small>
                </summary>
                <p>
                  <strong>{slices[row.kind]} · Source note</strong>
                  <br />
                  {row.passage}
                </p>
                <small>{reference(row.source)}</small>
                <details>
                  <summary>Evidence pin &amp; check</summary>
                  <pre>
                    Note verified source fingerprint {row.passage_sha256}
                    {"\n"}
                    {row.span_key
                      ? "Expected selection · " +
                        (row.span_key.sufficient_line ?? "ABSENT")
                      : "Required wording · " + row.required_terms.join(", ")}
                  </pre>
                </details>
                <div className="decision-grid">
                  {policies.map((p) => {
                    const o = row[p],
                      key = row.id + ":" + p;
                    return (
                      <div className="result" key={p}>
                        <span className="eyebrow">
                          {p} · {o.route}
                        </span>
                        <p>{sourceSelection(row, o.text)}</p>
                        {o.verified_quote && (
                          <blockquote>{o.verified_quote}</blockquote>
                        )}
                        <small>
                          {row.span_key ? "Source packet" : "Citation"} ·{" "}
                          {reference(o.citation)}
                        </small>
                        {o.cpu_seconds != null && (
                          <p>
                            {o.cpu_seconds.toFixed(1)} CPU s ·{" "}
                            {o.elapsed_seconds?.toFixed(1)} elapsed s
                          </p>
                        )}
                        <p className="note">
                          {money(o.charge_usd)} across {o.attempts} attempt(s) ·{" "}
                          {e.cost_scope === "provider_fees_only"
                            ? "human review unmeasured"
                            : o.review_minutes + " review min"}
                        </p>
                        {o.passed ? (
                          <label>
                            <input
                              type="checkbox"
                              checked={veto.includes(key)}
                              disabled={!!review || busy}
                              onChange={(ev) =>
                                V(
                                  ev.target.checked
                                    ? [...veto, key]
                                    : veto.filter((a) => a !== key),
                                )
                              }
                            />
                            Reviewer flags unsupported output
                          </label>
                        ) : (
                          <p className="error">{o.reasons.join(" ")}</p>
                        )}
                      </div>
                    );
                  })}
                </div>
                <label>
                  <input
                    type="checkbox"
                    checked={inspected.includes(row.id)}
                    disabled={!!review || busy}
                    onChange={(ev) =>
                      mark(
                        ev.target.checked
                          ? [...inspected, row.id]
                          : inspected.filter((i) => i !== row.id),
                      )
                    }
                  />
                  I inspected both outputs against the source for this case.
                </label>
              </details>
            ))}
          </section>
          <section className="panel">
            <div className="eyebrow">Deployment decision</div>
            <h2>
              {review
                ? outcomes[review.action]
                : eligible
                  ? "Eligible for a scoped pilot"
                  : "Hold or reject this policy"}
            </h2>
            <p className="note">
              {e.origin === "example"
                ? "This example records a rehearsal decision. Use observed team traces for a deployment review."
                : "This record captures the team’s review. Rollout is a separate operational action."}
            </p>
            {e.factorial_control && !review && <ReviewCosts key={run.id} runId={run.id} preview={costPreview} setPreview={setCostPreview}/>}
            {review?.summary?.human_economics && <CostTable value={review.summary.human_economics}/>}
            {review ? (
              <dl>
                <dt>Signed by</dt>
                <dd>
                  {review.reviewer} · {new Date(review.at).toLocaleString()}
                </dd>
                <dt>Decision rationale</dt>
                <dd>{review.rationale}</dd>
                <dt>Review evidence</dt>
                <dd><a href={"/api/v1" + url + "/runs/" + run.id + "/review-receipt"} download="decision-receipt.json">Download signed review and evidence</a></dd>
                <dt>Reopen when</dt>
                <dd>{review.reopen_when}</dd>
              </dl>
            ) : (
              <form
                onSubmit={(ev) => {
                  ev.preventDefault();
                  void perform(async () => {
                    const r = await request<Run>(
                      url + "/runs/" + run.id + "/review",
                      "POST",
                      {
                        action,
                        reviewer: owner,
                        rationale: why,
                        reopen_when: trigger,
                        max_unsupported_pct:
                          threshold === "" ? null : Number(threshold),
                        vetoes: veto,
                        inspected_cases: inspected,
                        cost_review: costPreview?.inputs ?? null,
                      },
                    );
                    select(r, true);
                    D(await request<Desk>(url));
                  });
                }}
              >
                <div className="controls">
                  <p className="note">
                    {inspected.length} of {e.rows.length} cases inspected. Pilot
                    approval requires review of every pair.
                  </p>
                  <label>
                    Disposition
                    <select
                      value={action}
                      onChange={(ev) => A(ev.target.value)}
                    >
                      {Object.entries(outcomes).map(([k, v]) => (
                        <option
                          value={k}
                          key={k}
                          disabled={k === "pilot" && !eligible}
                        >
                          {v}
                        </option>
                      ))}
                    </select>
                  </label>
                  <label>
                    Accountable reviewer
                    <input
                      required
                      value={owner}
                      onChange={(ev) => N(ev.target.value)}
                    />
                  </label>
                </div>
                <label>
                  Why this scope and disposition?
                  <textarea
                    required
                    value={why}
                    onChange={(ev) => W(ev.target.value)}
                    rows={2}
                  />
                </label>
                <label>
                  What observation would reopen this decision?
                  <input
                    required
                    value={trigger}
                    onChange={(ev) => T(ev.target.value)}
                  />
                </label>
                <label>
                  Reopen above unsupported briefs (%) · optional
                  <input
                    type="number"
                    min="0"
                    max="100"
                    step="any"
                    value={threshold}
                    onChange={(ev) => setThreshold(ev.target.value)}
                  />
                </label>
                <button
                  className="primary"
                  disabled={
                    busy ||
                    (action === "pilot" &&
                      (!eligible || inspected.length !== e.rows.length))
                  }
                >
                  Record {e.origin === "example" ? "rehearsal" : "deployment"}{" "}
                  decision
                </button>
              </form>
            )}
          </section>
          {review && (
            <DecisionOutcomes
              key={run.id}
              id={run.id}
              production={review.action === "pilot" && e.origin === "team"}
              threshold={review.max_unsupported_pct}
              condition={review.reopen_when}
            />
          )}
        </>
      )}
      {!!desk?.history.length && (
        <section className="panel">
          <h2>Decision history</h2>
          {desk.history.map((h) => (
            <button
              className="history"
              disabled={busy}
              key={h.id}
              aria-label={`Open decision ${h.id}`}
              onClick={() =>
                perform(async () =>
                  select(await request<Run>(url + "/runs/" + h.id), true),
                )
              }
            >
              <span>
                {scopeLabel(h.scope)} ·{" "}
                {h.origin === "example" ? "Example" : "Team"}
              </span>
              <small>
                {new Date(h.created_at).toLocaleString()} · {h.status}
              </small>
            </button>
          ))}
        </section>
      )}
    </div>
  );
}
