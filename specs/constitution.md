# Project Constitution: Mentora
## Core Invariants & Governance Principles for Spec-Driven Development

**Project:** Mentora - Academic Mentorship & Collaborative Study Platform  
**Course:** CSC13002 - Introduction to Software Engineering (24C04) - Group 09  
**Author:** Hao Lam, Tri Le  
**Review:** Duc Nguyen, Dat Nguyen  
**Edit:** Duc Van  
**Version:** 1.1  
**Effective Date:** 2026-10-21 (v1.0); amended 2026-11-28 (v1.1, see §5)  
**Status:** Active Governance Baseline  

---

## 1. Foundational Intent & AI Context Filter
*Author: Hao Lam | Review: Tri Le | Edit: Duc Nguyen*

This document serves as the permanent, non-negotiable **Constitution** for Mentora under GitHub Spec Kit and Spec-Driven Development (SDD). All downstream feature specifications (`spec.md`), technical architecture plans (`plan.md`), task decompositions (`tasks.md`), and automated AI code generation must strictly conform to the constitutional boundaries defined below. Any proposed code change or pull request that violates these principles shall fail automated review.

---

## 2. Constitutional Invariants & Non-Negotiable Rules
*Author: Hao Lam, Tri Le | Review: Dat Nguyen | Edit: Duc Van*

### Principle 1: Pedagogical Primacy of the Human Peer Mentor
*Author: Lam Chi Hao | Review: Le Nguyen Anh Tri | Edit: Nguyen Minh Duc*

- **Rule 1.1:** The human peer mentor (*Gia sư*) is the sole instructional authority on Mentora. Mentors exclusively direct personalized learning roadmaps, curate authoritative course materials (past exams, verified cheat sheets), explain difficult concepts, and evaluate student mastery.
- **Rule 1.2:** The platform shall NEVER provide fully automated "AI replacement tutors" that deliver course lectures or replace human empathetic mentoring.

### Principle 2: Meowtor AI Strictly as an Active-Learning Booster & Logistics Assistant
*Author: Lam Chi Hao | Review: Nguyen Minh Duc | Edit: Le Nguyen Anh Tri*

- **Rule 2.1:** The Meowtor AI companion (powered by the LLM model) operates exclusively as an intelligent matchmaker, calendar dispatcher, and post-session study buffer.
- **Rule 2.2 (Anti-Cheating / Non-Solving Constraint):** Meowtor is strictly prohibited from generating raw, complete homework solutions, writing full academic essays, or outputting answers that facilitate academic dishonesty.
- **Rule 2.3:** Meowtor's educational role is bounded to:
  1. Evaluating semantic compatibility match scores (e.g., 94% Match) based on syllabus needs and schedule overlap.
  2. Guiding the mentee through a pre-session Study Brief to structure coursework pain points.
  3. Operating passively within the session dock (formatting LaTeX math and syntax-highlighted code).
  4. Synthesizing co-authored notes into an Executive Concept Summary, 3-Day Adaptive Study Schedule, diagnostic review quizzes (3–5 MCQs), and active-recall flashcard decks with spaced-repetition difficulty scoring (Hard, Good, Easy).

### Principle 3: Distraction-Free Two-Person Shared Academic Workspace
*Author: Le Nguyen Anh Tri | Review: Lam Chi Hao | Edit: Nguyen Pham Tuan Dat*

- **Rule 3.1:** Mentora replaces bandwidth-heavy, surveillance-style video conferencing with a focused, two-person real-time collaborative workspace.
- **Rule 3.2:** The workspace combines a zero-barrier WYSIWYG rich-text note editor (supporting dual-cursor presence, live LaTeX formulas, and syntax-highlighted code) with an integrated collaborative Whiteboard canvas (supporting stylus/touch handwriting for geometry, equations, and diagrams).
- **Rule 3.3:** Real-time text and whiteboard vector stroke synchronization must achieve sub-100ms latency under normal network conditions.
- **Rule 3.4:** No audio or video recording shall be conducted on platform servers. Student sessions remain private, focused, and free from invasive surveillance.

### Principle 4: Universal Academic Inclusivity
*Author: Nguyen Minh Duc | Review: Le Nguyen Anh Tri | Edit: Van Phu Duc*

- **Rule 4.1:** Mentora shall cater to learners across all educational stages—including secondary school (cấp 2), high school (cấp 3), university undergraduates across all faculties (Economics, Law, Humanities, Medicine, Social Sciences, STEM), and standardized test candidates (IELTS, SAT).
- **Rule 4.2:** The user interface must require zero technical markdown knowledge from beginner learners, providing intuitive WYSIWYG controls while allowing power users to leverage keyboard shortcuts.

### Principle 5: Security, Data Privacy & Zero-Cost Architecture
*Author: Nguyen Pham Tuan Dat, Van Phu Duc | Review: Lam Chi Hao | Edit: Le Nguyen Anh Tri*

- **Rule 5.1:** All student session notes, study briefs, direct messages, and booking records must be protected by PostgreSQL Row-Level Security (RLS) policies. No user may read another user's private session data without explicit mutual room enrollment.
- **Rule 5.2:** Zero personal student notes or identifiable academic data shall be fed into public model training corpuses.
- **Rule 5.3:** System architecture must keep operating costs at $0/month for student maintenance by staying within the free tiers of Vercel (web and API) and Supabase (PostgreSQL, Auth, Storage, Realtime). Paid AI calls run only server-side, rate-limited per workspace, and the product keeps working when the AI is unavailable.

---

## 3. Technology Stack Boundaries
*Author: Hao Lam | Review: Duc Nguyen | Edit: Tri Le*

- **Frontend:** Next.js 16 (App Router), React 19, TypeScript 5, Tailwind CSS 4, built with Bun.
- **Backend Services:** Python FastAPI REST API with Pydantic validation and psycopg, deployed as a Vercel Python service next to the web app.
- **Database & Auth:** Supabase PostgreSQL with strict Row-Level Security (RLS) policies; Google sign-in through Supabase Auth (no passwords stored).
- **Collaboration:** Versioned saves with conflict detection (HTTP 409) and polling for shared notes and the whiteboard; Supabase Realtime only for focus-room presence. Simultaneous co-editing (CRDT) is out of scope.
- **AI Engine:** Google Gemini behind a server-side Adapter (`backend/mentora/ai/adapter.py`) with structured JSON output validation; keys never reach the browser.

---

## 4. Governance & Amendment Protocol
*Author: Hao Lam, Tri Le | Review: Dat Nguyen, Duc Van | Edit: Duc Nguyen*

- This Constitution supersedes all individual component designs or ad-hoc prompt experiments.
- Amendments require unanimous approval by all 5 members of Group 09 (Lam Chi Hao, Nguyen Pham Tuan Dat, Nguyen Minh Duc, Van Phu Duc, Le Nguyen Anh Tri) and must be documented in the repository via a formal pull request.

---

## 5. Amendment record
*Author: Lam Chi Hao (AI-assisted) | Review: Le Nguyen Anh Tri, Nguyen Minh Duc, Nguyen Pham Tuan Dat, Van Phu Duc | Edit: Lam Chi Hao (AI-assisted)*

- **v1.1 (2026-11-28):** §3 and Rule 5.3 now describe the stack the team actually built and deployed in Sprint 4: Vercel instead of Cloudflare Pages/Workers, Supabase Storage instead of Cloudflare R2, versioned saves with conflict detection instead of WebSocket/CRDT, and Gemini behind a server-side adapter instead of an edge proxy. Principles 1–5 are unchanged. Per §4 the amendment takes effect when all five members have approved its pull request.
