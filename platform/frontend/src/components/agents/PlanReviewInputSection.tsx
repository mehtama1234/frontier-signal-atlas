"use client";

import {
  buildRooflineHandoffUrl,
  formatFabricPolicySummary,
  type AtlasTheme,
  type EvidenceBundle,
  type FabricParams,
} from "./agentsHelpers";

type PlanReviewInputSectionProps = {
  atlasThemeId: string;
  onSelectAtlasTheme: (themeId: string) => void;
  atlasThemesData?: AtlasTheme[];
  atlasThemesError: string;
  onRetryAtlasThemes: () => void;
  atlasEvidence?: EvidenceBundle;
  evidenceLoading: boolean;
  evidenceError: string;
  onRetryEvidence: () => void;
  inputContractJson: string;
  onChangeInputContractJson: (value: string) => void;
  fabricParams: FabricParams;
  fabricContractBusy: boolean;
  fabricContractStatus: string;
  onBuildFabricContract: (themeId: string) => void;
};

export function PlanReviewInputSection({
  atlasThemeId,
  onSelectAtlasTheme,
  atlasThemesData,
  atlasThemesError,
  onRetryAtlasThemes,
  atlasEvidence,
  evidenceLoading,
  evidenceError,
  onRetryEvidence,
  inputContractJson,
  onChangeInputContractJson,
  fabricParams,
  fabricContractBusy,
  fabricContractStatus,
  onBuildFabricContract,
}: PlanReviewInputSectionProps) {
  return (
    <section className="panel columns" style={{ marginTop: "1rem" }}>
      <div>
        <h2>Atlas evidence</h2>
        <label>
          Select a source packet
          <select
            aria-label="Atlas evidence source"
            value={atlasThemeId}
            onChange={(e) => onSelectAtlasTheme(e.target.value)}
          >
            <option value="">Choose a reviewed or draft packet</option>
            {atlasThemesData?.map((theme) => (
              <option value={theme.id} key={theme.id}>
                {theme.title} ({theme.repo_id})
              </option>
            ))}
          </select>
        </label>
        {atlasThemesError && (
          <div className="error request-error" role="alert">
            <span>Atlas themes unavailable: {atlasThemesError}</span>
            <button type="button" onClick={onRetryAtlasThemes}>
              Retry Atlas themes
            </button>
          </div>
        )}
        <p className="muted">
          Atlas reads the packet bytes and exports their source hash, revision, review state, and disproof test.
        </p>
        {evidenceLoading && <p role="status">Loading source-pinned bundle…</p>}
        {evidenceError && (
          <div className="error request-error" role="alert">
            <span>{evidenceError}</span>
            <button type="button" disabled={evidenceLoading} onClick={onRetryEvidence}>
              Retry source evidence
            </button>
          </div>
        )}
        {atlasEvidence && (
          <div className="mono" aria-label="Selected Atlas evidence bundle">
            <div>Bundle: {atlasEvidence.id}</div>
            {atlasEvidence.sources.map((source) => (
              <div key={source.source_ref}>
                {source.source_ref} · {source.revision_kind} · {source.revision}
                <br />
                Verified source fingerprint: {source.sha256}
              </div>
            ))}
            {atlasEvidence.claims.map((claim, index) => (
              <div key={index} style={{ marginTop: "0.75rem" }}>
                <div>
                  {claim.review_status}; claims {claim.claims_allowed ? "allowed" : "blocked"}
                </div>
                <div>Claim: {claim.text}</div>
                <div>Disproof test: {claim.disproof_test}</div>
              </div>
            ))}
            <div style={{ marginTop: "0.75rem" }}>
              <a
                data-testid="btn-open-rooflineos-handoff"
                target="_blank"
                rel="noopener noreferrer"
                href={buildRooflineHandoffUrl(
                  atlasEvidence,
                  inputContractJson,
                  process.env.NEXT_PUBLIC_ROOFLINEOS_ORIGIN,
                )}
                style={{
                  display: "inline-block",
                  padding: "0.4rem 0.7rem",
                  borderRadius: "6px",
                  border: "1px solid #3b82f6",
                  color: "#93c5fd",
                  textDecoration: "none",
                  fontSize: "0.82rem",
                }}
              >
                Open in RooflineOS Mission Control →
              </a>
            </div>
          </div>
        )}
      </div>
      <div>
        <div
          className="row"
          style={{ gap: 8, alignItems: "center", justifyContent: "space-between" }}
        >
          <label htmlFor="plan-review-input-contract">Mission review input (JSON)</label>
          <button
            type="button"
            disabled={!atlasThemeId || !atlasEvidence || evidenceLoading || fabricContractBusy}
            onClick={() => onBuildFabricContract(atlasThemeId)}
          >
            {fabricContractBusy ? "Building contract…" : "Build Fabric plan contract"}
          </button>
        </div>
        {fabricParams.fromFabric && (
          <p className="muted" style={{ marginTop: "0.4rem" }}>
            {formatFabricPolicySummary(fabricParams)}
          </p>
        )}
        {fabricContractStatus && (
          <p className="muted" role="status" aria-live="polite" style={{ marginTop: "0.4rem" }}>
            {fabricContractStatus}
          </p>
        )}
        <textarea
          id="plan-review-input-contract"
          aria-label="Mission review input JSON"
          rows={12}
          value={inputContractJson}
          onChange={(e) => onChangeInputContractJson(e.target.value)}
          placeholder={'{"mission_spec": {}, "evidence_bundles": [], "plan_bundle": {}}'}
          spellCheck={false}
          style={{
            display: "block",
            width: "100%",
            marginTop: "0.5rem",
            padding: "0.75rem",
            color: "#e6edf5",
            background: "#0b0f17",
            border: "1px solid #293341",
            borderRadius: "7px",
            font: "12px/1.5 ui-monospace, Consolas, monospace",
          }}
        />
        <small>
          MissionSpec and PlanBundle must reference the selected bundle. This local, read-only review checks the handoff and ends in a hold for human decision; it does not call a provider or deploy a plan.
        </small>
      </div>
    </section>
  );
}
