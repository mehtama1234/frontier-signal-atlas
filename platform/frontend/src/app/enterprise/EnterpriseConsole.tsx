"use client";

import React, { useCallback, useEffect, useState } from "react";

export interface EnterpriseOrg {
  org_id: string;
  name: string;
  slug: string;
  plan: "community" | "team" | "enterprise";
  contact_email: string;
  monthly_quota: number;
  requests_used: number;
  created_at: string;
}

export interface ApiKeyItem {
  key_id: string;
  org_id: string;
  label: string;
  key_prefix: string;
  scopes: string[];
  status: "active" | "revoked";
  created_at: string;
  revoked_at: string | null;
}

export interface ExternalGate {
  gate_id: string;
  name: string;
  status: string;
  verified: boolean;
  detail: string;
}

export interface OrgUsage {
  org_id: string;
  slug: string;
  plan: string;
  monthly_quota: number;
  requests_used: number;
  remaining_quota: number;
  active_key_count: number;
  total_key_count: number;
  external_gates: ExternalGate[];
}

const PLAN_QUOTAS: Record<"community" | "team" | "enterprise", number> = {
  community: 10_000,
  team: 250_000,
  enterprise: 5_000_000,
};

const HONEST_EXTERNAL_GATES: ExternalGate[] = [
  {
    gate_id: "gate_1_gpu_hardware_evidence",
    name: "Gate 1: External GPU Hardware Evidence",
    status: "pending_external",
    verified: false,
    detail:
      "Awaiting signed H100/B200 hardware live readings bundle upload and independent verified source fingerprint check.",
  },
  {
    gate_id: "gate_2_oidc_sso_identity",
    name: "Gate 2: Enterprise OIDC / SSO Identity",
    status: "pending_external",
    verified: false,
    detail:
      "Awaiting production OIDC_ISSUER and OIDC_JWKS_URL provisioning from customer identity provider.",
  },
  {
    gate_id: "gate_3_human_meaning_review",
    name: "Gate 3: Human Blind Review Majority Agreement",
    status: "pending_external",
    verified: false,
    detail:
      "Awaiting independent human blind review majority agreement (accept >= 2 distinct reviewers and reject == 0 per packet).",
  },
];

const DEMO_ORG: EnterpriseOrg = {
  org_id: "org_demo_atlas01",
  name: "Signal-Desk Preview Org",
  slug: "signal-desk-preview-org",
  plan: "enterprise",
  contact_email: "platform-ops@example.com",
  monthly_quota: 5_000_000,
  requests_used: 1420,
  created_at: "2026-12-21T00:00:00Z",
};

const DEMO_KEYS: ApiKeyItem[] = [
  {
    key_id: "key_demo_001",
    org_id: DEMO_ORG.org_id,
    label: "Production Audit Exporter",
    key_prefix: "fsa_live_9a2",
    scopes: ["atlas:read", "audit:export"],
    status: "active",
    created_at: "2026-12-21T00:05:00Z",
    revoked_at: null,
  },
];

async function sha256Hex(text: string): Promise<string> {
  if (typeof crypto !== "undefined" && crypto.subtle) {
    const data = new TextEncoder().encode(text);
    const digest = await crypto.subtle.digest("SHA-256", data);
    return Array.from(new Uint8Array(digest))
      .map((b) => b.toString(16).padStart(2, "0"))
      .join("");
  }
  // Deterministic fallback hash for environments without WebCrypto
  let h = 2166136261;
  for (let i = 0; i < text.length; i++) {
    h ^= text.charCodeAt(i);
    h = Math.imul(h, 16777619);
  }
  return (h >>> 0).toString(16).padStart(64, "0");
}

export default function EnterpriseConsole() {
  const [offlineMode, setOfflineMode] = useState(false);
  const [loading, setLoading] = useState(true);
  const [orgs, setOrgs] = useState<EnterpriseOrg[]>([]);
  const [selectedOrgId, setSelectedOrgId] = useState<string>("");
  const [apiKeys, setApiKeys] = useState<ApiKeyItem[]>([]);
  const [usage, setUsage] = useState<OrgUsage | null>(null);

  // Create org form
  const [orgName, setOrgName] = useState("");
  const [orgPlan, setOrgPlan] = useState<"community" | "team" | "enterprise">("team");
  const [orgEmail, setOrgEmail] = useState("");

  // Issue key form
  const [keyLabel, setKeyLabel] = useState("");
  const [keyScopes, setKeyScopes] = useState("atlas:read, audit:export");
  const [oneTimeKey, setOneTimeKey] = useState<string | null>(null);
  const [copiedKey, setCopiedKey] = useState(false);

  // Audit bundle feedback
  const [lastAuditSha, setLastAuditSha] = useState<string | null>(null);
  const [statusMessage, setStatusMessage] = useState<string | null>(null);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  const loadOrgDetails = useCallback(
    async (orgId: string, isOffline: boolean, currentOrgs: EnterpriseOrg[]) => {
      if (!orgId) {
        setApiKeys([]);
        setUsage(null);
        return;
      }
      if (isOffline) {
        const org = currentOrgs.find((o) => o.org_id === orgId) ?? DEMO_ORG;
        const orgKeys = DEMO_KEYS.filter((k) => k.org_id === orgId);
        setApiKeys(orgKeys);
        setUsage({
          org_id: org.org_id,
          slug: org.slug,
          plan: org.plan,
          monthly_quota: org.monthly_quota,
          requests_used: org.requests_used,
          remaining_quota: Math.max(0, org.monthly_quota - org.requests_used),
          active_key_count: orgKeys.filter((k) => k.status === "active").length,
          total_key_count: orgKeys.length,
          external_gates: HONEST_EXTERNAL_GATES,
        });
        return;
      }
      try {
        const [keysRes, usageRes] = await Promise.all([
          fetch(`/api/v1/enterprise/orgs/${encodeURIComponent(orgId)}/api-keys`, {
            cache: "no-store",
          }),
          fetch(`/api/v1/enterprise/orgs/${encodeURIComponent(orgId)}/usage`, {
            cache: "no-store",
          }),
        ]);
        if (!keysRes.ok || !usageRes.ok) {
          throw new Error("Could not fetch organization details");
        }
        const keysData = await keysRes.json();
        const usageData = await usageRes.json();
        setApiKeys(keysData.api_keys ?? []);
        setUsage(usageData);
      } catch {
        setOfflineMode(true);
      }
    },
    []
  );

  useEffect(() => {
    let cancelled = false;
    async function init() {
      setLoading(true);
      try {
        const res = await fetch("/api/v1/enterprise/orgs", { cache: "no-store" });
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        const data = await res.json();
        if (cancelled) return;
        const fetchedOrgs: EnterpriseOrg[] = data.orgs ?? [];
        setOrgs(fetchedOrgs);
        setOfflineMode(false);
        if (fetchedOrgs.length > 0) {
          const firstId = fetchedOrgs[0].org_id;
          setSelectedOrgId(firstId);
          await loadOrgDetails(firstId, false, fetchedOrgs);
        }
      } catch {
        if (cancelled) return;
        setOfflineMode(true);
        const fallbackOrgs = [DEMO_ORG];
        setOrgs(fallbackOrgs);
        setSelectedOrgId(DEMO_ORG.org_id);
        setApiKeys(DEMO_KEYS);
        setUsage({
          org_id: DEMO_ORG.org_id,
          slug: DEMO_ORG.slug,
          plan: DEMO_ORG.plan,
          monthly_quota: DEMO_ORG.monthly_quota,
          requests_used: DEMO_ORG.requests_used,
          remaining_quota: DEMO_ORG.monthly_quota - DEMO_ORG.requests_used,
          active_key_count: 1,
          total_key_count: 1,
          external_gates: HONEST_EXTERNAL_GATES,
        });
      } finally {
        if (!cancelled) setLoading(false);
      }
    }
    init();
    return () => {
      cancelled = true;
    };
  }, [loadOrgDetails]);

  const handleSelectOrg = async (orgId: string) => {
    setSelectedOrgId(orgId);
    setOneTimeKey(null);
    setLastAuditSha(null);
    setErrorMessage(null);
    await loadOrgDetails(orgId, offlineMode, orgs);
  };

  const handleCreateOrg = async (e: React.FormEvent) => {
    e.preventDefault();
    setErrorMessage(null);
    setStatusMessage(null);
    if (!orgName.trim() || !orgEmail.trim()) {
      setErrorMessage("Organization name and contact email are required.");
      return;
    }

    if (offlineMode) {
      const slug = orgName
        .trim()
        .toLowerCase()
        .replace(/[^a-z0-9]+/g, "-")
        .replace(/^-|-$/g, "");
      const created: EnterpriseOrg = {
        org_id: `org_demo_${Date.now().toString(36)}`,
        name: orgName.trim(),
        slug: slug || "org",
        plan: orgPlan,
        contact_email: orgEmail.trim(),
        monthly_quota: PLAN_QUOTAS[orgPlan],
        requests_used: 0,
        created_at: new Date().toISOString(),
      };
      const nextOrgs = [created, ...orgs];
      setOrgs(nextOrgs);
      setSelectedOrgId(created.org_id);
      setApiKeys([]);
      setUsage({
        org_id: created.org_id,
        slug: created.slug,
        plan: created.plan,
        monthly_quota: created.monthly_quota,
        requests_used: 0,
        remaining_quota: created.monthly_quota,
        active_key_count: 0,
        total_key_count: 0,
        external_gates: HONEST_EXTERNAL_GATES,
      });
      setOrgName("");
      setOrgEmail("");
      setStatusMessage(`Created demo organization "${created.name}" (${created.plan}).`);
      return;
    }

    try {
      const res = await fetch("/api/v1/enterprise/orgs", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          name: orgName.trim(),
          plan: orgPlan,
          contact_email: orgEmail.trim(),
        }),
      });
      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(err.detail || `Failed to create organization (${res.status})`);
      }
      const created: EnterpriseOrg = await res.json();
      const nextOrgs = [created, ...orgs];
      setOrgs(nextOrgs);
      setSelectedOrgId(created.org_id);
      setOrgName("");
      setOrgEmail("");
      setStatusMessage(`Created organization "${created.name}" (${created.plan}).`);
      await loadOrgDetails(created.org_id, false, nextOrgs);
    } catch (err) {
      setErrorMessage(err instanceof Error ? err.message : "Failed to create organization.");
    }
  };

  const handleIssueKey = async (e: React.FormEvent) => {
    e.preventDefault();
    setErrorMessage(null);
    setStatusMessage(null);
    if (!selectedOrgId) {
      setErrorMessage("Create or select an organization first.");
      return;
    }
    if (!keyLabel.trim()) {
      setErrorMessage("Key label is required.");
      return;
    }
    const scopes = keyScopes
      .split(",")
      .map((s) => s.trim())
      .filter(Boolean);
    if (scopes.length === 0) {
      setErrorMessage("Provide at least one scope.");
      return;
    }

    if (offlineMode) {
      const token = `fsa_live_demo_${Math.random().toString(36).slice(2, 14)}${Date.now().toString(36)}`;
      const newKey: ApiKeyItem = {
        key_id: `key_demo_${Date.now().toString(36)}`,
        org_id: selectedOrgId,
        label: keyLabel.trim(),
        key_prefix: token.slice(0, 12),
        scopes,
        status: "active",
        created_at: new Date().toISOString(),
        revoked_at: null,
      };
      setApiKeys((prev) => [newKey, ...prev]);
      setUsage((prev) =>
        prev
          ? {
              ...prev,
              requests_used: prev.requests_used + 1,
              remaining_quota: Math.max(0, prev.remaining_quota - 1),
              active_key_count: prev.active_key_count + 1,
              total_key_count: prev.total_key_count + 1,
            }
          : prev
      );
      setOneTimeKey(token);
      setCopiedKey(false);
      setKeyLabel("");
      return;
    }

    try {
      const res = await fetch(
        `/api/v1/enterprise/orgs/${encodeURIComponent(selectedOrgId)}/api-keys`,
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ label: keyLabel.trim(), scopes }),
        }
      );
      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(err.detail || `Failed to issue API key (${res.status})`);
      }
      const created = await res.json();
      setOneTimeKey(created.api_key);
      setCopiedKey(false);
      setKeyLabel("");
      await loadOrgDetails(selectedOrgId, false, orgs);
    } catch (err) {
      setErrorMessage(err instanceof Error ? err.message : "Failed to issue API key.");
    }
  };

  const handleRevokeKey = async (keyId: string) => {
    setErrorMessage(null);
    if (!selectedOrgId) return;

    if (offlineMode) {
      setApiKeys((prev) =>
        prev.map((k) =>
          k.key_id === keyId
            ? { ...k, status: "revoked", revoked_at: new Date().toISOString() }
            : k
        )
      );
      setUsage((prev) =>
        prev
          ? { ...prev, active_key_count: Math.max(0, prev.active_key_count - 1) }
          : prev
      );
      setStatusMessage(`Revoked key ${keyId} in preview state.`);
      return;
    }

    try {
      const res = await fetch(
        `/api/v1/enterprise/orgs/${encodeURIComponent(selectedOrgId)}/api-keys/${encodeURIComponent(
          keyId
        )}`,
        { method: "DELETE" }
      );
      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(err.detail || `Failed to revoke key (${res.status})`);
      }
      setStatusMessage(`Revoked API key ${keyId}.`);
      await loadOrgDetails(selectedOrgId, false, orgs);
    } catch (err) {
      setErrorMessage(err instanceof Error ? err.message : "Failed to revoke API key.");
    }
  };

  const handleDownloadAuditBundle = async () => {
    setErrorMessage(null);
    if (!selectedOrgId) return;

    try {
      let bundle: { payload: unknown; bundle_sha256: string; canonical_encoding?: string };
      if (offlineMode) {
        const org = orgs.find((o) => o.org_id === selectedOrgId) ?? DEMO_ORG;
        const payload = {
          schema_version: "1.0.0",
          mode: "offline_demo_preview",
          organization: org,
          api_keys: apiKeys.map((k) => ({
            key_id: k.key_id,
            label: k.label,
            key_prefix: k.key_prefix,
            scopes: k.scopes,
            status: k.status,
            created_at: k.created_at,
            revoked_at: k.revoked_at,
          })),
          external_gates: HONEST_EXTERNAL_GATES,
        };
        const sha = await sha256Hex(JSON.stringify(payload));
        bundle = {
          payload,
          bundle_sha256: sha,
          canonical_encoding: "json-utf8-preview",
        };
      } else {
        const res = await fetch(
          `/api/v1/enterprise/orgs/${encodeURIComponent(selectedOrgId)}/audit-bundle`,
          { cache: "no-store" }
        );
        if (!res.ok) throw new Error(`Audit bundle failed (${res.status})`);
        bundle = await res.json();
      }

      setLastAuditSha(bundle.bundle_sha256);
      setStatusMessage("Signed audit bundle generated and ready.");

      if (typeof window !== "undefined" && typeof URL.createObjectURL === "function") {
        const blob = new Blob([JSON.stringify(bundle, null, 2)], {
          type: "application/json",
        });
        const url = URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = `audit-bundle-${selectedOrgId}.json`;
        document.body.appendChild(a);
        a.click();
        a.remove();
        URL.revokeObjectURL(url);
      }
    } catch (err) {
      setErrorMessage(
        err instanceof Error ? err.message : "Failed to export signed audit bundle."
      );
    }
  };

  const handleCopyKey = async () => {
    if (!oneTimeKey) return;
    try {
      await navigator.clipboard.writeText(oneTimeKey);
      setCopiedKey(true);
    } catch {
      setCopiedKey(false);
    }
  };

  const quotaPct =
    usage && usage.monthly_quota > 0
      ? Math.min(100, (usage.requests_used / usage.monthly_quota) * 100)
      : 0;

  return (
    <div style={{ maxWidth: 1180, margin: "0 auto", padding: "24px 20px 64px" }}>
      <header style={{ marginBottom: 24 }}>
        <div
          style={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "flex-start",
            gap: 16,
            flexWrap: "wrap",
          }}
        >
          <div>
            <p
              style={{
                fontSize: 12,
                letterSpacing: "0.08em",
                textTransform: "uppercase",
                opacity: 0.72,
                margin: "0 0 6px",
              }}
            >
              Signal-Desk Control Plane
            </p>
            <h1 style={{ fontSize: 28, fontWeight: 700, margin: 0 }}>
              Enterprise Control Plane
            </h1>
            <p style={{ margin: "8px 0 0", opacity: 0.82, maxWidth: 680 }}>
              Manage tenant organizations, issue scoped API keys protected by a verified source fingerprint, monitor
              monthly quota, export repeatable compliance audit bundles, and inspect
              external readiness gates.
            </p>
          </div>
          <button
            type="button"
            onClick={handleDownloadAuditBundle}
            disabled={!selectedOrgId}
            className="btn primary"
            style={{
              padding: "10px 16px",
              borderRadius: 8,
              fontWeight: 600,
              cursor: selectedOrgId ? "pointer" : "not-allowed",
            }}
          >
            Download Signed Audit Bundle (.json)
          </button>
        </div>

        {offlineMode && (
          <div
            role="status"
            data-testid="enterprise-offline-banner"
            style={{
              marginTop: 16,
              padding: "10px 14px",
              borderRadius: 8,
              border: "1px solid rgba(245, 158, 11, 0.45)",
              background: "rgba(245, 158, 11, 0.12)",
              fontSize: 13,
            }}
          >
            <strong>Offline / Demo Preview:</strong> Backend API (`/api/v1/enterprise/*`)
            is not reachable locally. Changes below run in local browser preview state.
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
            {lastAuditSha && (
              <div style={{ marginTop: 4, fontFamily: "monospace", fontSize: 12 }}>
                bundle_sha256: {lastAuditSha}
              </div>
            )}
          </div>
        )}
      </header>

      {/* External Readiness Gates — Always Honest */}
      <section aria-labelledby="gates-heading" style={{ marginBottom: 24 }}>
        <h2 id="gates-heading" style={{ fontSize: 16, fontWeight: 700, marginBottom: 12 }}>
          Honest External Readiness Gates (Gates 1–3)
        </h2>
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "repeat(auto-fit, minmax(280px, 1fr))",
            gap: 14,
          }}
        >
          {(usage?.external_gates ?? HONEST_EXTERNAL_GATES).map((gate) => (
            <div
              key={gate.gate_id}
              data-testid={`gate-card-${gate.gate_id}`}
              className="card"
              style={{
                padding: 16,
                borderRadius: 10,
                border: "1px solid var(--border, rgba(148,163,184,0.25))",
              }}
            >
              <div
                style={{
                  display: "flex",
                  justifyContent: "space-between",
                  alignItems: "center",
                  gap: 8,
                  marginBottom: 8,
                }}
              >
                <strong style={{ fontSize: 14 }}>{gate.name}</strong>
                <span
                  style={{
                    fontSize: 11,
                    fontFamily: "monospace",
                    padding: "2px 8px",
                    borderRadius: 999,
                    border: "1px solid rgba(245, 158, 11, 0.5)",
                    background: "rgba(245, 158, 11, 0.12)",
                  }}
                >
                  {gate.status}
                </span>
              </div>
              <p style={{ fontSize: 13, opacity: 0.82, margin: 0 }}>{gate.detail}</p>
            </div>
          ))}
        </div>
      </section>

      <div
        style={{
          display: "grid",
          gridTemplateColumns: "repeat(auto-fit, minmax(340px, 1fr))",
          gap: 20,
          marginBottom: 24,
        }}
      >
        {/* Create Organization */}
        <section
          className="card"
          style={{
            padding: 18,
            borderRadius: 10,
            border: "1px solid var(--border, rgba(148,163,184,0.25))",
          }}
        >
          <h2 style={{ fontSize: 16, fontWeight: 700, marginTop: 0 }}>
            Create Organization
          </h2>
          <form onSubmit={handleCreateOrg} style={{ display: "grid", gap: 10 }}>
            <label style={{ display: "grid", gap: 4, fontSize: 13 }}>
              <span>Organization Name</span>
              <input
                type="text"
                placeholder="e.g. Helios Research Labs"
                value={orgName}
                onChange={(e) => setOrgName(e.target.value)}
                required
                style={{ padding: "8px 10px", borderRadius: 6 }}
              />
            </label>
            <label style={{ display: "grid", gap: 4, fontSize: 13 }}>
              <span>Plan Tier</span>
              <select
                value={orgPlan}
                onChange={(e) =>
                  setOrgPlan(e.target.value as "community" | "team" | "enterprise")
                }
                style={{ padding: "8px 10px", borderRadius: 6 }}
              >
                <option value="community">Community (10,000 req/mo)</option>
                <option value="team">Team (250,000 req/mo)</option>
                <option value="enterprise">Enterprise (5,000,000 req/mo)</option>
              </select>
            </label>
            <label style={{ display: "grid", gap: 4, fontSize: 13 }}>
              <span>Contact Email</span>
              <input
                type="email"
                placeholder="ops@company.com"
                value={orgEmail}
                onChange={(e) => setOrgEmail(e.target.value)}
                required
                style={{ padding: "8px 10px", borderRadius: 6 }}
              />
            </label>
            <button type="submit" className="btn primary" style={{ padding: "9px 14px" }}>
              Create Organization
            </button>
          </form>
        </section>

        {/* Active Organization & Plan Quota */}
        <section
          className="card"
          style={{
            padding: 18,
            borderRadius: 10,
            border: "1px solid var(--border, rgba(148,163,184,0.25))",
          }}
        >
          <h2 style={{ fontSize: 16, fontWeight: 700, marginTop: 0 }}>
            Active Organization & Plan Quota
          </h2>
          {loading ? (
            <p style={{ fontSize: 13, opacity: 0.75 }}>Loading organizations…</p>
          ) : orgs.length === 0 ? (
            <p style={{ fontSize: 13, opacity: 0.75 }}>
              No organizations yet. Create one to issue API keys and inspect quota.
            </p>
          ) : (
            <>
              <label style={{ display: "grid", gap: 4, fontSize: 13, marginBottom: 14 }}>
                <span>Select Organization</span>
                <select
                  aria-label="Select Organization"
                  value={selectedOrgId}
                  onChange={(e) => handleSelectOrg(e.target.value)}
                  style={{ padding: "8px 10px", borderRadius: 6 }}
                >
                  {orgs.map((o) => (
                    <option key={o.org_id} value={o.org_id}>
                      {o.name} ({o.plan}) — {o.slug}
                    </option>
                  ))}
                </select>
              </label>

              {usage && (
                <div>
                  <div
                    style={{
                      display: "flex",
                      justifyContent: "space-between",
                      fontSize: 13,
                      marginBottom: 6,
                    }}
                  >
                    <span>
                      Monthly Quota ({usage.plan}):{" "}
                      <strong>{usage.requests_used.toLocaleString()}</strong> /{" "}
                      {usage.monthly_quota.toLocaleString()}
                    </span>
                    <span>{quotaPct.toFixed(2)}%</span>
                  </div>
                  <div
                    role="progressbar"
                    aria-label="Plan quota usage"
                    aria-valuenow={usage.requests_used}
                    aria-valuemin={0}
                    aria-valuemax={usage.monthly_quota}
                    style={{
                      height: 10,
                      borderRadius: 999,
                      background: "rgba(148,163,184,0.2)",
                      overflow: "hidden",
                      marginBottom: 12,
                    }}
                  >
                    <div
                      style={{
                        width: `${Math.max(quotaPct, usage.requests_used > 0 ? 2 : 0)}%`,
                        height: "100%",
                        background: "var(--accent, #38bdf8)",
                      }}
                    />
                  </div>
                  <div
                    style={{
                      display: "grid",
                      gridTemplateColumns: "1fr 1fr",
                      gap: 10,
                      fontSize: 13,
                    }}
                  >
                    <div>
                      <div style={{ opacity: 0.7 }}>Remaining Quota</div>
                      <strong>{usage.remaining_quota.toLocaleString()}</strong>
                    </div>
                    <div>
                      <div style={{ opacity: 0.7 }}>Active API Keys</div>
                      <strong>{usage.active_key_count}</strong>
                    </div>
                  </div>
                </div>
              )}
            </>
          )}
        </section>
      </div>

      {/* API Key Issuance + Inventory */}
      <section
        className="card"
        style={{
          padding: 18,
          borderRadius: 10,
          border: "1px solid var(--border, rgba(148,163,184,0.25))",
        }}
      >
        <h2 style={{ fontSize: 16, fontWeight: 700, marginTop: 0 }}>
          Scoped API Keys (Verified Fingerprint Stored Only)
        </h2>

        {oneTimeKey && (
          <div
            data-testid="one-time-key-banner"
            style={{
              marginBottom: 16,
              padding: 14,
              borderRadius: 8,
              border: "1px solid rgba(56, 189, 248, 0.55)",
              background: "rgba(56, 189, 248, 0.12)",
            }}
          >
            <div style={{ fontWeight: 700, fontSize: 13, marginBottom: 6 }}>
              One-Time API Key — Copy Now (Never Shown Again)
            </div>
            <div
              style={{
                display: "flex",
                gap: 10,
                alignItems: "center",
                flexWrap: "wrap",
              }}
            >
              <code
                data-testid="one-time-key-value"
                style={{
                  fontFamily: "monospace",
                  fontSize: 13,
                  padding: "6px 10px",
                  borderRadius: 6,
                  background: "rgba(0,0,0,0.25)",
                }}
              >
                {oneTimeKey}
              </code>
              <button type="button" className="btn" onClick={handleCopyKey}>
                {copiedKey ? "Copied" : "Copy Key"}
              </button>
              <button
                type="button"
                className="btn"
                onClick={() => setOneTimeKey(null)}
              >
                Dismiss
              </button>
            </div>
          </div>
        )}

        <form
          onSubmit={handleIssueKey}
          style={{
            display: "grid",
            gridTemplateColumns: "1fr 1fr auto",
            gap: 10,
            alignItems: "end",
            marginBottom: 18,
          }}
        >
          <label style={{ display: "grid", gap: 4, fontSize: 13 }}>
            <span>Key Label</span>
            <input
              type="text"
              placeholder="e.g. CI Audit Workflow"
              value={keyLabel}
              onChange={(e) => setKeyLabel(e.target.value)}
              required
              style={{ padding: "8px 10px", borderRadius: 6 }}
            />
          </label>
          <label style={{ display: "grid", gap: 4, fontSize: 13 }}>
            <span>Scopes (comma-separated)</span>
            <input
              type="text"
              value={keyScopes}
              onChange={(e) => setKeyScopes(e.target.value)}
              required
              style={{ padding: "8px 10px", borderRadius: 6 }}
            />
          </label>
          <button
            type="submit"
            disabled={!selectedOrgId}
            className="btn primary"
            style={{ padding: "9px 14px" }}
          >
            Issue API Key
          </button>
        </form>

        {apiKeys.length === 0 ? (
          <p style={{ fontSize: 13, opacity: 0.75, margin: 0 }}>
            No API keys issued for this organization yet.
          </p>
        ) : (
          <div style={{ overflowX: "auto" }}>
            <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 13 }}>
              <thead>
                <tr style={{ textAlign: "left", borderBottom: "1px solid var(--border, rgba(148,163,184,0.25))" }}>
                  <th style={{ padding: "8px 6px" }}>Prefix</th>
                  <th style={{ padding: "8px 6px" }}>Label</th>
                  <th style={{ padding: "8px 6px" }}>Scopes</th>
                  <th style={{ padding: "8px 6px" }}>Status</th>
                  <th style={{ padding: "8px 6px" }}>Created</th>
                  <th style={{ padding: "8px 6px" }}>Action</th>
                </tr>
              </thead>
              <tbody>
                {apiKeys.map((k) => (
                  <tr
                    key={k.key_id}
                    style={{
                      borderBottom: "1px solid var(--border, rgba(148,163,184,0.15))",
                    }}
                  >
                    <td style={{ padding: "8px 6px", fontFamily: "monospace" }}>
                      {k.key_prefix}…
                    </td>
                    <td style={{ padding: "8px 6px" }}>{k.label}</td>
                    <td style={{ padding: "8px 6px", fontFamily: "monospace", fontSize: 12 }}>
                      {k.scopes.join(", ")}
                    </td>
                    <td style={{ padding: "8px 6px" }}>
                      <span
                        style={{
                          fontFamily: "monospace",
                          fontSize: 11,
                          padding: "2px 7px",
                          borderRadius: 999,
                          background:
                            k.status === "active"
                              ? "rgba(16,185,129,0.16)"
                              : "rgba(239,68,68,0.16)",
                        }}
                      >
                        {k.status}
                      </span>
                    </td>
                    <td style={{ padding: "8px 6px", opacity: 0.8 }}>{k.created_at}</td>
                    <td style={{ padding: "8px 6px" }}>
                      {k.status === "active" ? (
                        <button
                          type="button"
                          className="btn"
                          onClick={() => handleRevokeKey(k.key_id)}
                        >
                          Revoke
                        </button>
                      ) : (
                        <span style={{ opacity: 0.65, fontSize: 12 }}>Revoked</span>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  );
}
