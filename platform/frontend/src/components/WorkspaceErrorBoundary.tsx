"use client";

import type { ReactNode } from "react";
import { PanelBoundary, type PanelBoundaryProps } from "@mehtama1234/signal-desk-ui/editor";

interface Props {
  workspaceName: string;
  children: ReactNode;
}

export function WorkspaceErrorBoundary({ workspaceName, children }: Props) {
  return (
    <div data-testid="workspace-error-boundary">
      <PanelBoundary
        key={workspaceName}
        title={workspaceName}
        mode="editor"
        stillWorks="Other Signal-Desk Studio workspaces and RooflineOS links remain available."
        onError={(error, info) => {
          console.error(`[SignalDesk:${workspaceName}]`, error, info.componentStack);
        }}
      >
        {children as unknown as PanelBoundaryProps["children"]}
      </PanelBoundary>
    </div>
  );
}
