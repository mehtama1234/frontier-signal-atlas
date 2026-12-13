"use client";

import { useMemo, useState } from "react";
import { CoverageMatrixSheet } from "../../components/floor/CoverageMatrixSheet";
import { EvidenceRegisterSheet } from "../../components/floor/EvidenceRegisterSheet";
import {
  CONSTELLATION,
  EVIDENCE_REGISTER,
  LANDSCAPE,
  computeHardwareBudget,
} from "../../components/floor/floorData";
import {
  HardwareBudgetSimulator,
  type SimulatorState,
} from "../../components/floor/HardwareBudgetSimulator";
import { PlatformFloorSheet } from "../../components/floor/PlatformFloorSheet";

export default function FloorClientPage() {
  const [simState, setSimState] = useState<SimulatorState>({
    simParamsB: 70,
    simBits: 4,
    simContextK: 32,
    simBatch: 16,
    simHw: "h100_sxm_80gb",
  });

  const simCalc = useMemo(
    () =>
      computeHardwareBudget(
        simState.simParamsB,
        simState.simBits,
        simState.simContextK,
        simState.simBatch,
        simState.simHw,
      ),
    [simState],
  );

  const exportDrawingSetJson = () => {
    const snapshot = {
      sheet_set: "FSA-000..FSA-003",
      claims_allowed: false,
      constellation: CONSTELLATION.summary,
      landscape: LANDSCAPE.summary,
      simulator_state: { ...simState, ...simCalc },
      evidence_register: EVIDENCE_REGISTER,
    };
    const blob = new Blob([JSON.stringify(snapshot, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "signal-desk-platform-drawing-set.json";
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="s2s-platform-floor" data-testid="s2s-platform-floor-page">
      <PlatformFloorSheet onExportSpecJson={exportDrawingSetJson} />
      <CoverageMatrixSheet />
      <HardwareBudgetSimulator state={simState} onChange={setSimState} />
      <EvidenceRegisterSheet />
    </div>
  );
}
