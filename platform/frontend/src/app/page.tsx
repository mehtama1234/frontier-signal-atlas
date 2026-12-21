import DecisionDesk from "../components/DecisionDesk";

export const metadata = {
  title: "Decision desk · Signal-Desk Studio",
  description:
    "Compare two AI models side by side on real passages, check exact file fingerprints, and record human approval before any change.",
};

export default function Page() {
  return (
    <>
      <section className="panel" aria-label="Start here guide" style={{ marginBottom: "1rem" }}>
        <div className="eyebrow">Start here · No AI background needed</div>
        <p style={{ margin: "0.35rem 0 0" }}>
          This page compares a standard AI model against a cheaper one on real text passages.
          Every quote has a tamper-proof file fingerprint, and nothing ships without human approval.
        </p>
      </section>
      <DecisionDesk />
    </>
  );
}
