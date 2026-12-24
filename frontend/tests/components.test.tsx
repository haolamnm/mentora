// Component tests: each component is rendered to HTML with chosen properties.
import { describe, expect, test } from "bun:test";
import { renderToStaticMarkup as html } from "react-dom/server";
import ConnectAction from "@/components/connections/ConnectAction";
import StatusBadge from "@/components/credentials/StatusBadge";
import Highlight from "@/components/discovery/Highlight";
import RelevanceMeter from "@/components/discovery/RelevanceMeter";
import TrustLadder, { TrustBadge } from "@/components/trust/TrustLadder";
import type { Connection } from "@/lib/connection-api";
import type { MentorResult } from "@/lib/discovery-api";

describe("ConnectAction", () => {
  const mentor = { id: "mentor-1", name: "Hao Lam (demo)" };
  const show = (status?: string) => html(
    <ConnectAction mentor={mentor as never} connection={status ? { id: "c1", status, mentor } as unknown as Connection : undefined}
      message="" course="" onChange={() => {}} bookHref="/booking?mentor=mentor-1" />);

  test("no request yet: ask to connect", () => expect(show()).toContain("Ask to connect with Hao"));
  test("pending: a disabled button that says who is awaited", () => {
    expect(show("pending")).toContain("disabled");
    expect(show("pending")).toContain("waiting for Hao");
  });
  test("accepted: a link to book", () => expect(show("accepted")).toContain('href="/booking?mentor=mentor-1"'));
  test("declined: can ask again", () => expect(show("declined")).toContain("Ask Hao again"));
});

test("matched words are marked and HTML in a profile stays text", () => {
  const out = html(<Highlight text="AVL trees <script>alert(1)</script>" terms={["avl"]} />);
  expect(out).toMatch(/<mark[^>]*>AVL<\/mark>/);
  expect(out).not.toContain("<script>");
});

test("the relevance meter shows the total out of 100", () => {
  const match = { score: 95, label: "Profile relevance points", signals: { course_points: 60, goal_points: 25, availability_points: 10 } };
  const out = html(<RelevanceMeter match={match as MentorResult["match"]} />);
  expect(out).toContain("95");
  expect(out).toContain("width:60%");
});

test("a mentor under review is not shown as checked", () => {
  expect(html(<TrustBadge credential_status="pending" />)).toContain("Grades being checked");
  expect(html(<TrustLadder credential_status="rejected" />)).toContain("Not accepted");
  expect(html(<TrustBadge credential_status="verified" />)).toContain("Grades checked");
});

test("an unknown credential status is shown without a success colour", () => {
  expect(html(<StatusBadge status="unknown" />)).not.toContain("#1E6B45");
});
