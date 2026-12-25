import React from "react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import EnterpriseConsole from "../../app/enterprise/EnterpriseConsole";

describe("EnterpriseConsole", () => {
  beforeEach(() => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockRejectedValue(new Error("Network offline in test"))
    );
  });

  afterEach(() => {
    cleanup();
    vi.unstubAllGlobals();
  });

  it("renders offline demo fallback, honest external gates (pending_external), and quota bar", async () => {
    render(<EnterpriseConsole />);

    expect(
      await screen.findByTestId("enterprise-offline-banner")
    ).toBeTruthy();
    expect(screen.getByText(/Offline \/ Demo Preview/i)).toBeTruthy();

    // Verify all 3 external gates are explicitly pending_external
    const gate1 = screen.getByTestId("gate-card-gate_1_gpu_hardware_evidence");
    const gate2 = screen.getByTestId("gate-card-gate_2_oidc_sso_identity");
    const gate3 = screen.getByTestId("gate-card-gate_3_human_meaning_review");
    expect(gate1.textContent).toContain("pending_external");
    expect(gate2.textContent).toContain("pending_external");
    expect(gate3.textContent).toContain("pending_external");

    // Quota progressbar is rendered
    const bar = screen.getByRole("progressbar", { name: /Plan quota usage/i });
    expect(bar).toBeTruthy();
  });

  it("supports creating an org, issuing a one-time API key, revoking it, and exporting a signed audit bundle", async () => {
    render(<EnterpriseConsole />);
    await screen.findByTestId("enterprise-offline-banner");

    // Create new org
    fireEvent.change(screen.getByPlaceholderText(/Helios Research Labs/i), {
      target: { value: "Quantum Frontier Inc" },
    });
    fireEvent.change(screen.getByPlaceholderText(/ops@company\.com/i), {
      target: { value: "secops@quantum.example.com" },
    });
    fireEvent.click(screen.getByRole("button", { name: /Create Organization/i }));

    expect(
      await screen.findByText(/Created demo organization "Quantum Frontier Inc"/i)
    ).toBeTruthy();

    // Issue scoped API key
    fireEvent.change(screen.getByPlaceholderText(/CI Audit Workflow/i), {
      target: { value: "Compliance Runner" },
    });
    fireEvent.click(screen.getByRole("button", { name: /Issue API Key/i }));

    const keyBanner = await screen.findByTestId("one-time-key-banner");
    expect(keyBanner.textContent).toContain("One-Time API Key");
    const keyVal = screen.getByTestId("one-time-key-value").textContent ?? "";
    expect(keyVal.startsWith("fsa_live_")).toBe(true);

    // Revoke the newly issued key
    fireEvent.click(screen.getByRole("button", { name: /^Revoke$/i }));
    expect(await screen.findByText(/Revoked key/i)).toBeTruthy();

    // Export signed audit bundle
    fireEvent.click(
      screen.getByRole("button", { name: /Download Signed Audit Bundle/i })
    );
    await waitFor(() => {
      expect(screen.getByText(/bundle_sha256:/i)).toBeTruthy();
    });
  });
});
