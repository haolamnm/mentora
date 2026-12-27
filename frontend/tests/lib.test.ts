// Unit and property tests of the browser-side rules (no network, no browser).
import { describe, expect, test } from "bun:test";
import fc from "fast-check";
import { minutesOf, offsetFromHold, sessionPhase } from "@/lib/booking-api";
import { hasFilters, queryFromSearch, queryToParams } from "@/lib/discovery-api";
import { fold, wordsFromNeed } from "@/lib/fit-reasons";
import { addTags, learnerDestination, looksLikeCourse, splitHelpTags, TAG_LIMIT, validateNeed, validateWho } from "@/lib/onboarding";
import { homeFor, loginHref, safeNext } from "@/lib/session";
import { trustLevel } from "@/lib/trust";

const HOME = "https://mentora.example";

describe("where a session is listed", () => {
  const at = Date.parse("2026-12-28T07:00:00Z");
  const session = (from: number, completed = false) => ({
    starts_at: new Date(at + from * 60_000).toISOString(), ends_at: new Date(at + (from + 60) * 60_000).toISOString(), completed,
  });
  test("follows the clock, with the room open 15 minutes early", () => {
    expect(sessionPhase(session(16), at)).toBe("upcoming");
    expect(sessionPhase(session(15), at)).toBe("now");
    expect(sessionPhase(session(-59), at)).toBe("now");
    expect(sessionPhase(session(-61), at)).toBe("past");
  });
  test("an ended session is past, even before its booked time", () => {
    expect(sessionPhase(session(600, true), at)).toBe("past");
    expect(sessionPhase(session(-10, true), at)).toBe("past");
  });
});

describe("return address after sign-in", () => {
  test("keeps an internal address and refuses the known external forms", () => {
    expect(safeNext("/booking?course=cs162")).toBe("/booking?course=cs162");
    for (const bad of [null, "", "https://evil.example", "//evil.example", "/\\evil.example", "/login", "/api/logout"]) {
      expect(safeNext(bad)).toBe("/discover");
    }
  });

  test("never leaves Mentora, whatever the address contains", () => {
    const nasty = fc.array(fc.constantFrom("/", "\\", "\t", "\n", "\r", " ", ".", "@", ":", "evil.example"), { maxLength: 8 }).map(parts => "/" + parts.join(""));
    fc.assert(fc.property(fc.oneof(nasty, fc.string()), value => {
      let target: URL;
      try { target = new URL(safeNext(value), HOME); } catch { return; }
      expect(target.origin).toBe(HOME);
    }), { numRuns: 5000 });
  });

  test("the sign-in link carries the address and the reason", () => {
    expect(loginHref("/booking", "expired")).toBe("/login?next=%2Fbooking&reason=expired");
  });
});

test("each role has its own home page", () => {
  const home = (role: "learner" | "mentor" | "admin") => homeFor({ id: "x", name: "X", role });
  expect([home("learner"), home("mentor"), home("admin")]).toEqual(["/discover", "/booking", "/admin"]);
});

describe("onboarding", () => {
  test("a display name has 1 to 80 characters", () => {
    const error = (display_name: string) => validateWho({ role: "learner", display_name }).display_name;
    expect(error("   ")).toBeDefined();
    expect(error("A")).toBeUndefined();
    expect(error("a".repeat(80))).toBeUndefined();
    expect(error("a".repeat(81))).toBeDefined();
  });

  test("only learner and mentor can be chosen", () => {
    expect(validateWho({ role: "admin", display_name: "An" }).role).toBeDefined();
  });

  test("a need has at most 500 characters", () => {
    expect(validateNeed("a".repeat(500))).toEqual({});
    expect(validateNeed("a".repeat(501)).need).toBeDefined();
  });

  test("course codes are separated from topics", () => {
    expect(splitHelpTags(["cs 162", "AVL trees", " ", "MTH251"])).toEqual({ courses: ["CS162", "MTH251"], subjects: ["AVL trees"] });
    expect(looksLikeCourse("IELTS speaking")).toBe(false);
  });

  test("tags never repeat and never exceed the limit", () => {
    fc.assert(fc.property(fc.array(fc.string(), { maxLength: 40 }), typed => {
      const tags = addTags([], typed.join(","));
      expect(tags.length).toBeLessThanOrEqual(TAG_LIMIT);
      expect(new Set(tags.map(t => t.toLowerCase())).size).toBe(tags.length);
      expect(addTags(tags, tags.join(","))).toEqual(tags);
    }));
  });

  test("the need opens in mentor search, other pages are kept", () => {
    expect(learnerDestination("/discover", "heaps", "cs162")).toBe("/discover?goal=heaps&course=CS162");
    expect(learnerDestination("/booking", "heaps", "")).toBe("/booking");
  });
});

describe("mentor search", () => {
  test("a search survives the trip through the address bar", () => {
    const word = fc.string().map(s => s.trim());
    fc.assert(fc.property(word, word, (course, goal) => {
      const query = { course, subject: "", level: "", goal };
      const back = queryFromSearch(`?${queryToParams(query)}`);
      expect(back.goal).toBe(goal);
      expect(back.course.toLowerCase()).toBe(course.toLowerCase());
    }));
    expect(hasFilters({ course: "", subject: "", level: "", goal: "" })).toBe(false);
  });

  test("Vietnamese words match with and without accents", () => {
    expect(fold("Cây")).toBe("cay");
    expect(fold("đồ")).toBe("do");
    expect(wordsFromNeed(["cay"], "cây AVL")).toEqual(["cây"]);
  });
});

describe("trust level", () => {
  const level = (credential_status: string, review_count = 0, overall = 0) => trustLevel({ credential_status, review_count, overall });
  test("changes exactly at the published limits", () => {
    expect(level("verified")).toBe(1);
    expect([level("verified", 2, 5), level("verified", 3, 3.9), level("verified", 3, 4)]).toEqual([1, 1, 2]);
    expect([level("verified", 9, 5), level("verified", 10, 4.4), level("verified", 10, 4.5)]).toEqual([2, 2, 3]);
  });
  test("reviews alone never make an unchecked mentor trusted", () => {
    fc.assert(fc.property(fc.constantFrom("unverified", "pending", "rejected"), fc.nat(500), fc.float({ min: 0, max: 5, noNaN: true }),
      (status, count, average) => { expect(level(status, count, average)).toBe(0); }));
  });
});

describe("booking times", () => {
  test("the length is computed from start and end", () => {
    expect(minutesOf({ starts_at: "2027-01-04T10:00:00Z", ends_at: "2027-01-04T11:30:00Z" })).toBe(90);
  });
  test("the countdown follows the server clock, not a wrong computer clock", () => {
    const now = Date.parse("2027-01-04T10:00:00Z");
    expect(offsetFromHold("2027-01-04T10:15:00Z", now)).toBe(5 * 60_000);
  });
});
