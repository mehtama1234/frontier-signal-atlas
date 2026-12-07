"use client";

import React, { type ErrorInfo, type ReactNode } from "react";

export interface PanelBoundaryProps {
  title: string;
  mode?: "editor" | "board";
  stillWorks?: string;
  onError?: (error: Error, info: ErrorInfo) => void;
  children?: ReactNode;
}

interface State {
  error: Error | null;
}

export class PanelBoundary extends React.Component<PanelBoundaryProps, State> {
  state: State = { error: null };

  static getDerivedStateFromError(error: Error): State {
    return { error };
  }

  componentDidCatch(error: Error, info: ErrorInfo) {
    this.props.onError?.(error, info);
  }

  render() {
    if (this.state.error) {
      return (
        <section className="panel" role="alert" aria-label={`${this.props.title} error boundary`}>
          <h2>{this.props.title} unavailable</h2>
          <p className="muted">{this.state.error.message}</p>
          {this.props.stillWorks && <p className="muted">{this.props.stillWorks}</p>}
          <button type="button" onClick={() => this.setState({ error: null })}>
            Retry workspace
          </button>
        </section>
      );
    }
    return this.props.children ?? null;
  }
}
