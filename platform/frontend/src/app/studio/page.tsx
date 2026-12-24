import { REPO_COUNTS } from "../../lib/repoCounts";
import ClientPage from "./ClientPage";

export const metadata = {
  title: `Signal Desk Studio (${REPO_COUNTS.courseRepos} Repos) · Signal-Desk Studio`,
  description: `Interactive 3-layer MML reader, 5-rung Why-Ladder explorer, architecture canvas, XrLimit/CnBeforeAfter boards, and slide deck exporter across ${REPO_COUNTS.courseRepos} course and systems repositories.`,
};

export default function StudioPage() {
  return <ClientPage />;
}
