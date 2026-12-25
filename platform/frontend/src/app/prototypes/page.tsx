import fs from "fs";
import path from "path";
import PrototypesClientPage, { type PrototypePayload } from "./ClientPage";

export const metadata = {
  title: "Platform Prototypes · Frontier Signal Studio",
  description:
    "7 standalone executable Python reference prototypes spanning all 5 Platform OS Core Product Goals with live browser sandboxes and verified source fingerprint receipts.",
};

export default function PrototypesPage() {
  const dataPath = path.join(process.cwd(), "src", "data", "prototype-results.json");
  const payload: PrototypePayload = JSON.parse(fs.readFileSync(dataPath, "utf-8"));
  return <PrototypesClientPage payload={payload} />;
}
