"use client";
import { useState } from "react";
import { request } from "../lib/api";

export type CostInputs = {
  session_id: string;
  rate_source: string;
  hourly_wage_usd: number | null;
  cpu_hour_usd: number | null;
};
type Amount = {
  items: number;
  human_accepted_answerable: number;
  interruptions?: number;
  paused_seconds?: number;
  human_seconds: { verify: number; correct: number; escalate: number };
  cost_per_accepted_answerable: number | null;
};
export type CostReceipt = {
  session_id: string;
  reviewer: string;
  rate_source: string;
  policies: Record<"candidate" | "baseline", Amount>;
  lower_cost: boolean;
};
export function CostTable({ value }: { value: CostReceipt }) {
  return <section>
    <p>Timed by {value.reviewer} · {value.rate_source}</p>
    <table><thead><tr><th>Policy</th><th>Accepted answerable</th><th>Verification s</th><th>Correction s</th><th>Escalation s</th><th>Pauses</th><th>Paused s (excluded)</th><th>USD per accepted answerable</th></tr></thead>
      <tbody>{(["baseline","candidate"] as const).map(policy=>{
        const row=value.policies[policy];
        return <tr key={policy}><td>{policy}</td><td>{row.human_accepted_answerable}</td>
          <td>{row.human_seconds.verify.toFixed(1)}</td><td>{row.human_seconds.correct.toFixed(1)}</td>
          <td>{row.human_seconds.escalate.toFixed(1)}</td><td>{row.interruptions ?? "Unknown"}</td><td>{row.paused_seconds?.toFixed(1) ?? "Unknown"}</td><td>{row.cost_per_accepted_answerable?.toFixed(4) ?? "Unknown"}</td></tr>;
      })}</tbody></table>
  </section>;
}
export type CostPreview = { inputs: CostInputs; receipt: CostReceipt };
export function ReviewCosts({runId, preview, setPreview}: {
  runId: string; preview: CostPreview | null; setPreview: (v: CostPreview | null)=>void;
}) {
  const [error,setError]=useState(""), [busy,setBusy]=useState(false);
  return <details><summary>Attach a completed blinded timing session</summary>
    <form onChange={()=>{setPreview(null);setError("");}} onSubmit={async ev=>{
      ev.preventDefault();const form=new FormData(ev.currentTarget);
      const rate=(key:string)=>form.get(key)===""?null:Number(form.get(key));
      const inputs={session_id:String(form.get("session")).trim(),rate_source:String(form.get("source")).trim(),
        hourly_wage_usd:rate("wage"),cpu_hour_usd:rate("cpu")};
      setBusy(true);setError("");
      try{
        const receipt=await request<CostReceipt>("/decisions/extraction/runs/"+runId+"/cost-preview","POST",inputs);
        setPreview({inputs,receipt});
      }catch(e){setError(String(e));setPreview(null);}finally{setBusy(false);}
    }}>
      <fieldset disabled={busy}><label>Blinded session ID<input name="session" required/></label>
        <label>Documented reviewer USD per hour<input name="wage" type="number" min="0" step="any"/></label>
        <label>Documented USD per CPU hour<input name="cpu" type="number" min="0" step="any"/></label>
        <label>Source of rates or reason unknown<input name="source" required/></label>
        <button>Calculate review costs</button></fieldset>
    </form>
    {error && <p role="alert">{error}</p>}
    {preview && <CostTable value={preview.receipt}/>}
  </details>;
}
