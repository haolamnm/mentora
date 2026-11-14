# Mentora PA3 — Run and submit
Performed: Mentora team (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

Source attribution retained from the prior version: Author: Codex assisting Hao Lam | Reviewer: pending team review | Editor: Codex

## Delivered functional group
Performed: Mentora team (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

Source attribution retained from the prior version: Author: Codex assisting Hao Lam | Reviewer: pending team review | Editor: Codex

Session Booking & Availability implements the local UC-03 vertical slice: mentor availability, learner slot selection, ten-minute hold, study brief, persisted confirmation, booking history, calendar-file download and learner cancellation. The React/Next.js interface calls Python FastAPI through a same-origin rewrite; PostgreSQL stores the data. Database locks and a unique index prevent conflicting confirmations. Row-level policies and API ownership checks protect private bookings.

Demo account selection uses synthetic identities and an HTTP-only cookie. It is a local development substitute for Google OAuth. It does not verify a real person's identity. No Google Meet link, email, external calendar synchronization, payment or LLM response is generated. The calendar download is an ICS file. Other product flows are prototypes unless explicitly identified as implemented.

## Start locally
Performed: Mentora team (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

Source attribution retained from the prior version: Author: Codex assisting Hao Lam | Reviewer: pending team review | Editor: Codex

Prerequisites: Bun 1.4.4, uv, Node.js supported by the checked-in Next.js version, Docker running, and unused local ports 3039, 8039 and 55439. First run needs network access to obtain the pinned frontend/Python dependencies and PostgreSQL image.

From the repository root:

```bash
bash scripts/start_pa3.sh
```

Open `http://127.0.0.1:3039/booking`. Choose Anh Tri or Minh Tran to act as a learner; choose Hao Lam to publish availability or view learner bookings. All session times display Vietnam time (UTC+7). The container `mentora-pa3-db` and volume `mentora-pa3-data` retain saved records after the API stops. Ctrl+C stops the app processes; it does not delete the database volume.

The launcher binds to loopback. Its passwordless PostgreSQL configuration and synthetic sign-in are for a local rehearsal only. The API defaults to demo sign-in disabled unless `MENTORA_DEMO_AUTH=1` is supplied. A public deployment requires real authentication, database credentials and deployment review.

## Verify
Performed: Mentora team (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

Source attribution retained from the prior version: Author: Codex assisting Hao Lam | Reviewer: pending team review | Editor: Codex

With Docker/database available, from the repository root:

```bash
uv sync --project backend --frozen
uv run --project backend pytest -q backend/tests
cd ui-prototype
bun install --frozen-lockfile
bun run build
```

API integration tests use a separate database named `mentora_pa3_test`; they do not reset the saved demo bookings. Test details and actual browser/video results belong in [verification.md](verification.md). A successful build alone does not prove end-to-end behavior.

Spec Kit feature specification, plan and tasks are in `src/specs/001-session-booking/`. These are the feature's actual implementation records. They do not represent a historical automated slash-command run.

## Rehearse the demo
Performed: Mentora team (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

Source attribution retained from the prior version: Author: Codex assisting Hao Lam | Reviewer: pending team review | Editor: Codex

1. Select a learner account and choose an available slot.
2. Check the real hold countdown, enter a topic and confirm.
3. Refresh the page and verify the confirmed session remains visible.
4. Download the calendar file.
5. Switch to the other learner and verify the first learner's bookings are private.
6. Switch back, cancel the booking, and verify the slot becomes available.
7. Select the mentor account and publish a future non-overlapping availability slot.

The standalone narrated MP4 is available locally at `deliverables/pa3-demo/mentora-pa3-demo.mp4`. The video was uploaded to YouTube as Unlisted and the Studio UI confirmed publication: [Watch the PA3 demo](https://youtu.be/tdtqLa71HCs). The actual URL is saved in `youtube-url.txt`. The MP4 has ElevenLabs Adam English narration and captions. The submission ZIP includes the YouTube link, narration and captions; it omits the standalone MP4 to stay below 20,000,000 bytes. Source code, Markdown/PDF documents and screenshots remain included. To create a separate full archive with the MP4, run `python3 scripts/package_pa3.py --include-video`; it writes `PA3-Group09-with-video.zip`.

## Package and submit
Performed: Mentora team (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

Source attribution retained from the prior version: Author: Codex assisting Hao Lam | Reviewer: pending team review | Editor: Codex

Generate and inspect the required Markdown-to-PDF exports before packaging. From the repository root:

```bash
python3 scripts/package_pa3.py
```

The result is `dist/PA3-Group09.zip`, containing one `PA3-Group09/` directory, an exported Git log and a package audit. Dependencies, caches, real environment files, build output and unrelated deliverables are excluded. Run `python3 scripts/package_pa3.py --strict` for a gate that refuses to label a package complete while required files, PDFs, current Jira evidence or the YouTube URL are missing.

Before course submission, follow [requirements-audit.md](requirements-audit.md) and [process-evidence.md](process-evidence.md). Team review, actual PA2 TA feedback, actual current-sprint meetings/Jira evidence, the YouTube upload and the final course upload require their own evidence; implementation artifacts do not substitute for them.
