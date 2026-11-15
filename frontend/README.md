# Mentora — UI/UX Interactive Prototype
Performed: Le Nguyen Anh Tri (24127567) (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

> **Course:** CSC13002 - Introduction to Software Engineering (24C04)
> **Group:** 09 | **Project:** Mentora — Academic Peer Tutoring & Socratic AI Platform
> **Author:** Le Nguyen Anh Tri (24127567)
> **Tech Stack:** Next.js 16 (Turbopack) • React 19 • Tailwind CSS 4 • TypeScript • Reicon (`reicon-react`)

> **Now the real frontend.** This folder was `ui-prototype/`. Connected routes are `/booking` and `/learn`; other screens are still prototypes until their functional group is wired. Conventions: call the API through `api()` in `src/lib/api.ts`, keep per-feature types in `src/lib/<feature>-api.ts`, use Bun. Setup and run: [AGENTS.md](../AGENTS.md).

---

## PA3 implemented booking group
Performed: Le Nguyen Anh Tri (24127567) (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

`/booking` is now a real React UI connected through Next.js to the Python FastAPI backend and PostgreSQL. Start the complete stack from the repository root with `bash scripts/start_pa3.sh`. See `docs/pa3-submission/README.md` for verification and known limitations. The historical booking screenshot below is a prototype; current implementation screenshots are in `docs/analysis-and-design/screenshots/pa3/`.

Use Bun for all frontend commands. The `/pa3-prototypes?uc=UC-01&state=main` route provides PA3 basic/alternative screens for the other use cases. Those flows use local prototype interactions and do not represent implemented backend groups.

## 📸 Historical Prototype Screen Showcase
Performed: Le Nguyen Anh Tri (24127567) (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

### 1. Academic Social Feed (`/`)
Performed: Le Nguyen Anh Tri (24127567) (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex
*3-column social network layout uniting the learner identity, peer announcements, trending university courses, and Meowtor AI.*

![Academic Social Feed](screenshots/screen0_feed.png)

---

### 2. Mentor Scope Portfolio (`/profile`)
Performed: Le Nguyen Anh Tri (24127567) (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex
*LinkedIn-style mentor showcase with explicit "What I Can Teach" vs. "Strictly Out of Scope" boundaries to uphold academic integrity.*

![Mentor Scope Portfolio](screenshots/screen1_profile.png)

---

### 3. Mutual Compatibility Match Cards (`/discover`)
Performed: Le Nguyen Anh Tri (24127567) (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex
*Tinder-style swipeable discovery cards powered by Meowtor syllabus overlap score, dynamic course filters, and full keyboard navigation.*

![Mutual Compatibility Match Cards](screenshots/screen2_discover.png)

---

### 4. Smart Booking Matrix (`/booking`)
Performed: Le Nguyen Anh Tri (24127567) (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex
*Conflict-free slot reservation with real-time 10-minute hold lock and Meowtor pre-session study brief generator.*

![Smart Booking Matrix](screenshots/screen3_booking.png)

---

### 5. Live Private Study Room (`/study-room`)
Performed: Le Nguyen Anh Tri (24127567) (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex
*Split-pane collaborative workspace with 100% client-side privacy guarantee (0% audio/video recording) and synchronized Markdown/C++ scratchpad.*

![Live Private Study Room](screenshots/screen4_study_room.png)

---

### 6. Post-Session Synthesis & Flashcards (`/post-session`)
Performed: Le Nguyen Anh Tri (24127567) (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex
*Automated synthesis into core concept takeaways, 3-day adaptive spaced repetition action plan, and interactive 3D active-recall flashcards.*

![Post-Session Synthesis](screenshots/screen5_post_session.png)

---

## 🚀 Running the Prototype Locally
Performed: Le Nguyen Anh Tri (24127567) (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

```bash
# Navigate to prototype directory
cd frontend

# Install dependencies (including official Reicon SVG icons)
bun install --frozen-lockfile

# Start development server with Turbopack
bun run dev
```

Open **`http://127.0.0.1:3039`** in your browser.

---

## 🎮 Interactive Features Checklist
Performed: Le Nguyen Anh Tri (24127567) (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

| Screen | Route | Interactive Capabilities |
|:---|:---|:---|
| **Feed** | `/` | 3-column responsive layout, live post triggers, learner profile card (Anh Tri), verified scholar posts (Hao Lam) |
| **Discover** | `/discover` | Filter pills (`All`, `CS162`, `MTH251`, `CS201`, `Weekends`), keyboard shortcuts (`←` Pass, `→` Shortlist, `Space` Schedule) |
| **Profile** | `/profile` | Tabbed navigation (*Mentor Scope*, *Verified Transcripts*, *Learner Reviews*), verified badges, 5-star testimonials |
| **Booking** | `/booking` | Slot matrix selection, live 10-minute pessimistic lock countdown, Meowtor one-click topic injectors |
| **Study Room** | `/study-room` | Audio/Video toggle states, Markdown shared notepad, C++ syntax scratchpad, bookmark capture |
| **Post-Session** | `/post-session` | 3D interactive flashcard flip (Question ⇄ Answer), SM-2 rating buttons, competency endorsement toggles |
