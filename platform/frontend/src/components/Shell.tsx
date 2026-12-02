"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  Activity,
  Orbit,
  Layers3,
  FlaskConical,
  Workflow,
  Cpu,
  PanelsTopLeft,
} from "lucide-react";
import { useData } from "../lib/api";
const nav = [
  ["/", "Decision desk", PanelsTopLeft],
  ["/overview", "Overview", Orbit],
  ["/atlas", "AtlasOS", Layers3],
  ["/labs", "Phase labs", FlaskConical],
  ["/agents", "AgentOS", Workflow],
  ["/fabric", "FabricOS", Cpu],
] as const;
export default function Shell({ children }: { children: React.ReactNode }) {
  const path = usePathname(),
    { data, error } = useData<{ status: string }>("/health");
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
        <header>
          Workspace <span>/</span> {nav.find(([url]) => url === path)?.[1]}
        </header>
        <article>{children}</article>
      </main>
    </div>
  );
}
