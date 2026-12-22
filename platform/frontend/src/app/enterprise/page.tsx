import EnterpriseConsole from "./EnterpriseConsole";

export const metadata = {
  title: "Enterprise Control Plane · Signal-Desk Studio",
  description:
    "Organization provisioning, SHA-256-hashed scoped API keys, quota metering, signed audit bundles, and honest external readiness gates.",
};

export default function EnterprisePage() {
  return <EnterpriseConsole />;
}
