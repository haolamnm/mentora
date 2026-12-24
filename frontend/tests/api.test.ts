// Interface tests of the HTTP client: how each kind of server answer reaches a screen.
import { afterEach, expect, test } from "bun:test";
import { api, ApiError } from "@/lib/api";

const realFetch = globalThis.fetch;
const page = { pathname: "/booking", replace(to: string) { page.sentTo = to; }, sentTo: "" };
Object.assign(globalThis, { location: page });
afterEach(() => { globalThis.fetch = realFetch; page.sentTo = ""; page.pathname = "/booking"; });

const answer = (status: number, body: unknown) => {
  globalThis.fetch = (async () => new Response(typeof body === "string" ? body : JSON.stringify(body), { status })) as unknown as typeof fetch;
};
const failure = async () => { try { await api("/x"); } catch (e) { return e as ApiError; } throw new Error("no error"); };

test("a success returns the data", async () => {
  answer(200, { id: 1 });
  expect(await api<{ id: number }>("/x")).toEqual({ id: 1 });
});

test("the three error shapes of the server become one readable error", async () => {
  answer(409, { detail: "Taken." });
  expect(await failure()).toMatchObject({ status: 409, message: "Taken." });
  answer(403, { detail: { code: "consent_required", message: "Both must agree." } });
  expect(await failure()).toMatchObject({ status: 403, code: "consent_required", message: "Both must agree." });
  answer(422, { detail: [{ msg: "Too short." }, { msg: "Too late." }] });
  expect(await failure()).toMatchObject({ status: 422, message: "Too short. Too late." });
});

test("an HTML error page does not break the screen", async () => {
  answer(502, "<html>Bad gateway</html>");
  expect(await failure()).toMatchObject({ status: 502, message: "Service unavailable. Please try again." });
});

test("no connection is reported as such", async () => {
  globalThis.fetch = (async () => { throw new TypeError("offline"); }) as unknown as typeof fetch;
  expect(await failure()).toMatchObject({ status: 0, code: "network" });
});

test("a suspension moves the person to the sign-in page, once", async () => {
  answer(403, { detail: { code: "suspended", message: "Suspended." } });
  await failure();
  expect(page.sentTo).toBe("/login?error=suspended");
  page.sentTo = ""; page.pathname = "/login";
  await failure();
  expect(page.sentTo).toBe("");
});
