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
  Eye,
  Search,
} from "lucide-react";
import type { LucideIcon } from "lucide-react";
import { clearReviewerToken, request, setReviewerToken, useData } from "../lib/api";
import CommandPalette from "./CommandPalette";
import LineageDrawer from "./LineageDrawer";
type NavItem = readonly [string, string, LucideIcon];
const navGroups: { label: string; items: NavItem[] }[] = [
  { label: "START", items: [["/overview", "Overview", Orbit], ["/", "Decision desk", PanelsTopLeft]] },
  { label: "RESEARCH", items: [["/atlas", "AtlasOS", Layers3], ["/evidence", "Hardware evidence", HardDrive], ["/blind", "Blinded review", Eye]] },
  { label: "PLAN & RUN", items: [["/fabric", "FabricOS", Cpu], ["/agents", "AgentOS", Workflow], ["/labs", "Phase labs", FlaskConical]] },
  { label: "OPERATE", items: [["/operations", "Operations", Gauge]] },
];
const navItems = navGroups.flatMap((group) => group.items);
export default function Shell({ children }: { children: React.ReactNode }) {
  const path = usePathname(),
    { data, error } = useData<{ status: string }>("/health");
  const [tokenDraft, setTokenDraft] = useState("");
  const [reviewerProfile, setReviewerProfile] = useState<{
    reviewer_id: string;
    tenant_id: string;
    atlas_capabilities: string[] | null;
  } | null>(null);
  const [authError, setAuthError] = useState("");
  const [authBusy, setAuthBusy] = useState(false);
  return (
    <div className="shell">
      <a className="skip-link" href="#workspace-content">Skip to workspace content</a>
      <aside>
        <Link className="brand" href="/overview" aria-label="Signal-Desk home">
          <Orbit size={30} /> Signal-Desk <small>STUDIO</small>
        </Link>
        <nav aria-label="Primary navigation">
          {navGroups.map((group) => <div className="nav-group" key={group.label}>
            <div className="navlabel">{group.label}</div>
            <div className="nav-links">{group.items.map(([url, name, Icon]) => {
              const active = path === url || (url !== "/" && path.startsWith(url + "/"));
              return <Link key={url} className={active ? "active" : ""} href={url} aria-current={active ? "page" : undefined}>
                <Icon size={17} />
                <span>{name}</span>
              </Link>;
            })}</div>
          </div>)}
        </nav>
        <div className="health" role="status" aria-live="polite">
          <Activity size={14} />{" "}
          {data ? "API connected" : error ? "API unavailable" : "Connecting"}
        </div>
      </aside>
      <main>
        <header className="workspace-header">
          <div className="workspace-crumb">
            Workspace <span>/</span> {navItems.find(([url]) => url === path)?.[1] ?? "Workspace"}
          </div>
          <div className="workspace-header-actions">
            <button
              type="button"
              className="cmdk-trigger"
              onClick={() => window.dispatchEvent(new CustomEvent("signal-desk:open-command-palette"))}
              aria-label="Open command palette"
            >
              <Search size={14} />
              <span>Search</span>
              <kbd>⌘K</kbd>
            </button>
            <form
            className="reviewer-auth"
            onSubmit={async (event) => {
              event.preventDefault();
              setAuthBusy(true);
              setAuthError("");
              setReviewerToken(tokenDraft);
              try {
                const identity = await request<{
                  reviewer_id: string;
                  tenant_id: string;
                  atlas_capabilities: string[] | null;
                }>("/reviewer/identity");
                setReviewerProfile(identity);
                setTokenDraft("");
              } catch (error) {
                clearReviewerToken();
                setReviewerProfile(null);
                setAuthError(error instanceof Error ? error.message : String(error));
              } finally {
                setAuthBusy(false);
              }
            }}
          >
            {reviewerProfile ? (
              <>
                <div className="reviewer-connected">
                  <span className="reviewer-status">Reviewer · {reviewerProfile.reviewer_id}</span>
                  <span className="workspace-status">Tenant · {reviewerProfile.tenant_id}</span>
                  <details className="reviewer-access">
                    <summary>
                      Atlas access · {reviewerProfile.atlas_capabilities === null
                        ? "not configured"
                        : `${reviewerProfile.atlas_capabilities.length} capabilities`}
                    </summary>
                    <div className="reviewer-access-popover">
                      {reviewerProfile.atlas_capabilities === null ? (
                        <p>Atlas capabilities are not exposed for this legacy or local reviewer configuration.</p>
                      ) : reviewerProfile.atlas_capabilities.length ? (
                        <ul>{reviewerProfile.atlas_capabilities.map((capability) => <li key={capability}><code>{capability}</code></li>)}</ul>
                      ) : (
                        <p>This reviewer has no configured Atlas capabilities.</p>
                      )}
                      <p>AgentOS operator permissions are configured separately.</p>
                    </div>
                  </details>
                </div>
                <button
                  type="button"
                  onClick={() => {
                    clearReviewerToken();
                    setReviewerProfile(null);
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
                  placeholder="Paste reviewer token"
                  aria-describedby="reviewer-token-help"
                />
                <button type="submit" disabled={!tokenDraft.trim() || authBusy}>
                  {authBusy ? "Checking…" : "Connect"}
                </button>
                <small className="reviewer-auth-help" id="reviewer-token-help">
                  Use a token provisioned for your workspace. Local setup: <code>make init-local</code> in <code>platform/</code>. Kept in memory; cleared on reload.
                </small>
              </>
            )}
          </form>
          </div>
        </header>
        {authError && <div className="reviewer-auth-error" role="alert">Reviewer access: {authError}</div>}
        <article id="workspace-content" tabIndex={-1}>{children}</article>
      </main>
      <CommandPalette />
      <LineageDrawer />
    </div>
  );
}
