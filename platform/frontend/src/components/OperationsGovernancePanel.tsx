"use client";

import { useState } from "react";
import { ConsentLedgerTable, GuardrailMessage, type ConsentGrant } from "@mehtama1234/signal-desk-ui/admin";

const INITIAL_GRANTS: ConsentGrant[] = [
  {
    id: "grant-atlas-handoff",
    actorRole: "AgentOS Operator",
    scope: "roofline:mission_handoff_draft",
    status: "active",
    grantedAt: "2026-12-07 09:00 UTC",
    expiresAt: "2027-01-07 09:00 UTC",
    signaturePrefix: "ed25519:",
    signatureLast4: "9f2a",
  },
  {
    id: "grant-blind-review",
    actorRole: "Independent Reviewer",
    scope: "atlas:blinded_meaning_review",
    status: "active",
    grantedAt: "2026-12-07 09:15 UTC",
    expiresAt: null,
    signaturePrefix: "ed25519:",
    signatureLast4: "4c81",
  },
  {
    id: "grant-canary-rollout",
    actorRole: "Serving SRE",
    scope: "roofline:governed_canary_rollout",
    status: "active",
    grantedAt: "2026-12-07 10:00 UTC",
    expiresAt: "2026-12-14 10:00 UTC",
    signaturePrefix: "ed25519:",
    signatureLast4: "7b0e",
  },
];

export function OperationsGovernancePanel() {
  const [grants, setGrants] = useState<ConsentGrant[]>(INITIAL_GRANTS);
  const [notice, setNotice] = useState<string>("");

  const handleRevoke = (grant: ConsentGrant) => {
    setGrants((prev) => prev.map((g) => (g.id === grant.id ? { ...g, status: "revoked" } : g)));
    setNotice(`Revoked scope "${grant.scope}" for ${grant.actorRole} in local governance preview.`);
  };

  const handleGrant = () => {
    const nextIdx = grants.length + 1;
    const newGrant: ConsentGrant = {
      id: `grant-audit-${nextIdx}`,
      actorRole: "External Auditor",
      scope: "ledger:read_only_export",
      status: "active",
      grantedAt: new Date().toISOString().slice(0, 16).replace("T", " ") + " UTC",
      expiresAt: "2026-12-31 23:59 UTC",
      signaturePrefix: "ed25519:",
      signatureLast4: String(1000 + nextIdx).slice(-4),
    };
    setGrants((prev) => [newGrant, ...prev]);
    setNotice(`Recorded read-only audit grant "${newGrant.scope}".`);
  };

  return (
    <section className="panel" id="governance-consent-ledger" style={{ marginTop: "1rem" }} data-testid="ops-consent-ledger">
      <div style={{ marginBottom: "12px" }}>
        <GuardrailMessage
          kind="Needs approval"
          title="I will not promote external hardware or live router claims while governance gates remain open."
          why="OIDC/JWKS issuer, signing keys, and independent human Meaning Review must be verified before promotion."
          override="none"
          overrideText="Nobody can override this gate in software; external hardware and independent human review are required."
          viewerRole="Operator"
          placement="inline"
          actions={[
            { label: "Open Blinded Review", onClick: () => { window.location.href = "/blind"; } },
            { label: "Keep in draft (safe)", onClick: () => setNotice("Kept in draft mode with claims_allowed: false.") },
          ]}
        />
      </div>
      <ConsentLedgerTable
        title="Operator & Reviewer Consent Ledger (Signal Desk Admin)"
        grants={grants}
        status="reading"
        onRevoke={handleRevoke}
        onGrant={handleGrant}
        containedDialog
      />
      {notice && (
        <p role="status" style={{ marginTop: "8px", color: "var(--teal)" }}>
          {notice}
        </p>
      )}
    </section>
  );
}
