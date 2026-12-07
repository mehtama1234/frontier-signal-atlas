"use client";

import { Component, type ErrorInfo, type ReactNode } from "react";

interface Props {
  workspaceName: string;
  children: ReactNode;
}

interface State {
  hasError: boolean;
  errorMessage: string;
}

export class WorkspaceErrorBoundary extends Component<Props, State> {
  state: State = { hasError: false, errorMessage: "" };

  static getDerivedStateFromError(error: Error): State {
    return {
      hasError: true,
      errorMessage: error.message || "Unexpected rendering error in this workspace.",
    };
  }

  componentDidCatch(error: Error, info: ErrorInfo) {
    console.error(`[SignalDesk:${this.props.workspaceName}]`, error, info.componentStack);
  }

  componentDidUpdate(prevProps: Props) {
    if (prevProps.workspaceName !== this.props.workspaceName && this.state.hasError) {
      this.setState({ hasError: false, errorMessage: "" });
    }
  }

  render() {
    if (this.state.hasError) {
      return (
        <section className="panel workspace-recovery" role="alert" data-testid="workspace-error-boundary">
          <h2>Workspace recovery required ({this.props.workspaceName})</h2>
          <p className="muted">
            This workspace encountered a client error while rendering. Other workspaces remain available.
          </p>
          <pre className="mono">{this.state.errorMessage}</pre>
          <button
            type="button"
            className="btn-inline"
            onClick={() => this.setState({ hasError: false, errorMessage: "" })}
          >
            Reset workspace
          </button>
        </section>
      );
    }
    return this.props.children;
  }
}
