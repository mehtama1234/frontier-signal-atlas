import EnterpriseConsole from "./EnterpriseConsole";

export const metadata = {
  title: "Enterprise Control Plane · Signal-Desk Studio",
  description:
    "Organization provisioning, scoped API keys stored with a verified source fingerprint, quota metering, signed audit bundles, and honest external readiness gates.",
};

export default function EnterprisePage() {
  return <EnterpriseConsole />;
}
