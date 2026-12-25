"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useState } from "react";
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
  BookOpen,
  BookMarked,
  Network,
  Sliders,
  Search,
  Compass,
  Sparkles,
  FileText,
  Presentation,
  ShieldCheck,
  Users,
  Rocket,
} from "lucide-react";
import type { LucideIcon } from "lucide-react";
import { clearReviewerToken, request, setReviewerToken, useData } from "../lib/api";
import CommandPalette, { ROOFLINEOS_ORIGIN } from "./CommandPalette";
import LineageDrawer from "./LineageDrawer";
import { WorkspaceErrorBoundary } from "./WorkspaceErrorBoundary";

type StudioTheme = "research-dark" | "research-light" | "coffee-cream" | "pitch";
const THEME_STORAGE_KEY = "signal_desk_studio_theme_v1";

type NavItem = readonly [string, string, LucideIcon];
const navGroups: { label: string; items: NavItem[] }[] = [
  {
    label: "START",
    items: [
      ["/overview", "Overview", Orbit],
      ["/floor", "Platform floor", Compass],
      ["/vision", "Visionary OS", Compass],
      ["/", "Decision desk", PanelsTopLeft],
    ],
  },
  {
    label: "RESEARCH",
    items: [
      ["/landscape", "Frontier landscape", Layers3],
      ["/radar", "Opportunity Radar & Search", Search],
      ["/startups", "Startups & Patents", Rocket],
      ["/atlas", "AtlasOS", Layers3],
      ["/sota", "Frontier Landscape", Sparkles],
      ["/studio", "Signal Desk Studio", BookOpen],
      ["/conference", "Conference", Presentation],
      ["/courses", "Course library", BookMarked],
      ["/curriculum", "Curriculum", BookMarked],
      ["/visionary", "Platform visionary", Compass],
      ["/papers", "Paper findings", BookOpen],
      ["/whitepapers", "Whitepapers", FileText],
      ["/decks", "Conference decks", Presentation],
      ["/constellation", "Constellation", Network],
      ["/evidence", "Hardware evidence", HardDrive],
      ["/blind", "Blinded review", Eye],
    ],
  },
  {
    label: "PLAN & RUN",
    items: [
      ["/fabric", "FabricOS", Cpu],
      ["/agents", "AgentOS", Workflow],
      ["/playground", "Interactive labs", Sliders],
      ["/prototypes", "OS prototypes", FlaskConical],
      ["/labs", "Phase labs", FlaskConical],
    ],
  },
  {
    label: "OPERATE",
    items: [
      ["/operations", "Operations", Gauge],
      ["/enterprise", "Enterprise Control", ShieldCheck],
      ["/community", "Community Review", Users],
    ],
  },
];
const navItems = navGroups.flatMap((group) => group.items);

const journeyStages: { step: number; label: string; href: string; external?: boolean }[] = [
  { step: 1, label: "Question", href: "/overview" },
  { step: 2, label: "Evidence", href: "/evidence" },
  { step: 3, label: "Plan & Compile", href: `${ROOFLINEOS_ORIGIN}/`, external: true },
  { step: 4, label: "Execute & Rollout", href: `${ROOFLINEOS_ORIGIN}/?tab=serving`, external: true },
  { step: 5, label: "Blind Review", href: "/blind" },
  { step: 6, label: "Audit Ledger", href: `${ROOFLINEOS_ORIGIN}/`, external: true },
];

function activeJourneyStep(path: string): number {
  if (path === "/" || path.startsWith("/overview") || path.startsWith("/vision")) return 1;
  if (path.startsWith("/sota") || path.startsWith("/studio") || path.startsWith("/conference") || path.startsWith("/atlas") || path.startsWith("/courses") || path.startsWith("/curriculum") || path.startsWith("/visionary") || path.startsWith("/papers") || path.startsWith("/constellation") || path.startsWith("/evidence") || path.startsWith("/startups")) return 2;
  if (path.startsWith("/agents") || path.startsWith("/fabric") || path.startsWith("/playground") || path.startsWith("/labs")) return 3;
  if (path.startsWith("/blind") || path.startsWith("/community")) return 5;
  if (path.startsWith("/operations") || path.startsWith("/enterprise")) return 6;
  return 1;
}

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
  const [studioTheme, setStudioTheme] = useState<StudioTheme>("research-light");

  useEffect(() => {
    try {
      const saved = (localStorage.getItem("sd-studio-theme") || localStorage.getItem(THEME_STORAGE_KEY)) as StudioTheme | null;
      if (saved === "research-dark" || saved === "research-light" || saved === "coffee-cream" || saved === "pitch") {
        setStudioTheme(saved);
      }
    } catch {
      /* ignore */
    }
  }, []);

  useEffect(() => {
    document.documentElement.setAttribute("data-theme", studioTheme);
    try {
      localStorage.setItem("sd-studio-theme", studioTheme);
      localStorage.setItem(THEME_STORAGE_KEY, studioTheme);
    } catch {
      /* ignore */
    }
  }, [studioTheme]);

  const theme = studioTheme;
  const applyTheme = (next: StudioTheme) => setStudioTheme(next);

  const currentStep = activeJourneyStep(path);
  const workspaceLabel = navItems.find(([url]) => url === path)?.[1] ?? "Workspace";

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
        <div className="sd-theme-bar" role="group" aria-label="Editorial theme switcher">
          {(
            [
              ["research-dark", "Dark"],
              ["coffee-cream", "Coffee"],
              ["research-light", "Paper"],
              ["pitch", "Pitch"],
            ] as const
          ).map(([id, label]) => (
            <button
              key={id}
              type="button"
              className={`sd-theme-btn ${theme === id ? "active" : ""}`}
              onClick={() => applyTheme(id)}
              data-testid={`theme-btn-${id}`}
            >
              {label}
            </button>
          ))}
        </div>
        <div className="health" role="status" aria-live="polite">
          <Activity size={14} />{" "}
          {data ? "API connected" : error ? "API unavailable" : "Connecting"}
        </div>
      </aside>
      <main>
        <div className="journey-bar" data-testid="atlas-platform-journey-bar" role="region" aria-label="Platform workflow and switcher">
          <div className="journey-rail" aria-label="Research-to-execution stages">
            {journeyStages.map((stage) => {
              const active = stage.step === currentStep;
              if (stage.external) {
                return (
                  <a
                    key={stage.step}
                    href={stage.href}
                    target="_blank"
                    rel="noopener noreferrer"
                    className={`journey-step ${active ? "active" : ""}`}
                  >
                    <span className="journey-num">{stage.step}</span>
                    <span>{stage.label}</span>
                  </a>
                );
              }
              return (
                <Link
                  key={stage.step}
                  href={stage.href}
                  className={`journey-step ${active ? "active" : ""}`}
                  aria-current={active ? "step" : undefined}
                >
                  <span className="journey-num">{stage.step}</span>
                  <span>{stage.label}</span>
                </Link>
              );
            })}
          </div>
          <div className="journey-actions">
            <button
              type="button"
              className="palette-trigger"
              data-testid="btn-theme-switcher"
              onClick={() =>
                setStudioTheme((prev) =>
                  prev === "research-dark" ? "research-light" : prev === "research-light" ? "pitch" : "research-dark",
                )
              }
              aria-label="Cycle Signal Desk theme"
            >
              <span>Theme: {studioTheme === "research-dark" ? "Dark" : studioTheme === "research-light" ? "Light" : "Pitch"}</span>
            </button>
            <a
              href={`${ROOFLINEOS_ORIGIN}/`}
              target="_blank"
              rel="noopener noreferrer"
              className="journey-switch"
              data-testid="link-rooflineos-platform"
            >
              RooflineOS ↗
            </a>
            <button
              type="button"
              className="palette-trigger"
              data-testid="btn-atlas-command-palette"
              onClick={() => window.dispatchEvent(new CustomEvent("signal-desk:open-command-palette"))}
              aria-label="Open command palette"
            >
              <span>Jump</span>
              <kbd>⌘K</kbd>
            </button>
          </div>
        </div>
        <header className="workspace-header">
          <div className="workspace-crumb">
            Workspace <span>/</span> {workspaceLabel}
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
                <label htmlFor="reviewer-token">Reviewer sign-in key</label>
                <input
                  id="reviewer-token"
                  type="password"
                  autoComplete="off"
                  value={tokenDraft}
                  onChange={(event) => setTokenDraft(event.target.value)}
                  placeholder="Paste reviewer sign-in key"
                  aria-describedby="reviewer-token-help"
                />
                <button type="submit" disabled={!tokenDraft.trim() || authBusy}>
                  {authBusy ? "Checking…" : "Connect"}
                </button>
                <small className="reviewer-auth-help" id="reviewer-token-help">
                  Use a sign-in key provisioned for your workspace. Local setup: <code>make init-local</code> in <code>platform/</code>. Kept in memory; cleared on reload.
                </small>
              </>
            )}
          </form>
          </div>
        </header>
        {authError && <div className="reviewer-auth-error" role="alert">Reviewer access: {authError}</div>}
        <article id="workspace-content" tabIndex={-1}>
          <WorkspaceErrorBoundary workspaceName={workspaceLabel}>{children}</WorkspaceErrorBoundary>
        </article>
      </main>
      <CommandPalette />
      <LineageDrawer />
    </div>
  );
}
