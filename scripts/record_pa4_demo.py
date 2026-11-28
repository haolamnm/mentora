"""Record the PA4 demo: real browser actions in Google Chrome, narrated with ElevenLabs Adam.

    uv run --project backend python scripts/record_pa4_demo.py            # full run
    uv run --project backend python scripts/record_pa4_demo.py --silent   # rehearse, no TTS

Needs the API on MENTORA_DEMO_API (default http://127.0.0.1:8049) with MENTORA_DEMO_AUTH=1,
the production web build on MENTORA_DEMO_BASE (default http://127.0.0.1:3049) pointed at it,
a disposable database whose name ends in _demo (MENTORA_DEMO_DATABASE_URL), Google Chrome,
ffmpeg and the authenticated ElevenLabs CLI (`npx @elevenlabs/cli`). The CLI keeps its own
credentials; this script never reads or prints a key.
"""

import argparse
import hashlib
import json
import os
import re
import secrets
import shutil
import subprocess
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import quote, urlsplit

import psycopg
from playwright.sync_api import Page, expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / os.getenv("MENTORA_DEMO_OUT", "deliverables/pa4-demo")
BASE = os.getenv("MENTORA_DEMO_BASE", "http://127.0.0.1:3049")
HOSTED = "https://mentora-vn.vercel.app"
DB = os.getenv("MENTORA_DEMO_DATABASE_URL", "postgresql://postgres@127.0.0.1:55440/mentora_pa4_demo")
VOICE = "pNInz6obpgDQGcFmaJgB"  # Adam, as in the PA3 demo
MODEL = "eleven_v4"
SIZE = {"width": 1440, "height": 900}
TOPIC = "AVL rotations before Friday's exam"
NOTES = """# AVL rotations
- Balance factor = height(left) - height(right)
- Left-left case: one right rotation
- Left-right case: rotate left, then right

```cpp
Node* rotateRight(Node* y);
```"""


@dataclass(frozen=True, slots=True)
class Scene:
    title: str
    text: str


SCENES = [
    Scene("Sign in with Google", "Mentora is a peer-mentoring app. Everyone signs in with Google, so there are no passwords to manage. This is the hosted sign-in page."),
    Scene("Three-step setup", "A new account lands on a three-step setup. I choose learner, add my name and level, and say what I'm stuck on. Only the Mentora team can grant administrator rights. For this recording we use local demo accounts instead of real Google logins."),
    Scene("Role-aware access", "Navigation follows your role. Learners get mentor search. If a learner opens the admin area, they see a safe panel, and the server refuses the request anyway."),
    Scene("Need-first discovery", "Now, discovery. I write what I need in my own words. Mentora ranks mentors and explains each match: the shared course, checked grades and open time this week."),
    Scene("Compare side by side", "Compare mode puts mentors side by side, so I can weigh them at a glance."),
    Scene("A real track record", "A profile shows a headline, experience, languages and a track record counted from completed sessions, not typed in by the mentor."),
    Scene("Mentors edit their profile", "Mentors write those details themselves. Hao updates his headline and saves. After a reload, his public profile shows the change, because it is stored on the server."),
    Scene("Connect before booking", "Before booking, a learner asks to connect. Until the mentor accepts, open times stay hidden, and the server refuses a hold as well."),
    Scene("The mentor accepts", "Hao sees my request, with my topic and course, and accepts it from his network page."),
    Scene("Book the session", "Back as the learner, the open times appear. I hold a slot, add my topic and confirm. The session gets its own study room."),
    Scene("Shared notes", "This is the shared study room. Notes are written in Markdown, previewed live, and every save becomes a numbered version."),
    Scene("No lost work", "If the mentor saves while I still have unsaved edits, nothing is overwritten. Mentora warns me, and I keep my draft as the next version."),
    Scene("Whiteboard", "The whiteboard has a pen, shapes, text, sticky notes, select and move, undo and zoom. Zoom is personal; the drawing is saved with the notes."),
    Scene("Same room, same board", "When Hao opens the room, he sees the same board and the same notes."),
    Scene("Version history", "Version history lists every save, newest first, with who saved it."),
    Scene("End the session", "When the session ends, the room becomes read-only and the wrap-up page opens."),
    Scene("From PA3 to PA4", "That's PA4: Google sign-in and mentor discovery lead straight into the booking flow from PA3, and every booked session gets a shared room to study in."),
]


def run(*args: str, cwd: Path | None = None) -> str:
    return subprocess.run(args, check=True, capture_output=True, text=True, cwd=cwd).stdout


def duration(path: Path) -> float:
    return float(run("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(path)).strip())


def stamp(seconds: float) -> str:
    ms = round(seconds * 1000)
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


def speak(i: int, scene: Scene) -> Path:
    """One cached mp3 per scene text, so a re-run spends no credit on unchanged lines."""
    digest = hashlib.sha256(f"{MODEL}{VOICE}{scene.text}".encode()).hexdigest()[:10]
    mp3 = OUT / "voice" / f"{i:02}-{digest}.mp3"
    if mp3.exists():
        return mp3
    mp3.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        # The CLI writes download.mp3 into its working directory.
        run("npx", "-y", "@elevenlabs/cli@latest", "text-to-speech", "convert", "--text", scene.text,
            "--voice-id", VOICE, "--model-id", MODEL, "--output-format", "mp3_44100_128", cwd=Path(tmp))
        shutil.move(Path(tmp) / "download.mp3", mp3)
    return mp3


def reset_database() -> str:
    """Clear previous demo runs and return a one-time sign-up ticket for a new account."""
    if not urlsplit(DB).path.endswith("_demo"):
        raise RuntimeError("Refusing to touch a database whose name does not end in _demo")
    ticket = secrets.token_urlsafe(24)
    tag = secrets.token_hex(4)  # each run signs up a fresh account
    with psycopg.connect(DB, autocommit=True) as conn:
        conn.execute("DELETE FROM bookings WHERE topic=%s", (TOPIC,))
        conn.execute("DELETE FROM connections WHERE learner_id IN ('learner-tri','learner-minh')")
        conn.execute("UPDATE mentor_profiles SET headline='AVL trees and balanced BSTs, step by step' WHERE user_id='mentor-hao'")
        conn.execute(
            """INSERT INTO signup_tickets(token_hash,provider,subject,email,display_name,expires_at)
            VALUES (%s,'google',%s,%s,'An Nguyen',now()+interval '30 minutes')""",
            (hashlib.sha256(ticket.encode()).hexdigest(), "demo-" + tag, f"an.nguyen.{tag}@example.com"),
        )
    return ticket


def login(page: Page, user_id: str) -> None:
    status = page.request.post(BASE + "/api/demo/login", data={"user_id": user_id}, headers={"Origin": BASE}).status
    if status != 200:
        raise RuntimeError(f"demo login {user_id} failed: {status}")


def glide(page: Page, y: int) -> None:
    page.evaluate("y => window.scrollTo({top: y, behavior: 'smooth'})", y)
    page.wait_for_timeout(700)


def drag(page: Page, box: dict, x1: float, y1: float, x2: float, y2: float) -> None:
    page.mouse.move(box["x"] + x1, box["y"] + y1)
    page.mouse.down()
    page.mouse.move(box["x"] + x2, box["y"] + y2, steps=14)
    page.mouse.up()
    page.wait_for_timeout(250)


def record(lengths: list[float], ticket: str) -> tuple[Path, list[float]]:
    starts: list[float] = []
    state: dict[str, str] = {}
    with sync_playwright() as pw:
        # Hao's installed Google Chrome with a fresh temporary profile; never his own profile.
        browser = pw.chromium.launch(channel="chrome")
        context = browser.new_context(viewport=SIZE, record_video_dir=str(OUT / "raw"), record_video_size=SIZE)
        page = context.new_page()
        mentor_ctx = browser.new_context(viewport=SIZE)
        mentor = mentor_ctx.new_page()
        login(mentor, "mentor-hao")
        t0 = time.monotonic()

        def scene(i: int, action) -> None:
            print(f"scene {i + 1:02}: {SCENES[i].title}", flush=True)
            start = time.monotonic()
            starts.append(start - t0)
            action()
            left = lengths[i] - (time.monotonic() - start)
            if left > 0:
                page.wait_for_timeout(left * 1000)

        def hosted_login():
            page.goto(HOSTED + "/login")
            expect(page.get_by_role("button", name=re.compile("Google"))).to_be_visible(timeout=20000)

        def onboarding():
            page.goto(BASE + "/onboarding?next=%2Fdiscover&ticket=" + quote(ticket))
            page.wait_for_timeout(1500)
            page.get_by_text("I’m stuck on something").click()
            page.wait_for_timeout(1200)
            page.get_by_role("button", name="Continue").click()
            name = page.get_by_label("Display name")
            name.fill("")
            name.press_sequentially("An Nguyen", delay=60)
            page.locator('input[name="level"][value="university"]').check()
            page.wait_for_timeout(1500)
            page.get_by_role("button", name="Continue").click()
            page.locator("#field-need").press_sequentially("I keep mixing up left and right rotations in AVL trees, and my exam is on Friday.", delay=25)
            page.wait_for_timeout(1500)
            page.locator('form[data-testid="onboarding-step"] button[type="submit"]').click()
            page.wait_for_url(re.compile(r"/discover"), timeout=15000)

        def roles():
            page.wait_for_timeout(1200)
            page.goto(BASE + "/admin")
            expect(page.get_by_text("This area is for administrators")).to_be_visible()

        def discovery():
            login(page, "learner-tri")
            page.goto(BASE + "/discover")
            page.get_by_role("button", name="One at a time").click()
            page.locator("textarea").first.press_sequentially("AVL tree rotations before my exam", delay=40)
            page.get_by_role("button", name="Show my mentors").click()
            page.wait_for_timeout(1500)
            glide(page, 420)

        def compare():
            page.get_by_role("button", name="Compare").click()
            page.wait_for_timeout(800)
            glide(page, 480)
            glide(page, 820)

        def profile():
            page.goto(BASE + "/mentors/mentor-hao")
            expect(page.get_by_text("Sessions completed")).to_be_visible()
            page.wait_for_timeout(1500)
            glide(page, 380)

        def edit_profile():
            login(page, "mentor-hao")
            page.goto(BASE + "/profile")
            headline = page.get_by_label("Headline")
            headline.click()
            headline.fill("")
            headline.press_sequentially("AVL trees and rotations, drawn step by step", delay=35)
            page.get_by_role("button", name="Save profile").click()
            page.wait_for_timeout(1200)
            page.goto(BASE + "/mentors/mentor-hao")
            page.reload()
            expect(page.get_by_text("AVL trees and rotations, drawn step by step")).to_be_visible()

        def gate():
            login(page, "learner-tri")
            page.goto(BASE + "/booking?mentor=mentor-hao&course=CS162&topic=" + quote("AVL rotations"))
            gate = page.get_by_test_id("connect-gate")
            expect(gate).to_have_attribute("data-state", "none")
            expect(page.get_by_test_id("slot")).to_have_count(0)
            page.wait_for_timeout(2500)
            page.get_by_role("button", name="Ask to connect with Hao").click()
            expect(gate).to_have_attribute("data-state", "pending")

        def accept():
            login(page, "mentor-hao")
            page.goto(BASE + "/connections")
            request = page.get_by_test_id("incoming-request").filter(has_text="Anh Tri (demo)")
            expect(request).to_contain_text("AVL rotations")
            page.wait_for_timeout(1800)
            request.get_by_role("button", name="Accept").click()
            expect(page.get_by_role("status")).to_contain_text("can now see your open times")

        def book():
            login(page, "learner-tri")
            page.goto(BASE + "/booking?mentor=mentor-hao&course=CS162&topic=" + quote("AVL rotations"))
            page.locator('[data-testid="slot"][data-state="available"]').first.click()
            topic = page.get_by_label("Session topic", exact=True)
            topic.fill("")
            topic.press_sequentially(TOPIC, delay=25)
            page.get_by_role("button", name="Confirm booking").click()
            page.get_by_test_id("booking-done").get_by_role("link", name="Open the study room").click()
            page.wait_for_url(re.compile(r"/study-room\?workspace=.+"))
            state["room"] = page.url

        def notes():
            box = page.get_by_label("Shared notes", exact=True)
            page.get_by_role("heading", name="Shared notes").evaluate("el => el.scrollIntoView({block: 'start', behavior: 'smooth'})")
            page.wait_for_timeout(800)
            box.click()
            box.press_sequentially(NOTES[:60], delay=18)
            box.fill(NOTES)
            page.get_by_role("tab", name="Preview").click()
            page.wait_for_timeout(1500)
            page.get_by_role("tab", name="Write").click()
            page.get_by_role("button", name="Save", exact=True).click()
            expect(page.get_by_role("status")).to_contain_text("Saved as version 1.")

        def conflict():
            box = page.get_by_label("Shared notes", exact=True)
            box.evaluate("el => { el.focus(); el.setSelectionRange(el.value.length, el.value.length); }")
            box.press_sequentially("\n- My draft: practise the left-right case", delay=20)
            mentor.goto(state["room"])
            mentor_notes = mentor.get_by_label("Shared notes", exact=True)
            expect(mentor_notes).to_have_value(NOTES)
            mentor_notes.fill(NOTES + "\n- Mentor: check the heights after each rotation")
            mentor.get_by_role("button", name="Save", exact=True).click()
            expect(mentor.get_by_role("status")).to_contain_text("Saved as version 2.")
            expect(page.get_by_test_id("newer-version")).to_be_visible(timeout=20000)
            page.get_by_role("button", name="Save", exact=True).click()
            found = page.get_by_test_id("save-conflict")
            expect(found).to_contain_text("was saved while you were editing")
            page.wait_for_timeout(2500)
            found.get_by_role("button", name=re.compile(r"Save mine as v\d")).click()
            expect(page.get_by_role("status")).to_contain_text("Saved as version 3.")

        def whiteboard():
            wb = page.get_by_test_id("whiteboard")
            board = page.get_by_role("application", name="Whiteboard drawing area")
            board.scroll_into_view_if_needed()
            box = board.bounding_box()
            assert box
            wb.get_by_role("button", name="Pen").click()
            drag(page, box, 70, 80, 240, 170)
            wb.get_by_role("button", name="Rectangle").click()
            drag(page, box, 300, 70, 470, 180)
            wb.get_by_role("button", name="Arrow").click()
            drag(page, box, 250, 130, 295, 125)
            wb.get_by_role("button", name="Text").click()
            page.mouse.click(box["x"] + 320, box["y"] + 110)
            text = page.get_by_label("Text box text")
            text.press_sequentially("rotate right", delay=40)
            text.press("Control+Enter")
            wb.get_by_role("button", name="Sticky note").click()
            page.mouse.click(box["x"] + box["width"] * 0.62, box["y"] + box["height"] * 0.5)
            sticky_text = page.get_by_label("Sticky note text")
            sticky_text.press_sequentially("Check heights!", delay=40)
            sticky_text.press("Control+Enter")
            wb.get_by_role("button", name="Select").click()
            sticky = board.locator('[data-element-kind="sticky"]').first
            sticky.click()
            sb = sticky.bounding_box()
            assert sb
            page.mouse.move(sb["x"] + sb["width"] / 2, sb["y"] + sb["height"] / 2)
            page.mouse.down()
            page.mouse.move(sb["x"] + sb["width"] / 2 + 60, sb["y"] + sb["height"] / 2 + 30, steps=10)
            page.mouse.up()
            wb.get_by_role("button", name="Undo").click()
            page.wait_for_timeout(500)
            wb.get_by_role("button", name="Zoom in").click()
            page.wait_for_timeout(500)
            page.get_by_role("button", name="Save", exact=True).click()
            expect(page.get_by_role("status")).to_contain_text("Saved as version 4.")

        def partner():
            login(page, "mentor-hao")
            page.goto(state["room"])
            expect(page.locator('[data-element-kind="sticky"]')).to_have_count(1)
            page.get_by_role("application", name="Whiteboard drawing area").scroll_into_view_if_needed()

        def history():
            section = page.get_by_test_id("version-history")
            section.scroll_into_view_if_needed()
            expect(section).to_contain_text("4 saved")

        def complete():
            page.evaluate("window.scrollTo({top: 0, behavior: 'smooth'})")
            page.get_by_role("button", name="End session").click()
            page.get_by_test_id("confirm-complete").get_by_role("button", name="End session").click()
            page.wait_for_url(re.compile(r"/post-session\?workspace=.+"))
            page.wait_for_timeout(1500)
            page.goto(state["room"])
            expect(page.get_by_test_id("save-state")).to_have_text("Completed")

        def close():
            login(page, "learner-tri")
            page.goto(BASE + "/discover")
            page.wait_for_timeout(1000)

        actions = [hosted_login, onboarding, roles, discovery, compare, profile, edit_profile, gate, accept, book,
                   notes, conflict, whiteboard, partner, history, complete, close]
        for i, action in enumerate(actions):
            scene(i, action)
        video = page.video
        assert video
        total = time.monotonic() - t0
        context.close()
        mentor_ctx.close()
        browser.close()
        return Path(video.path()), starts + [total]


def captions(starts: list[float], lengths: list[float]) -> str:
    out, n = [], 1
    for scene, start, length in zip(SCENES, starts, lengths, strict=True):
        sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", scene.text) if s.strip()]
        chars = sum(len(s) for s in sentences)
        at = start
        for sentence in sentences:
            span = length * len(sentence) / chars
            out.append(f"{n}\n{stamp(at)} --> {stamp(at + span)}\n{sentence}\n")
            at += span
            n += 1
    return "\n".join(out)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--silent", action="store_true", help="rehearse with fixed scene lengths and no TTS")
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    print(f"narration: {sum(len(s.text) for s in SCENES)} characters", flush=True)
    voices = [] if args.silent else [speak(i, s) for i, s in enumerate(SCENES)]
    lengths = [4.0] * len(SCENES) if args.silent else [duration(v) + 0.6 for v in voices]
    raw, marks = record(lengths, reset_database())
    starts, total = marks[:-1], marks[-1]
    (OUT / "captions.srt").write_text(captions(starts, lengths), encoding="utf-8")
    if args.silent:
        print(raw, [round(s, 1) for s in starts], flush=True)
        return
    # Place each line at the moment its scene starts, so speech stays on the action.
    inputs, filters = [], []
    for i, (voice, start) in enumerate(zip(voices, starts, strict=True)):
        inputs += ["-i", str(voice)]
        ms = round(start * 1000)
        filters.append(f"[{i + 1}:a]aresample=48000,adelay={ms}|{ms}[a{i}]")
    mix = "".join(f"[a{i}]" for i in range(len(voices)))
    graph = ";".join(filters) + f";{mix}amix=inputs={len(voices)}:normalize=0[aout]"
    final = OUT / "pa4-demo.mp4"
    run("ffmpeg", "-y", "-loglevel", "error", "-i", str(raw), *inputs, "-filter_complex", graph,
        "-map", "0:v", "-map", "[aout]", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", "-t", f"{total:.2f}", str(final))
    chapters = "\n".join(f"{int(s // 60)}:{int(s % 60):02} {sc.title}" for sc, s in zip(SCENES, starts, strict=True))
    (OUT / "youtube.md").write_text(
        "# Mentora PA4 - Group 09 | Sign-in, Mentor Discovery and the Shared Study Room\n\n"
        "CSC13002 - Introduction to Software Engineering, class 24C04, Group 09. PA4 functional groups: "
        "FG1 Authentication (Google sign-in, role onboarding) and FG2 Mentor Discovery (need-first matching, "
        "profiles, connect before booking), plus FG4 Study Workspace (shared notes, whiteboard, versions). "
        "Real browser actions against the API and PostgreSQL; local demo accounts stand in for Google logins. "
        "Narration: ElevenLabs Adam.\n\n" + chapters + "\n",
        encoding="utf-8",
    )
    (OUT / "video-result.json").write_text(json.dumps({
        "duration_seconds": duration(final), "scenes": [s.title for s in SCENES],
        "starts": [round(s, 2) for s in starts], "characters": sum(len(s.text) for s in SCENES),
    }, indent=2) + "\n", encoding="utf-8")
    print(final, flush=True)


if __name__ == "__main__":
    main()
