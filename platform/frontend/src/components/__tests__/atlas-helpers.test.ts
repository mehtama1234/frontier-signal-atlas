import { describe, expect, it } from "vitest";
import {
  ATLAS_VIEWS,
  ATLAS_VIEW_LABELS,
  CANONICAL_WATCHLIST_STATUSES,
  WATCHLIST_EVAL_STATUSES,
  buildAtlasFilterUrl,
  buildAtlasViewUrl,
  buildObservationQueryParams,
  buildProposalDownloadHref,
  curatorIdentityError,
  formatDeliveryEventHeadline,
  formatFeedbackQueueError,
  getUniqueRepositories,
  isCanonicalWatchlistStatus,
  parseAtlasLocationParams,
  partitionFeedbackQueue,
  pinnedSourceHref,
  resolveActiveThemeId,
  type FeedbackQueueItem,
  type FeedbackSourceRef,
  type Theme,
} from "../atlas/atlasHelpers";

function makeSourceRef(overrides: Partial<FeedbackSourceRef> = {}): FeedbackSourceRef {
  return {
    evidence_bundle_id: "bundle-1",
    source_id: "src-1",
    repository: "https://github.com/mehtama1234/frontier-signal-atlas",
    revision: "a".repeat(40),
    revision_kind: "git_commit",
    source_ref: "frontier-signal-atlas/analysis/trends/kv-cache.json",
    source_sha256: "b".repeat(64),
    inspection_scope: "complete_source_read",
    access_class: "public",
    ...overrides,
  };
}

function makeTheme(overrides: Partial<Theme> = {}): Theme {
  return {
    id: overrides.id ?? "theme-1",
    slug: overrides.slug ?? "kv-cache",
    repo_id: overrides.repo_id ?? "stanford-cs336",
    title: overrides.title ?? "KV Cache Bandwidth",
    fundamental_limit: overrides.fundamental_limit ?? "waiting_or_movement",
    academia_signal: "Memory bandwidth caps decode throughput.",
    industrial_lab_signal: "Paged block tables cut fragmentation.",
    industry_signal: "Batching plateaus at HBM capacity.",
    gap_diagnosis: "Compute scales faster than memory movement.",
  };
}

function makeQueueItem(id: string, reviewed: boolean): FeedbackQueueItem {
  return {
    proposal: {
      id,
      source_run_id: `run-${id}`,
      proposal_sha256: "c".repeat(64),
      created_at: "2026-12-13T10:00:00Z",
      proposal: {
        status: "pending_review",
        review_required: true,
        reviewed_by: reviewed ? "curator-1" : null,
        claims_allowed: false,
        atlas_promotion_authorized: false,
        source: { agentos_run_id: `run-${id}` },
        decision: { value: "hold", gate_status: "passed", rationale: "Needs check." },
      },
    },
    review: reviewed
      ? {
          id: `rev-${id}`,
          proposal_id: id,
          decision: "accept",
          reviewed_by: "curator-1",
          rationale: "Verified hashes.",
          proposal_sha256: "c".repeat(64),
          created_at: "2026-12-13T11:00:00Z",
          claims_allowed: false,
          atlas_promotion_authorized: false,
        }
      : null,
  };
}

describe("Atlas constants and pinnedSourceHref", () => {
  it("declares all Atlas views, labels, and watchlist statuses", () => {
    expect(ATLAS_VIEWS).toEqual(["themes", "papers", "claims", "watchlist", "feedback"]);
    for (const view of ATLAS_VIEWS) {
      expect(ATLAS_VIEW_LABELS[view].length).toBeGreaterThan(0);
    }
    expect(WATCHLIST_EVAL_STATUSES).toEqual([
      "watching",
      "confirmed",
      "falsified",
      "inconclusive",
    ]);
    expect(CANONICAL_WATCHLIST_STATUSES).toEqual(["watch", "on_track"]);
  });

  it("builds a pinned GitHub blob URL and strips duplicate repo prefix", () => {
    const href = pinnedSourceHref(makeSourceRef());
    expect(href).toBe(
      `https://github.com/mehtama1234/frontier-signal-atlas/blob/${"a".repeat(40)}/analysis/trends/kv-cache.json`,
    );

    const encoded = pinnedSourceHref(
      makeSourceRef({ source_ref: "/docs/file with space.md" }),
    );
    expect(encoded).toBe(
      `https://github.com/mehtama1234/frontier-signal-atlas/blob/${"a".repeat(40)}/docs/file%20with%20space.md`,
    );
  });

  it("rejects non-git_commit revisions, bad commit hashes, non-GitHub hosts, and path traversal", () => {
    expect(pinnedSourceHref(makeSourceRef({ revision_kind: "branch" }))).toBeNull();
    expect(pinnedSourceHref(makeSourceRef({ revision: "abc123" }))).toBeNull();
    expect(
      pinnedSourceHref(makeSourceRef({ repository: "http://github.com/org/repo" })),
    ).toBeNull();
    expect(
      pinnedSourceHref(makeSourceRef({ repository: "https://gitlab.com/org/repo" })),
    ).toBeNull();
    expect(
      pinnedSourceHref(makeSourceRef({ source_ref: "../secrets.txt" })),
    ).toBeNull();
    expect(
      pinnedSourceHref(makeSourceRef({ source_ref: "a/./b.md" })),
    ).toBeNull();
    expect(pinnedSourceHref(makeSourceRef({ repository: "not-a-url" }))).toBeNull();
  });
});

describe("Atlas curator & feedback error formatters", () => {
  it("maps 401, 403, and generic errors cleanly", () => {
    const unauthorized = Object.assign(new Error("Unauthorized"), { status: 401 });
    expect(curatorIdentityError(unauthorized)).toContain("invalid or expired");

    const forbidden = Object.assign(new Error("Forbidden"), { status: 403 });
    expect(curatorIdentityError(forbidden)).toContain("atlas_curator");

    expect(curatorIdentityError(new Error("Network timeout"))).toBe("Network timeout");
    expect(curatorIdentityError("plain failure")).toBe("plain failure");
  });

  it("maps feedback queue error strings to user-facing alerts", () => {
    expect(formatFeedbackQueueError("Required scope is missing")).toContain(
      "does not have Atlas curator review access",
    );
    expect(formatFeedbackQueueError("Bearer token required")).toContain(
      "Sign in with an Atlas curator identity",
    );
    expect(
      formatFeedbackQueueError("Curator route disabled outside explicit local or test"),
    ).toBe("Curator review is disabled in this environment.");
    expect(formatFeedbackQueueError("Unexpected 500")).toBe("Unexpected 500");
  });
});

describe("Atlas URL parsing, navigation, and query helpers", () => {
  it("parses location params with deep-link precedence for watchlist and theme", () => {
    expect(parseAtlasLocationParams("")).toEqual({
      tab: "themes",
      linkedObservationId: "",
      selectedProposalId: "",
      evalSignalId: "",
      reviewThemeId: "",
      repo: "",
      limit: "",
      q: "",
    });

    const obs = parseAtlasLocationParams("?view=papers&observation=obs-7&repo=cs336");
    expect(obs.tab).toBe("watchlist");
    expect(obs.linkedObservationId).toBe("obs-7");
    expect(obs.repo).toBe("cs336");

    const themed = parseAtlasLocationParams("?view=claims&theme=t-4&limit=information&q=cache");
    expect(themed.tab).toBe("themes");
    expect(themed.reviewThemeId).toBe("t-4");
    expect(themed.limit).toBe("information");
    expect(themed.q).toBe("cache");

    const unknown = parseAtlasLocationParams("?view=unknown_tab");
    expect(unknown.tab).toBe("themes");
  });

  it("builds view navigation and filter URLs without leaking stale params", () => {
    const start =
      "https://atlas.example/atlas?view=feedback&review=recorded&observation=o1&signal=s1&theme=t1&proposal=p1&repo=cs336";
    const themesUrl = new URL(buildAtlasViewUrl(start, "themes"));
    expect(themesUrl.searchParams.get("view")).toBeNull();
    expect(themesUrl.searchParams.get("review")).toBeNull();
    expect(themesUrl.searchParams.get("observation")).toBeNull();
    expect(themesUrl.searchParams.get("repo")).toBe("cs336");

    const feedbackUrl = new URL(buildAtlasViewUrl(start, "feedback"));
    expect(feedbackUrl.searchParams.get("view")).toBe("feedback");
    expect(feedbackUrl.searchParams.get("review")).toBe("recorded");
    expect(feedbackUrl.searchParams.get("proposal")).toBeNull();

    const filtered = new URL(buildAtlasFilterUrl("https://atlas.example/atlas?repo=a", "q", "kv"));
    expect(filtered.searchParams.get("q")).toBe("kv");
    const cleared = new URL(buildAtlasFilterUrl(filtered.toString(), "repo", ""));
    expect(cleared.searchParams.get("repo")).toBeNull();
  });

  it("builds observation query params prioritizing linkedObservationId over selectedSignalId", () => {
    expect(
      buildObservationQueryParams({
        revision: 2,
        linkedObservationId: "obs-9",
        selectedSignalId: "sig-1",
      }),
    ).toBe("refresh=2&observation_id=obs-9");

    expect(
      buildObservationQueryParams({
        revision: 0,
        selectedSignalId: "sig-1",
      }),
    ).toBe("refresh=0&signal_id=sig-1");

    expect(buildObservationQueryParams({ revision: 3 })).toBe("refresh=3");
  });

  it("builds deterministic JSON data URI for proposal downloads", () => {
    const href = buildProposalDownloadHref({ id: "prop-1", count: 2 });
    expect(href.startsWith("data:application/json;charset=utf-8,")).toBe(true);
    const decoded = JSON.parse(decodeURIComponent(href.split(",")[1]));
    expect(decoded).toEqual({ id: "prop-1", count: 2 });
  });
});

describe("Atlas collection, theme selection, and delivery formatting helpers", () => {
  it("deduplicates repositories in encounter order and resolves active theme IDs", () => {
    const themes = [
      makeTheme({ id: "t1", repo_id: "repo-a" }),
      makeTheme({ id: "t2", repo_id: "repo-b" }),
      makeTheme({ id: "t3", repo_id: "repo-a" }),
    ];
    expect(getUniqueRepositories(themes)).toEqual(["repo-a", "repo-b"]);
    expect(getUniqueRepositories(undefined)).toEqual([]);

    expect(resolveActiveThemeId(themes, "t2")).toBe("t2");
    expect(resolveActiveThemeId(themes, "missing")).toBe("t1");
    expect(resolveActiveThemeId([], "t1")).toBe("");
  });

  it("partitions feedback queue items into pending and reviewed", () => {
    const items = [
      makeQueueItem("p1", false),
      makeQueueItem("p2", true),
      makeQueueItem("p3", false),
    ];
    const { pending, reviewed } = partitionFeedbackQueue(items);
    expect(pending.map((i) => i.proposal.id)).toEqual(["p1", "p3"]);
    expect(reviewed.map((i) => i.proposal.id)).toEqual(["p2"]);
    expect(partitionFeedbackQueue(null)).toEqual({ pending: [], reviewed: [] });
  });

  it("formats delivery event headlines and checks canonical watchlist statuses", () => {
    expect(
      formatDeliveryEventHeadline({
        source: "github_signed_webhook",
        pull_request_url: null,
        ci_status: "success",
        ci_observed_at: null,
      }),
    ).toBe("GitHub CI · CI success");

    expect(
      formatDeliveryEventHeadline({
        status: "published",
        pull_request_url: null,
        ci_status: "not_observed",
        ci_observed_at: null,
      }),
    ).toBe("published · CI not observed");

    expect(
      formatDeliveryEventHeadline({
        pull_request_url: null,
        ci_status: "pending",
        ci_observed_at: null,
      }),
    ).toBe("publisher report · CI pending");

    expect(isCanonicalWatchlistStatus("watch")).toBe(true);
    expect(isCanonicalWatchlistStatus("on_track")).toBe(true);
    expect(isCanonicalWatchlistStatus("confirmed")).toBe(false);
  });
});
