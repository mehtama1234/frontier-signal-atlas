import { describe, expect, it } from "vitest";
import fs from "fs";
import path from "path";

const DATA_DIR = path.resolve(__dirname, "../../data");
const BANNED = /\b(revolutionary|paradigm shift|holistic|unlocks|seamless|game[- ]changer|disruptive|cutting[- ]edge)\b/i;
const CIRCULAR = /\b(more robust|more efficient|works better|better performance|higher accuracy|more scalable)\b/i;

describe("First-Principles Whitepapers & Conference Slide Decks Contract", () => {
  it("ships 9 evidence-pinned whitepapers (1 master + 8 pillars) with 5 Whys and zero cliches", () => {
    const raw = JSON.parse(fs.readFileSync(path.join(DATA_DIR, "whitepapers.json"), "utf-8"));
    expect(raw.whitepapers).toHaveLength(9);

    let coveredTrends = 0;
    for (const wp of raw.whitepapers) {
      expect(wp.review_status).toBe("draft_awaiting_meaning_review");
      expect(wp.claims_allowed).toBe(false);
      expect(wp.five_whys).toHaveLength(5);
      expect(wp.sources.length).toBeGreaterThan(0);
      for (const s of wp.sources) {
        expect(s.sha256).toMatch(/^[a-f0-9]{64}$/);
      }
      for (const txt of [
        wp.plain_language_brief,
        wp.why_it_is_a_problem,
        wp.why_it_is_challenging,
        wp.why_sota_works,
      ]) {
        expect(txt).not.toMatch(BANNED);
        expect(txt).not.toMatch(CIRCULAR);
      }
      expect(wp.outlook_3_to_5_years).toBeTruthy();
      expect(wp.commercial_opportunities).toBeTruthy();
      for (const txt of [
        ...Object.values(wp.outlook_3_to_5_years as Record<string, string>),
        ...Object.values(wp.commercial_opportunities as Record<string, string>),
      ]) {
        expect(txt.length).toBeGreaterThan(20);
        expect(txt).not.toMatch(BANNED);
        expect(txt).not.toMatch(CIRCULAR);
      }
      if (wp.code !== "WP-00") {
        coveredTrends += (wp.trends ?? []).length;
      }
    }
    expect(coveredTrends).toBe(94);
  });

  it("ships 8 conference, investor & startup landscape slide decks (99 slides total) with speaker notes", () => {
    const raw = JSON.parse(fs.readFileSync(path.join(DATA_DIR, "decks.json"), "utf-8"));
    expect(raw.decks).toHaveLength(8);
    const totalSlides = raw.decks.reduce((acc: number, d: { slide_count: number }) => acc + d.slide_count, 0);
    expect(totalSlides).toBe(99);

    for (const d of raw.decks) {
      expect(d.review_status).toBe("draft_awaiting_meaning_review");
      expect(d.claims_allowed).toBe(false);
      for (const s of d.slides) {
        expect(s.speaker_notes.trim().length).toBeGreaterThan(15);
        expect(`${s.title} ${s.subtitle} ${s.bullets.join(" ")}`).not.toMatch(BANNED);
      }
    }
  });

  it("ships 7/7 passing standalone Platform OS prototypes across all 5 North Stars with SHA-256 receipts", () => {
    const raw = JSON.parse(fs.readFileSync(path.join(DATA_DIR, "prototype-results.json"), "utf-8"));
    expect(raw.prototype_count).toBe(7);
    expect(raw.passed).toBe(7);
    expect(raw.north_stars_covered).toHaveLength(5);
    expect(raw.claims_allowed).toBe(false);
    for (const p of raw.prototypes) {
      expect(p.status).toBe("PASS");
      expect(p.receipt_sha256).toMatch(/^[a-f0-9]{16}$/);
    }
  });
});
