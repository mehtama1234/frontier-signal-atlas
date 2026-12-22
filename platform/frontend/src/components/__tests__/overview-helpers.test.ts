import { describe, expect, it, vi } from "vitest";
import {
  buildExternalGateStatuses,
  computeLimitBarWidth,
  fetchCrossPlaneReadiness,
  formatOverviewKpiLabel,
  getOverviewKpiCount,
  normalizePlaneReadiness,
  OVERVIEW_KPI_KEYS,
  summarizeOperationsAttention,
  type OperationsAttention,
} from "../overview/overviewHelpers";

function makeOps(overrides?: Partial<OperationsAttention>): OperationsAttention {
  return {
    agent_jobs: { expired_leases: 0, failed: 0 },
    lab_worker: { status: "healthy", queue: { recovery_items: [] } },
    publication: {
      proposals_without_delivery_report: 0,
      publisher_failures: 0,
      ci_pending: 0,
      ci_failures: 0,
      event_integrity_failures: 0,
      shared_review_ledger_proposals_without_tenant_delivery_report: 0,
      shared_review_ledger_publisher_failures: 0,
      shared_review_ledger_ci_pending: 0,
      shared_review_ledger_ci_failures: 0,
      shared_review_ledger_event_integrity_failures: 0,
    },
    ...overrides,
  };
}

describe("overviewHelpers", () => {
  describe("fetchCrossPlaneReadiness", () => {
    it("returns ready for both planes when Atlas and RooflineOS respond 200", async () => {
      const mockFetch = vi.fn<typeof fetch>().mockImplementation(async (input) => {
        const url = String(input);
        if (url === "/api/v1/ready") {
          return new Response(
            JSON.stringify({ status: "ready", database: "ok" }),
            { status: 200, headers: { "Content-Type": "application/json" } },
          );
        }
        return new Response(
          JSON.stringify({
            status: "ready",
            database: "ok",
            journal_mode: "wal",
            run_count: 14,
          }),
          { status: 200, headers: { "Content-Type": "application/json" } },
        );
      });

      const result = await fetchCrossPlaneReadiness(
        "/api/v1/ready",
        "http://127.0.0.1:8090/api/v1/ready",
        mockFetch,
      );

      expect(mockFetch).toHaveBeenCalledTimes(2);
      expect(result.overallStatus).toBe("ready");
      expect(result.atlas.status).toBe("ready");
      expect(result.atlas.httpStatus).toBe(200);
      expect(result.atlas.database).toBe("ok");
      expect(result.roofline.status).toBe("ready");
      expect(result.roofline.httpStatus).toBe(200);
      expect(result.roofline.journalMode).toBe("wal");
      expect(result.roofline.runCount).toBe(14);
      expect(result.roofline.detail).toContain("journal wal");
      expect(result.roofline.detail).toContain("14 runs");
    });

    it("degrades gracefully when one plane is online and the other is offline", async () => {
      const mockFetch = vi.fn<typeof fetch>().mockImplementation(async (input) => {
        const url = String(input);
        if (url === "/api/v1/ready") {
          return new Response(
            JSON.stringify({ status: "ready", database: "ok" }),
            { status: 200, headers: { "Content-Type": "application/json" } },
          );
        }
        throw new Error("connect ECONNREFUSED 127.0.0.1:8090");
      });

      const result = await fetchCrossPlaneReadiness(
        "/api/v1/ready",
        "http://127.0.0.1:8090/api/v1/ready",
        mockFetch,
      );

      expect(result.overallStatus).toBe("degraded");
      expect(result.atlas.status).toBe("ready");
      expect(result.roofline.status).toBe("offline");
      expect(result.roofline.httpStatus).toBeNull();
      expect(result.roofline.detail).toContain("ECONNREFUSED");
    });

    it("returns offline overall when both planes are unreachable", async () => {
      const mockFetch = vi
        .fn<typeof fetch>()
        .mockRejectedValue(new Error("Network unreachable"));

      const result = await fetchCrossPlaneReadiness(
        "/api/v1/ready",
        "http://127.0.0.1:8090/api/v1/ready",
        mockFetch,
      );

      expect(result.overallStatus).toBe("offline");
      expect(result.atlas.status).toBe("offline");
      expect(result.roofline.status).toBe("offline");
      expect(result.atlas.httpStatus).toBeNull();
      expect(result.roofline.httpStatus).toBeNull();
    });

    it("returns degraded when both planes respond with HTTP 503", async () => {
      const mockFetch = vi.fn<typeof fetch>().mockImplementation(async () =>
        new Response(
          JSON.stringify({ status: "not_ready", database: "error" }),
          { status: 503, headers: { "Content-Type": "application/json" } },
        ),
      );

      const result = await fetchCrossPlaneReadiness(
        "/api/v1/ready",
        "http://127.0.0.1:8090/api/v1/ready",
        mockFetch,
      );

      expect(result.overallStatus).toBe("degraded");
      expect(result.atlas.status).toBe("degraded");
      expect(result.atlas.httpStatus).toBe(503);
      expect(result.roofline.status).toBe("degraded");
      expect(result.roofline.httpStatus).toBe(503);
    });

    it("falls back to offline when a probe times out", async () => {
      const mockFetch = vi.fn<typeof fetch>().mockImplementation(
        (_input, init) =>
          new Promise((_resolve, reject) => {
            init?.signal?.addEventListener("abort", () => {
              const abortErr = new Error("The operation was aborted");
              abortErr.name = "AbortError";
              reject(abortErr);
            });
          }),
      );

      const result = await fetchCrossPlaneReadiness(
        "/api/v1/ready",
        "http://127.0.0.1:8090/api/v1/ready",
        mockFetch,
        25,
      );

      expect(result.overallStatus).toBe("offline");
      expect(result.atlas.status).toBe("offline");
      expect(result.atlas.detail).toContain("Timed out after 25ms");
      expect(result.roofline.status).toBe("offline");
      expect(result.roofline.detail).toContain("Timed out after 25ms");
    });

    it("normalizes non-JSON 404 responses as offline", () => {
      const plane = normalizePlaneReadiness(
        "atlas",
        "/api/v1/ready",
        404,
        null,
        "2026-12-13T18:30:00Z",
      );
      expect(plane.status).toBe("offline");
      expect(plane.httpStatus).toBe(404);
      expect(plane.detail).toContain("HTTP 404");
    });
  });

  describe("buildExternalGateStatuses", () => {
    it("returns the 3 honest HOLD external gates with claims_allowed: false", () => {
      const gates = buildExternalGateStatuses();

      expect(gates).toHaveLength(3);
      expect(gates.map((g) => g.name)).toEqual([
        "External GPU Hardware",
        "Production OIDC/JWKS",
        "Independent Human Meaning Review",
      ]);

      for (const gate of gates) {
        expect(gate.status).toBe("HOLD");
        expect(gate.claims_allowed).toBe(false);
        expect(gate.summary.length).toBeGreaterThan(10);
        expect(gate.requiredEvidence.length).toBeGreaterThan(10);
      }
    });
  });

  describe("extracted overview helpers", () => {
    it("summarizes operations attention for clear, CI-pending, and review-needed snapshots", () => {
      const clear = summarizeOperationsAttention(makeOps());
      expect(clear.attentionAreas).toBe(0);
      expect(clear.statusMessage).toBe(
        "No recovery items or failed publication checks in this tenant snapshot.",
      );

      const pending = summarizeOperationsAttention(
        makeOps({
          publication: {
            ...makeOps().publication,
            ci_pending: 1,
          },
        }),
      );
      expect(pending.attentionAreas).toBe(0);
      expect(pending.ciPending).toBe(1);
      expect(pending.statusMessage).toBe(
        "No recovery or failed publication checks. 1 CI check is still in progress.",
      );

      const flagged = summarizeOperationsAttention(
        makeOps({
          agent_jobs: { expired_leases: 2, failed: 0 },
          lab_worker: { status: "degraded", queue: { recovery_items: [{}] } },
          publication: {
            ...makeOps().publication,
            publisher_failures: 1,
            shared_review_ledger_event_integrity_failures: 1,
          },
        }),
      );
      expect(flagged.agentNeedsReview).toBe(true);
      expect(flagged.labNeedsReview).toBe(true);
      expect(flagged.publicationNeedsReview).toBe(true);
      expect(flagged.attentionAreas).toBe(3);
      expect(flagged.statusMessage).toBe(
        "3 of 3 areas need review in this tenant snapshot.",
      );
    });

    it("formats overview KPI labels, extracts counts, and computes limit bar widths", () => {
      expect(OVERVIEW_KPI_KEYS).toHaveLength(6);
      expect(formatOverviewKpiLabel("repos")).toBe("Repositories");
      expect(formatOverviewKpiLabel("watchlist")).toBe("Watchlist");
      expect(getOverviewKpiCount(null, "repos")).toBe("—");
      expect(
        computeLimitBarWidth(4, { information: 8, sample_support: 4 }),
      ).toBe("50%");
      expect(computeLimitBarWidth(0, {})).toBe("0%");
    });
  });
});
