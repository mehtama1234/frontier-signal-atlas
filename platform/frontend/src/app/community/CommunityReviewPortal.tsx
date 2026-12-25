"use client";

import React, { useCallback, useEffect, useState } from "react";

export interface DisproofSubmission {
  disproof_id: string;
  topic_slug: string;
  title: string;
  claim_challenged: string;
  disproof_observation: string;
  source_url: string;
  source_sha256: string;
  submitted_by: string;
  status: string;
  created_at: string;
}

export interface ReviewQueueItem {
  item_id: string;
  item_type: string;
  topic_slug: string;
  title: string;
  fundamental_limit: string;
  disproof_test: string;
  source_repo: string;
  source_path: string;
  source_sha256: string;
  submitted_by: string;
  votes: { accept: number; revise: number; reject: number };
  total_votes: number;
  quorum_required: number;
  claims_allowed: boolean;
  review_status: string;
  recent_rationales?: { decision: string; rationale: string; created_at: string }[];
}

const DEMO_DISPROOFS: DisproofSubmission[] = [
  {
    disproof_id: "disp_demo_001",
    topic_slug: "attention-memory-movement-wall",
    title: "SRAM-resident micro-model word-by-word writing stays compute-bound at 8k context",
    claim_challenged: "Every step-by-step writer is HBM memory wire speed bound beyond 4k word pieces.",
    disproof_observation:
      "When weights and KV fit entirely inside on-chip SRAM, doubling context from 4k to 8k keeps per-step word-by-word writing wait time within 2%.",
    source_url: "https://example.org/evidence/sram-decode-boundary",
    source_sha256: "715a9984f5decbb8c64dc4384d484aad26edb825f5707fa9be5b11fe9c9e3b5c",
    submitted_by: "community_researcher_01",
    status: "queued_for_review",
    created_at: "2026-12-21T00:10:00Z",
  },
];

const DEMO_QUEUE: ReviewQueueItem[] = [
  {
    item_id: "trend:attention-memory-movement-wall",
    item_type: "trend_packet",
    topic_slug: "attention-memory-movement-wall",
    title: "Long-Context Attention & Hardware Memory-Movement Walls",
    fundamental_limit: "waiting_or_movement",
    disproof_test:
      "If doubling context length leaves per-step word-by-word writing wait time flat while arithmetic utilization stays near hardware peak, memory movement is not the limiting wall.",
    source_repo: "stanford-course-concepts-research",
    source_path: "analysis/lectures/cme295-01.md",
    source_sha256: "715a9984f5decbb8c64dc4384d484aad26edb825f5707fa9be5b11fe9c9e3b5c",
    submitted_by: "atlas_seed",
    votes: { accept: 0, revise: 0, reject: 0 },
    total_votes: 0,
    quorum_required: 2,
    claims_allowed: false,
    review_status: "draft_awaiting_meaning_review",
    recent_rationales: [],
  },
  {
    item_id: "disp_demo_001",
    item_type: "community_disproof",
    topic_slug: "attention-memory-movement-wall",
    title: "SRAM-resident micro-model word-by-word writing stays compute-bound at 8k context",
    fundamental_limit: "community_evidence_pin",
    disproof_test:
      "When weights and KV fit entirely inside on-chip SRAM, doubling context from 4k to 8k keeps per-step word-by-word writing wait time within 2%.",
    source_repo: "community",
    source_path: "https://example.org/evidence/sram-decode-boundary",
    source_sha256: "715a9984f5decbb8c64dc4384d484aad26edb825f5707fa9be5b11fe9c9e3b5c",
    submitted_by: "community_researcher_01",
    votes: { accept: 0, revise: 0, reject: 0 },
    total_votes: 0,
    quorum_required: 2,
    claims_allowed: false,
    review_status: "draft_awaiting_meaning_review",
    recent_rationales: [],
  },
];

export default function CommunityReviewPortal() {
  const [offlineMode, setOfflineMode] = useState(false);
  const [loading, setLoading] = useState(true);
  const [disproofs, setDisproofs] = useState<DisproofSubmission[]>([]);
  const [queue, setQueue] = useState<ReviewQueueItem[]>([]);
  const [topicFilter, setTopicFilter] = useState("");

  // Disproof form
  const [topicSlug, setTopicSlug] = useState("");
  const [title, setTitle] = useState("");
  const [claimChallenged, setClaimChallenged] = useState("");
  const [disproofObservation, setDisproofObservation] = useState("");
  const [sourceUrl, setSourceUrl] = useState("");
  const [sourceSha256, setSourceSha256] = useState("");
  const [submittedBy, setSubmittedBy] = useState("");

  // Blind review vote state
  const [reviewerId, setReviewerId] = useState("reviewer_1");
  const [rationales, setRationales] = useState<Record<string, string>>({});
  const [localVotedKeys, setLocalVotedKeys] = useState<Set<string>>(() => new Set());

  const [statusMessage, setStatusMessage] = useState<string | null>(null);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  const loadData = useCallback(async () => {
    setLoading(true);
    try {
      const [dispRes, queueRes] = await Promise.all([
        fetch("/api/v1/community/disproofs", { cache: "no-store" }),
        fetch("/api/v1/community/review-queue", { cache: "no-store" }),
      ]);
      if (!dispRes.ok || !queueRes.ok) {
        throw new Error("Community API unavailable");
      }
      const dispData = await dispRes.json();
      const queueData = await queueRes.json();
      setDisproofs(dispData.disproofs ?? []);
      setQueue(queueData.items ?? []);
      setOfflineMode(false);
    } catch {
      setOfflineMode(true);
      setDisproofs(DEMO_DISPROOFS);
      setQueue(DEMO_QUEUE);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadData();
  }, [loadData]);

  const handleSubmitDisproof = async (e: React.FormEvent) => {
    e.preventDefault();
    setErrorMessage(null);
    setStatusMessage(null);

    const payload = {
      topic_slug: topicSlug.trim(),
      title: title.trim(),
      claim_challenged: claimChallenged.trim(),
      disproof_observation: disproofObservation.trim(),
      source_url: sourceUrl.trim(),
      source_sha256: sourceSha256.trim(),
      submitted_by: submittedBy.trim(),
    };
    if (Object.values(payload).some((v) => !v)) {
      setErrorMessage("All disproof fields are required.");
      return;
    }

    if (offlineMode) {
      const created: DisproofSubmission = {
        disproof_id: `disp_demo_${Date.now().toString(36)}`,
        ...payload,
        status: "queued_for_review",
        created_at: new Date().toISOString(),
      };
      setDisproofs((prev) => [created, ...prev]);
      setQueue((prev) => [
        {
          item_id: created.disproof_id,
          item_type: "community_disproof",
          topic_slug: created.topic_slug,
          title: created.title,
          fundamental_limit: "community_evidence_pin",
          disproof_test: created.disproof_observation,
          source_repo: "community",
          source_path: created.source_url,
          source_sha256: created.source_sha256,
          submitted_by: created.submitted_by,
          votes: { accept: 0, revise: 0, reject: 0 },
          total_votes: 0,
          quorum_required: 2,
          claims_allowed: false,
          review_status: "draft_awaiting_meaning_review",
          recent_rationales: [],
        },
        ...prev,
      ]);
      setTopicSlug("");
      setTitle("");
      setClaimChallenged("");
      setDisproofObservation("");
      setSourceUrl("");
      setSourceSha256("");
      setSubmittedBy("");
      setStatusMessage(`Submitted disproof "${created.title}" to preview review queue.`);
      return;
    }

    try {
      const res = await fetch("/api/v1/community/disproofs", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(err.detail || `Submission failed (${res.status})`);
      }
      const created: DisproofSubmission = await res.json();
      setTopicSlug("");
      setTitle("");
      setClaimChallenged("");
      setDisproofObservation("");
      setSourceUrl("");
      setSourceSha256("");
      setSubmittedBy("");
      setStatusMessage(`Submitted disproof "${created.title}" (${created.status}).`);
      await loadData();
    } catch (err) {
      setErrorMessage(err instanceof Error ? err.message : "Failed to submit disproof.");
    }
  };

  const handleVote = async (
    itemId: string,
    decision: "accept" | "revise" | "reject"
  ) => {
    setErrorMessage(null);
    setStatusMessage(null);
    const trimmedReviewer = reviewerId.trim();
    const rationale = (rationales[itemId] || "").trim();
    if (!trimmedReviewer) {
      setErrorMessage("Enter a reviewer ID before casting a blind review vote.");
      return;
    }
    if (!rationale) {
      setErrorMessage("Provide a brief rationale before voting.");
      return;
    }

    if (offlineMode) {
      const voteKey = `${itemId}::${trimmedReviewer}`;
      if (localVotedKeys.has(voteKey)) {
        setErrorMessage(
          `Duplicate vote blocked: reviewer "${trimmedReviewer}" already voted on ${itemId}.`
        );
        return;
      }
      setLocalVotedKeys((prev) => new Set(prev).add(voteKey));
      setQueue((prev) =>
        prev.map((item) => {
          if (item.item_id !== itemId) return item;
          const nextVotes = {
            ...item.votes,
            [decision]: item.votes[decision] + 1,
          };
          const claimsAllowed =
            nextVotes.accept >= item.quorum_required && nextVotes.reject === 0;
          const reviewStatus = claimsAllowed
            ? "accepted"
            : nextVotes.reject > 0
            ? "rejected"
            : "draft_awaiting_meaning_review";
          return {
            ...item,
            votes: nextVotes,
            total_votes: nextVotes.accept + nextVotes.revise + nextVotes.reject,
            claims_allowed: claimsAllowed,
            review_status: reviewStatus,
          };
        })
      );
      setRationales((prev) => ({ ...prev, [itemId]: "" }));
      setStatusMessage(`Recorded ${decision} vote for ${itemId} in preview state.`);
      return;
    }

    try {
      const res = await fetch(
        `/api/v1/community/review-queue/${encodeURIComponent(itemId)}/vote`,
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            reviewer_id: trimmedReviewer,
            decision,
            rationale,
          }),
        }
      );
      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(err.detail || `Vote failed (${res.status})`);
      }
      const updated: ReviewQueueItem = await res.json();
      setQueue((prev) =>
        prev.map((item) => (item.item_id === itemId ? updated : item))
      );
      setRationales((prev) => ({ ...prev, [itemId]: "" }));
      setStatusMessage(
        `Recorded ${decision} vote on ${itemId} (claims_allowed=${String(
          updated.claims_allowed
        )}).`
      );
    } catch (err) {
      setErrorMessage(err instanceof Error ? err.message : "Vote failed.");
    }
  };

  const filteredDisproofs = topicFilter.trim()
    ? disproofs.filter((d) =>
        d.topic_slug.toLowerCase().includes(topicFilter.trim().toLowerCase())
      )
    : disproofs;

  return (
    <div style={{ maxWidth: 1180, margin: "0 auto", padding: "24px 20px 64px" }}>
      <header style={{ marginBottom: 24 }}>
        <p
          style={{
            fontSize: 12,
            letterSpacing: "0.08em",
            textTransform: "uppercase",
            opacity: 0.72,
            margin: "0 0 6px",
          }}
        >
          Signal-Desk Community Governance
        </p>
        <h1 style={{ fontSize: 28, fontWeight: 700, margin: 0 }}>
          Community Review Portal
        </h1>
        <p style={{ margin: "8px 0 0", opacity: 0.82, maxWidth: 700 }}>
          Submit disproof tests backed by a verified source fingerprint and participate in blind Human Review. Claims remain Draft only (awaiting human sign-off) until at least
          2 distinct reviewers accept with 0 rejects.
        </p>

        {offlineMode && (
          <div
            role="status"
            data-testid="community-offline-banner"
            style={{
              marginTop: 16,
              padding: "10px 14px",
              borderRadius: 8,
              border: "1px solid rgba(245, 158, 11, 0.45)",
              background: "rgba(245, 158, 11, 0.12)",
              fontSize: 13,
            }}
          >
            <strong>Offline / Demo Preview:</strong> Backend API (`/api/v1/community/*`)
            is not reachable locally. Submissions and votes run in local browser preview
            state.
          </div>
        )}

        {errorMessage && (
          <div
            role="alert"
            style={{
              marginTop: 12,
              padding: "10px 14px",
              borderRadius: 8,
              border: "1px solid rgba(239, 68, 68, 0.5)",
              background: "rgba(239, 68, 68, 0.12)",
              fontSize: 13,
            }}
          >
            {errorMessage}
          </div>
        )}

        {statusMessage && (
          <div
            role="status"
            style={{
              marginTop: 12,
              padding: "10px 14px",
              borderRadius: 8,
              border: "1px solid rgba(16, 185, 129, 0.45)",
              background: "rgba(16, 185, 129, 0.12)",
              fontSize: 13,
            }}
          >
            {statusMessage}
          </div>
        )}
      </header>

      <div
        style={{
          display: "grid",
          gridTemplateColumns: "repeat(auto-fit, minmax(360px, 1fr))",
          gap: 20,
          marginBottom: 28,
        }}
      >
        {/* Submit Disproof Test / Evidence Pin */}
        <section
          className="card"
          style={{
            padding: 18,
            borderRadius: 10,
            border: "1px solid var(--border, rgba(148,163,184,0.25))",
          }}
        >
          <h2 style={{ fontSize: 16, fontWeight: 700, marginTop: 0 }}>
            Submit Disproof Test / Evidence Pin
          </h2>
          <form onSubmit={handleSubmitDisproof} style={{ display: "grid", gap: 10 }}>
            <label style={{ display: "grid", gap: 4, fontSize: 13 }}>
              <span>Topic Slug</span>
              <input
                type="text"
                placeholder="e.g. attention-memory-movement-wall"
                value={topicSlug}
                onChange={(e) => setTopicSlug(e.target.value)}
                required
                style={{ padding: "8px 10px", borderRadius: 6 }}
              />
            </label>
            <label style={{ display: "grid", gap: 4, fontSize: 13 }}>
              <span>Title</span>
              <input
                type="text"
                placeholder="Concise title of disproof or boundary observation"
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                required
                style={{ padding: "8px 10px", borderRadius: 6 }}
              />
            </label>
            <label style={{ display: "grid", gap: 4, fontSize: 13 }}>
              <span>Claim Challenged</span>
              <textarea
                rows={2}
                placeholder="Which claim or assumption does this test?"
                value={claimChallenged}
                onChange={(e) => setClaimChallenged(e.target.value)}
                required
                style={{ padding: "8px 10px", borderRadius: 6 }}
              />
            </label>
            <label style={{ display: "grid", gap: 4, fontSize: 13 }}>
              <span>Disproof Observation</span>
              <textarea
                rows={3}
                placeholder="Exact observable measurement or counterexample"
                value={disproofObservation}
                onChange={(e) => setDisproofObservation(e.target.value)}
                required
                style={{ padding: "8px 10px", borderRadius: 6 }}
              />
            </label>
            <label style={{ display: "grid", gap: 4, fontSize: 13 }}>
              <span>Source URL</span>
              <input
                type="url"
                placeholder="https://example.org/benchmark-log"
                value={sourceUrl}
                onChange={(e) => setSourceUrl(e.target.value)}
                required
                style={{ padding: "8px 10px", borderRadius: 6 }}
              />
            </label>
            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 10 }}>
              <label style={{ display: "grid", gap: 4, fontSize: 13 }}>
                <span>Verified source fingerprint</span>
                <input
                  type="text"
                  placeholder="64-char verified source fingerprint"
                  value={sourceSha256}
                  onChange={(e) => setSourceSha256(e.target.value)}
                  required
                  style={{ padding: "8px 10px", borderRadius: 6, fontFamily: "monospace" }}
                />
              </label>
              <label style={{ display: "grid", gap: 4, fontSize: 13 }}>
                <span>Submitted By</span>
                <input
                  type="text"
                  placeholder="handle or researcher ID"
                  value={submittedBy}
                  onChange={(e) => setSubmittedBy(e.target.value)}
                  required
                  style={{ padding: "8px 10px", borderRadius: 6 }}
                />
              </label>
            </div>
            <button type="submit" className="btn primary" style={{ padding: "9px 14px" }}>
              Submit Disproof Pin
            </button>
          </form>
        </section>

        {/* Live Community Disproof Feed */}
        <section
          className="card"
          style={{
            padding: 18,
            borderRadius: 10,
            border: "1px solid var(--border, rgba(148,163,184,0.25))",
          }}
        >
          <div
            style={{
              display: "flex",
              justifyContent: "space-between",
              alignItems: "center",
              gap: 10,
              marginBottom: 12,
              flexWrap: "wrap",
            }}
          >
            <h2 style={{ fontSize: 16, fontWeight: 700, margin: 0 }}>
              Live Community Disproof Feed ({filteredDisproofs.length})
            </h2>
            <input
              type="search"
              aria-label="Filter disproofs by topic slug"
              placeholder="Filter by topic_slug…"
              value={topicFilter}
              onChange={(e) => setTopicFilter(e.target.value)}
              style={{ padding: "6px 10px", borderRadius: 6, fontSize: 13 }}
            />
          </div>

          {loading ? (
            <p style={{ fontSize: 13, opacity: 0.75 }}>Loading disproof feed…</p>
          ) : filteredDisproofs.length === 0 ? (
            <p style={{ fontSize: 13, opacity: 0.75 }}>
              No disproof submissions match this filter yet.
            </p>
          ) : (
            <div style={{ display: "grid", gap: 12 }}>
              {filteredDisproofs.map((d) => (
                <article
                  key={d.disproof_id}
                  style={{
                    padding: 12,
                    borderRadius: 8,
                    border: "1px solid var(--border, rgba(148,163,184,0.2))",
                  }}
                >
                  <div
                    style={{
                      display: "flex",
                      justifyContent: "space-between",
                      gap: 8,
                      fontSize: 12,
                      marginBottom: 4,
                    }}
                  >
                    <code style={{ opacity: 0.85 }}>{d.topic_slug}</code>
                    <span
                      style={{
                        fontFamily: "monospace",
                        padding: "1px 7px",
                        borderRadius: 999,
                        background: "rgba(56, 189, 248, 0.14)",
                      }}
                    >
                      {d.status}
                    </span>
                  </div>
                  <strong style={{ fontSize: 14, display: "block", marginBottom: 4 }}>
                    {d.title}
                  </strong>
                  <p style={{ fontSize: 13, margin: "0 0 6px", opacity: 0.85 }}>
                    <strong>Challenges:</strong> {d.claim_challenged}
                  </p>
                  <p style={{ fontSize: 13, margin: "0 0 6px", opacity: 0.85 }}>
                    <strong>Observation:</strong> {d.disproof_observation}
                  </p>
                  <div style={{ fontSize: 11, fontFamily: "monospace", opacity: 0.72 }}>
                    sha256: {d.source_sha256.slice(0, 16)}… · by {d.submitted_by}
                  </div>
                </article>
              ))}
            </div>
          )}
        </section>
      </div>

      {/* Interactive Blind Meaning Review Queue */}
      <section
        className="card"
        style={{
          padding: 18,
          borderRadius: 10,
          border: "1px solid var(--border, rgba(148,163,184,0.25))",
        }}
      >
        <div
          style={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            gap: 12,
            marginBottom: 16,
            flexWrap: "wrap",
          }}
        >
          <div>
            <h2 style={{ fontSize: 16, fontWeight: 700, margin: 0 }}>
              Blind Human Review Queue ({queue.length})
            </h2>
            <p style={{ fontSize: 12, opacity: 0.78, margin: "4px 0 0" }}>
              Majority agreement requires 2 distinct accepts and 0 rejects before claims are approved for sharing.
            </p>
          </div>
          <label style={{ display: "flex", alignItems: "center", gap: 8, fontSize: 13 }}>
            <span>Active Reviewer ID:</span>
            <input
              type="text"
              aria-label="Active Reviewer ID"
              value={reviewerId}
              onChange={(e) => setReviewerId(e.target.value)}
              style={{ padding: "6px 10px", borderRadius: 6, fontFamily: "monospace" }}
            />
          </label>
        </div>

        <div style={{ display: "grid", gap: 14 }}>
          {queue.map((item) => {
            const acceptCount = item.votes.accept;
            const quorumPct = Math.min(100, (acceptCount / item.quorum_required) * 100);
            return (
              <article
                key={item.item_id}
                data-testid={`review-item-${item.item_id}`}
                style={{
                  padding: 14,
                  borderRadius: 8,
                  border: "1px solid var(--border, rgba(148,163,184,0.22))",
                }}
              >
                <div
                  style={{
                    display: "flex",
                    justifyContent: "space-between",
                    alignItems: "flex-start",
                    gap: 12,
                    flexWrap: "wrap",
                    marginBottom: 8,
                  }}
                >
                  <div>
                    <div style={{ fontSize: 11, fontFamily: "monospace", opacity: 0.72 }}>
                      {item.item_type} · {item.topic_slug} · limit: {item.fundamental_limit}
                    </div>
                    <h3 style={{ fontSize: 15, fontWeight: 700, margin: "2px 0 0" }}>
                      {item.title}
                    </h3>
                  </div>
                  <div style={{ display: "flex", gap: 8, alignItems: "center" }}>
                    <span
                      style={{
                        fontSize: 11,
                        fontFamily: "monospace",
                        padding: "2px 8px",
                        borderRadius: 999,
                        background: item.claims_allowed
                          ? "rgba(16, 185, 129, 0.18)"
                          : "rgba(245, 158, 11, 0.16)",
                      }}
                    >
                      {item.claims_allowed ? "Approved for sharing" : "Draft only (awaiting human sign-off)"}
                    </span>
                    <span
                      style={{
                        fontSize: 11,
                        fontFamily: "monospace",
                        padding: "2px 8px",
                        borderRadius: 999,
                        border: "1px solid var(--border, rgba(148,163,184,0.3))",
                      }}
                    >
                      {acceptCount}/{item.quorum_required} majority agreement
                    </span>
                  </div>
                </div>

                {item.disproof_test && (
                  <p style={{ fontSize: 13, opacity: 0.85, margin: "0 0 10px" }}>
                    <strong>Disproof test:</strong> {item.disproof_test}
                  </p>
                )}

                {/* Majority agreement progress bar */}
                <div
                  role="progressbar"
                  aria-label={`Majority agreement progress for ${item.title}`}
                  aria-valuenow={acceptCount}
                  aria-valuemin={0}
                  aria-valuemax={item.quorum_required}
                  style={{
                    height: 8,
                    borderRadius: 999,
                    background: "rgba(148,163,184,0.2)",
                    overflow: "hidden",
                    marginBottom: 10,
                  }}
                >
                  <div
                    style={{
                      width: `${quorumPct}%`,
                      height: "100%",
                      background: item.claims_allowed ? "#10b981" : "#38bdf8",
                    }}
                  />
                </div>

                <div
                  style={{
                    fontSize: 12,
                    fontFamily: "monospace",
                    opacity: 0.78,
                    marginBottom: 10,
                  }}
                >
                  Votes — Accept: {item.votes.accept} · Revise: {item.votes.revise} ·
                  Reject: {item.votes.reject}
                </div>

                <div
                  style={{
                    display: "grid",
                    gridTemplateColumns: "1fr auto",
                    gap: 10,
                    alignItems: "center",
                  }}
                >
                  <input
                    type="text"
                    aria-label={`Rationale for ${item.title}`}
                    placeholder="Enter blind review rationale (required)…"
                    value={rationales[item.item_id] ?? ""}
                    onChange={(e) =>
                      setRationales((prev) => ({
                        ...prev,
                        [item.item_id]: e.target.value,
                      }))
                    }
                    style={{ padding: "7px 10px", borderRadius: 6, fontSize: 13 }}
                  />
                  <div style={{ display: "flex", gap: 6 }}>
                    <button
                      type="button"
                      className="btn"
                      onClick={() => handleVote(item.item_id, "accept")}
                    >
                      Accept
                    </button>
                    <button
                      type="button"
                      className="btn"
                      onClick={() => handleVote(item.item_id, "revise")}
                    >
                      Revise
                    </button>
                    <button
                      type="button"
                      className="btn"
                      onClick={() => handleVote(item.item_id, "reject")}
                    >
                      Reject
                    </button>
                  </div>
                </div>
              </article>
            );
          })}
        </div>
      </section>
    </div>
  );
}
