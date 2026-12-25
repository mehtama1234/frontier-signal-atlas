"use client";
import { useState } from "react";
import { request, useData, words } from "../../lib/api";
import { AtlasFields } from "./AtlasFeedbackQueue";
import {
  buildProposalDownloadHref,
  resolveActiveThemeId,
  type Detail,
  type MeaningReview,
  type Theme,
} from "./atlasHelpers";

export function AtlasMeaningReviewPanel({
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
  const activeId = resolveActiveThemeId(themes, selectedId);
  const {
    data: fetchedDetail,
    error,
    retry: retryDetail,
  } = useData<Detail>("/atlas/themes/" + encodeURIComponent(activeId));
  const [detailOverride, setDetailOverride] = useState<Detail | null>(null);
  const [decision, setDecision] = useState<"accept" | "revise" | "reject">("accept");
  const [reviewer, setReviewer] = useState("");
  const [rationale, setRationale] = useState("");
  const [disproofVerified, setDisproofVerified] = useState(false);
  const [busy, setBusy] = useState(false);
  const [lastReview, setLastReview] = useState<MeaningReview | null>(null);
  const [proposalBusy, setProposalBusy] = useState(false);
  const [reviewProposal, setReviewProposal] = useState<Record<string, unknown> | null>(null);
  const [proposalDownload, setProposalDownload] = useState("");

  const detail =
    detailOverride && detailOverride.id === activeId ? detailOverride : fetchedDetail;
  const m = detail?.mml_json;
  const claimsAllowed = Boolean(m?.claims_allowed);
  const why = m?.why_ladder || {};

  return (
    <section className="panel" aria-label="Human Review">
      <div className="row">
        <div>
          <div className="eyebrow">Human Gate</div>
          <h2>Human Review</h2>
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
          {m?.review_status && <span className="tag">{words(m.review_status)}</span>}
        </div>
      </div>
      {error && (
        <div className="error request-error" role="alert">
          <span>Human Review detail unavailable: {error}</span>
          <button type="button" onClick={retryDetail}>
            Retry theme detail
          </button>
        </div>
      )}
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
      <AtlasFields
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
              rationale: rationale.trim(),
              disproof_verified: disproofVerified,
            });
            setLastReview(saved);
            setReviewProposal(null);
            setProposalDownload("");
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
                aria-label="Human review decision"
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
          <button className="primary" disabled={busy || !rationale.trim()}>
            {busy ? "Recording…" : "Submit human review"}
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
      {lastReview && (
        <section aria-label="Human Review publication proposal">
          <p>
            Freeze the reviewed ledger at the current Git base and download a
            repeatable proposal. It is validated in a disposable worktree;
            publication opens a draft PR and never merges it.
          </p>
          <button
            type="button"
            disabled={proposalBusy}
            onClick={async () => {
              setProposalBusy(true);
              onError("");
              try {
                const proposal = await request<Record<string, unknown>>(
                  "/atlas/reviews/proposals",
                  "POST",
                  {},
                );
                setReviewProposal(proposal);
                setProposalDownload(buildProposalDownloadHref(proposal));
              } catch (e) {
                onError(e instanceof Error ? e.message : "Proposal creation failed");
              } finally {
                setProposalBusy(false);
              }
            }}
          >
            {proposalBusy ? "Freezing proposal…" : "Prepare reviewed ledger PR"}
          </button>
          {reviewProposal && proposalDownload && (
            <p aria-live="polite">
              Frozen proposal <code>{String(reviewProposal.id)}</code> at base{" "}
              <code>{String(reviewProposal.base_revision)}</code>.{" "}
              <a
                href={proposalDownload}
                download={`review-ledger-proposal-${String(reviewProposal.id)}.json`}
              >
                Download proposal JSON
              </a>{" "}
              validate it locally with{" "}
              <code>python3 scripts/publish_review_ledger_proposal.py proposal.json</code>.
              To open a draft PR when GitHub access is configured, add{" "}
              <code>--publish --draft</code>.
            </p>
          )}
        </section>
      )}
    </section>
  );
}

export function AtlasDetailDrawer({ id, close }: { id: string; close: () => void }) {
  const { data: t, error, retry } = useData<Detail>(
    "/atlas/themes/" + encodeURIComponent(id),
  );
  const m = t?.mml_json;
  return (
    <section role="dialog" aria-label="Theme evidence" className="drawer">
      <div className="row">
        <div className="eyebrow">Theme evidence</div>
        <button onClick={close}>Close ×</button>
      </div>
      {error && (
        <div className="error request-error" role="alert">
          <span>Theme evidence unavailable: {error}</span>
          <button type="button" onClick={retry}>
            Retry theme evidence
          </button>
        </div>
      )}
      {!t && !error && (
        <p className="muted" role="status">
          Loading theme evidence…
        </p>
      )}
      <h2>{t?.title}</h2>
      <AtlasFields
        items={[
          ["Everyday answer", m?.layer_1_plain_answer],
          ...(Object.entries(m?.why_ladder || {}) as [string, string][]),
          [
            "Analogy break point",
            m?.familiar_situation?.what_analogy_does_not_preserve,
          ],
          ["Evidence verified source fingerprint", m?.evidence?.source_sha256],
        ]}
      />
      {t?.labs.length === 0 && (
        <p className="muted">No repository lab is linked to this theme yet.</p>
      )}
      {t?.labs.map((l) => (
        <div key={l.id}>
          <h3>Verified lab metrics</h3>
          <p>
            <a
              href={`/labs?repo=${encodeURIComponent(l.repo_id)}&lab=${encodeURIComponent(l.lab_id)}#repository-lab-${encodeURIComponent(l.repo_id)}-${encodeURIComponent(l.lab_id)}`}
            >
              Open {l.topic || l.lab_id} in Repository labs →
            </a>
          </p>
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
