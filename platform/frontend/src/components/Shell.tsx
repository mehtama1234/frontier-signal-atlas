"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useState } from "react";
import {
  Activity,
  Orbit,
  Layers3,
  FlaskConical,
  Workflow,
  Cpu,
  PanelsTopLeft,
  Gauge,
  HardDrive,
} from "lucide-react";
import { clearReviewerToken, request, setReviewerToken, useData } from "../lib/api";
const nav = [
  ["/", "Decision desk", PanelsTopLeft],
  ["/overview", "Overview", Orbit],
  ["/atlas", "AtlasOS", Layers3],
  ["/evidence", "Hardware evidence", HardDrive],
  ["/labs", "Phase labs", FlaskConical],
  ["/agents", "AgentOS", Workflow],
  ["/operations", "Operations", Gauge],
  ["/fabric", "FabricOS", Cpu],
] as const;
export default function Shell({ children }: { children: React.ReactNode }) {
  const path = usePathname(),
    { data, error } = useData<{ status: string }>("/health");
  const [tokenDraft, setTokenDraft] = useState("");
  const [reviewerId, setReviewerId] = useState("");
  const [authError, setAuthError] = useState("");
  const [authBusy, setAuthBusy] = useState(false);
  return (
    <div className="shell">
      <aside>
        <Link className="brand" href="/">
          <Orbit size={30} /> Signal-Desk <small>STUDIO</small>
        </Link>
        <div className="navlabel">WORKSPACE</div>
        <nav>
          {nav.map(([url, name, Icon]) => (
            <Link key={url} className={path === url ? "active" : ""} href={url}>
              <Icon size={17} />
              {name}
            </Link>
          ))}
        </nav>
        <div className="health">
          <Activity size={14} />{" "}
          {data ? "API connected" : error ? "API unavailable" : "Connecting"}
        </div>
      </aside>
      <main>
        <header className="workspace-header">
          Workspace <span>/</span> {nav.find(([url]) => url === path)?.[1]}
          <form
            className="reviewer-auth"
            onSubmit={async (event) => {
              event.preventDefault();
              setAuthBusy(true);
              setAuthError("");
              setReviewerToken(tokenDraft);
              try {
                const identity = await request<{ reviewer_id: string }>("/reviewer/identity");
                setReviewerId(identity.reviewer_id);
                setTokenDraft("");
              } catch (error) {
                clearReviewerToken();
                setReviewerId("");
                setAuthError(error instanceof Error ? error.message : String(error));
              } finally {
                setAuthBusy(false);
              }
            }}
          >
            {reviewerId ? (
              <>
                <span className="reviewer-status">Reviewer · {reviewerId}</span>
                <button
                  type="button"
                  onClick={() => {
                    clearReviewerToken();
                    setReviewerId("");
                    setAuthError("");
                  }}
                >
                  Sign out
                </button>
              </>
            ) : (
              <>
                <label htmlFor="reviewer-token">Reviewer token</label>
                <input
                  id="reviewer-token"
                  type="password"
                  autoComplete="off"
                  value={tokenDraft}
                  onChange={(event) => setTokenDraft(event.target.value)}
                  placeholder="Memory only"
                  aria-label="Reviewer token"
                />
                <button type="submit" disabled={!tokenDraft.trim() || authBusy}>
                  {authBusy ? "Checking…" : "Connect"}
                </button>
              </>
            )}
          </form>
        </header>
        {authError && <div className="reviewer-auth-error">Reviewer access: {authError}</div>}
        <article>{children}</article>
      </main>
    </div>
  );
}
