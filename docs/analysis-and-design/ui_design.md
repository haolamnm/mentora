# UI/UX Design System & Layout Specifications
Performed: Le Nguyen Anh Tri | Reviewed: Nguyen Minh Duc | Edited: Lam Chi Hao (AI-assisted)

## Mentora - Design Tokens, Components & Screen Architecture
Performed: Le Nguyen Anh Tri | Reviewed: Nguyen Minh Duc | Edited: Lam Chi Hao (AI-assisted)

**Course:** CSC13002 - Introduction to Software Engineering (24C04)
**Version:** 2.0 (PA4) · **Date:** 2026-11-28

Section 0 describes the design system as built (pull request #120, "Study-Desk", SCRUM-95) and points to real screenshots. Sections 1–6 keep the PA2 design intent: the brand, the principles and the screen plans the implementation grew from. Where the two differ, section 0 and the use-case document describe the product; the differences are listed in §0.4.

---

## 0. Implemented design system (PA4)
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

### 0.1 Study-Desk tokens

The interface looks like a study desk: a dotted-paper canvas, dark ink text, a cobalt "pen" for actions and a yellow highlighter for the current item. The tokens live in `frontend/src/app/globals.css` (Tailwind CSS 4 `@theme`).

| Token | Value | Use |
| :--- | :--- | :--- |
| `--color-canvas` | `#F7F9FC` with a dot grid | Page background |
| `--color-surface` | `#FFFFFF` | Cards and panels |
| `--color-text-main` | `#18223B` (ink) | Body text, borders of focused cards |
| `--color-text-muted` | `#5B6680` | Secondary text |
| `--color-brand-primary` | `#2346D5` (cobalt pen) | Primary buttons, links, the offset shadow of primary cards |
| `--color-meowtor-gold` | `#FFE45C` (highlighter) | Current tab, selected slot, Meowtor accents |
| `--color-verified` / `-bg` | `#1E6B45` / `#E3F2E8` | "Grades checked", open times, success messages |
| `--color-danger` / `-bg` | `#B8322A` / `#FDECEA` | Errors, destructive actions such as Remove and End session |
| Font | Be Vietnam Pro (`--font-grotesk`) | All text; Vietnamese diacritics render correctly |

### 0.2 Shared components and states

- **App shell:** a top bar with the Meowtor logo, role-specific links (Feed, Find a mentor, Network, Sessions, Progress, Resources; Admin for administrators), the user's name, a role tag and **Sign out**. A "Skip to content" link jumps to the single `<main id="main-content">` landmark.
- **Cards:** square corners, a thin border and, for the primary card on a page, an offset cobalt shadow.
- **Loading:** shaped skeletons (`StudySkeleton`) instead of spinners.
- **Empty, error and conflict states:** every list has an empty state that says what to do next; errors show the server's message and a retry; the study room shows a conflict panel instead of overwriting.
- **Motion:** 150 ms press feedback, disabled when the user prefers reduced motion.
- **Mobile:** layouts are checked at 390 px wide without horizontal scrolling.

### 0.3 Implemented screens

| Screen | Route | Use case | Screenshot |
| :--- | :--- | :--- | :--- |
| Sign-in | `/login` | UC-01 | `screenshots/pa4/uc-01-main-sign-in.png` |
| Onboarding | `/onboarding` | UC-01 | `screenshots/pa4/uc-01-3-onboarding-role.png` |
| Discovery (Compare grid) | `/discover` | UC-02 | `screenshots/pa4/uc-02-main-results.png` |
| Discovery (One at a time) | `/discover` | UC-02 | `screenshots/pa4/uc-02-3-one-at-a-time.png` |
| Mentor profile | `/mentors/{id}` | UC-02 | `screenshots/pa4/uc-02-4-mentor-profile.png` |
| Network | `/connections` | UC-12 | `screenshots/pa4/uc-12-2-learner-network.png` |
| Booking week grid | `/booking` | UC-03 | `screenshots/pa4/uc-03-2-slot-held.png` |
| Study room | `/study-room` | UC-04, UC-13 | `screenshots/pa4/uc-04-main-study-room.png` |
| Wrap-up and revision | `/post-session` | UC-05, UC-14 | `screenshots/pa4/uc-14-main-revision.png` |
| Reviews | `/reviews` | UC-08 | `screenshots/pa4/uc-08-main-review-form.png` |
| Progress | `/progress` | UC-09 | `screenshots/pa4/uc-09-main-learner-progress.png` |
| Profile editor | `/profile` | UC-06 | `screenshots/pa4/uc-06-main-profile-editor.png` |
| Resources | `/resources` | UC-07 | `screenshots/pa4/uc-07-2-learner-library.png` |
| Admin: credentials | `/admin` | UC-10 | `screenshots/pa4/uc-10-main-credential-queue.png` |
| Admin: reports and catalogue | `/admin/resources` | UC-11 | `screenshots/pa4/uc-11-main-report-queue.png` |

![Discovery in the Study-Desk style: ranked mentor cards with fit reasons.](screenshots/pa4/uc-02-main-results.png)

*Figure 0-1. Discovery: cards, the credential badge and the highlighted current tab.*

![Booking in the Study-Desk style: the week grid, the held time and the topic panel.](screenshots/pa4/uc-03-2-slot-held.png)

*Figure 0-2. Booking: open times in green, the held time in highlighter yellow, the primary card with a cobalt shadow.*

All alternative-flow screens are embedded under their flows in `docs/requirements/use_cases.md`.

### 0.4 Differences from the PA2 design intent

| PA2 plan (sections 1–6) | As built | Reason |
| :--- | :--- | :--- |
| Video sessions | Shared notes and whiteboard only; no audio or video | Privacy and scope; learners use their own call tool if needed |
| Compatibility percentage from AI | Deterministic "Profile relevance points" with reasons | Explainable, no AI cost, never mistaken for a success probability |
| Live co-editing | Numbered versions with a conflict panel and presence | Keeps every version; no silent overwrite |
| Spaced-repetition loop and mastery dashboard | Quiz and flashcards per session; progress shows effort totals | Mastery would need validated measurement |
| Social feed (screen 0) | Questions, open times and tips in time order, without images or ranking | Keeps the feed about study and simple to moderate (UC-15) |
| Koban reputation tokens | Three-part review averages | No reward values were decided |
| WCAG 2.1 AA compliance | Labelled controls, keyboard focus, 390 px checks; no full audit | Stated as a target, not a claim |

---

## 1. Design Philosophy & Brand Identity
Performed: Le Nguyen Anh Tri | Reviewed: Nguyen Minh Duc | Edited: Lam Chi Hao (AI-assisted)

Mentora's visual design bridges the gap between **rigorous learning goals** and **approachable peer-to-peer mentorship**. Learners of all ages—from high-school students preparing for exams to professionals switching careers—often feel overwhelmed by high-friction platforms or impersonal forums. Mentora replaces anxiety with clarity, empowerment, and warmth.

### 1.1 Brand Mascot: Meowtor 🐱 (The Academic Cat Companion)
Inspired by the charisma, resourcefulness, and sharp wit of a golden-coin cat mascot (reminiscent of Meowth with an academic graduation upgrade), **Meowtor** serves as the interactive guide across the platform. Meowtor is not an intrusive AI bot that interrupts video calls; instead, Meowtor acts as an empathetic study mentor:
- **Pre-Session:** Computes mutual compatibility percentages, highlights goal alignment, and helps learners draft structured Study Briefs.
- **Post-Session:** Synthesizes raw collaborative notes into executive summaries, generates a 3-day adaptive study plan, and creates active-recall flashcards.
- **Mascot Persona:** Encouraging, witty, slightly mischievous yet academically disciplined. Meowtor's signature golden coin represents earned academic mastery and peer reputation tokens.

### 1.2 Core Design Principles
1. **Goal Clarity Over Clutter:** Interfaces prioritize high-density information (learning objectives, schedules, progress metrics) without visual noise. Generous whitespace and a disciplined 8pt grid prevent cognitive fatigue.
2. **Mutual Transparency & Trust:** Profiles clearly distinguish verified credentials from unverified self-claims. Mentors explicitly state their mentoring boundaries (*Mentoring Focus*), eliminating mismatched expectations upfront.
3. **Privacy-Preserving Assurance:** Visual cues prominently display privacy states. Learners are continuously reassured that their 1-on-1 video sessions feature **strictly zero audio/video recording or transcription eavesdropping**.
4. **Zero-Latency & High Accessibility (a11y):** All UI elements conform to **WCAG 2.1 AA** standards, featuring high contrast ratios (minimum 4.5:1 for body text), complete keyboard focusability, and lightweight rendering with zero heavy 3D assets.

---

## 2. Design Tokens & System Variables
Performed: Le Nguyen Anh Tri | Reviewed: Nguyen Minh Duc | Edited: Lam Chi Hao (AI-assisted)

Mentora leverages **Tailwind CSS 4** with CSS variable design tokens. The color scheme is intentionally **clean, bright, and friendly** for a broad learner audience (including high-school students and goal-driven learners), while still feeling trustworthy and academic. The system combines a fresh **Indigo** brand foundation with the **Meowtor Gold/Cream** mascot accents.

### 2.1 Color Palette & Contrast Tokens

| Token Name | Hex Code | RGB | Role / Usage | WCAG Contrast (vs Background) |
| :--- | :---: | :---: | :--- | :---: |
| `color-surface-canvas` | `#F9FAFB` | `249, 250, 251` | Global application canvas background | Neutral Base |
| `color-surface-card` | `#FFFFFF` | `255, 255, 255` | Elevated card surfaces, modal dialog containers | Neutral Elevated |
| `color-text-main` | `#0F172A` | `15, 23, 42` | Primary body typography, headings | 16.1:1 on white (AAA) |
| `color-text-muted` | `#475569` | `71, 85, 105` | Secondary captions, timestamps, helper text | 7.5:1 on white (AAA) |
| `color-brand-indigo` | `#4F46E5` | `79, 70, 229` | Primary brand, active states, key headers | 8.6:1 on white (AAA) |
| `color-brand-indigo-hover` | `#4338CA` | `67, 56, 202` | Primary hover/pressed state | 10.0:1 on white (AAA) |
| `color-brand-indigo-soft` | `#EEF2FF` | `238, 242, 255` | Soft brand surface, selected states | Surface tint |
| `color-brand-electric` | `#2563EB` | `37, 99, 235` | Interactive CTAs, links, focus outlines | 4.8:1 on white (AA) |
| `color-meowtor-gold` | `#FBBF24` | `251, 191, 36` | Koban gold accent, AI match %, highlight badges | 9.9:1 on midnight (AAA) |
| `color-meowtor-amber` | `#D97706` | `217, 119, 6` | Gold shadow, interactive hover on gold tokens | 4.6:1 on white (AA) |
| `color-meowtor-cream` | `#FFF7E6` | `255, 247, 230` | Meowtor card background, warm alert callouts | Surface tint |
| `color-meowtor-coral` | `#FB7185` | `251, 113, 133` | Favorite/bookmark accents, friendly highlights | Decorative / Accent |
| `color-meowtor-peach` | `#FFEDD5` | `255, 237, 213` | Soft warm surfaces for tips and prompts | Surface tint |
| `color-goal-emerald` | `#10B981` | `16, 185, 129` | Verified proof, success states, completed goals | 4.7:1 on dark / light |
| `color-goal-sky` | `#0EA5E9` | `14, 165, 233` | Study plans, roadmaps, scheduling cues | 3.9:1 on white (AA large) |
| `color-goal-violet` | `#8B5CF6` | `139, 92, 246` | Career/adaptive plan accents, AI insights | 5.9:1 on white (AA) |
| `color-status-danger` | `#EF4444` | `239, 68, 68` | Slot locked, cancel session, validation error | 4.5:1 on white (AA) |

### 2.2 Typography Tokens

The system utilizes **Inter** for clean readability across desktop and mobile screens, and **JetBrains Mono** for code snippets, LaTeX equations, and technical notations.

```
Display:         32px / 40px (Bold, tracking -0.02em)   -- Hero headlines, Match score %
Heading 1 (H1):  24px / 32px (Bold, tracking -0.015em)  -- Page titles, Modal headers
Heading 2 (H2):  18px / 26px (SemiBold)                 -- Section titles, Card headers
Heading 3 (H3):  15px / 22px (SemiBold)                 -- Sub-headers, Tab labels
Body Large:      14px / 20px (Regular & Medium)         -- Bio text, session descriptions
Body Medium:     13px / 18px (Regular)                  -- Default content, form inputs
Microcopy/Badge: 11px / 16px (Medium & SemiBold)        -- Status chips, tags, timestamps
Monospace Code:  12px / 18px (Regular, JetBrains Mono)  -- LaTeX, technical notations, code blocks
```

### 2.3 Spacing, Grid & Elevation

- **Base Unit:** 8pt grid (`4px`, `8px`, `12px`, `16px`, `24px`, `32px`, `48px`, `64px`).
- **Border Radii:**
  - `radius-sm`: `4px` (Tags, micro-badges, code blocks).
  - `radius-md`: `8px` (Inputs, buttons, dropdown menus).
  - `radius-lg`: `12px` (Cards, dialog containers, tab bars).
  - `radius-xl`: `16px` (Discovery swipe cards, Meowtor floating drawer).
  - `radius-full`: `9999px` (Avatars, pill chips, notification counters).
- **Elevation Shadows:**
  - `shadow-sm`: `0 1px 2px 0 rgba(15, 23, 42, 0.05)` (Default card state).
  - `shadow-md`: `0 4px 6px -1px rgba(15, 23, 42, 0.08), 0 2px 4px -2px rgba(15, 23, 42, 0.04)` (Hover card state).

### 2.4 Iconography System & Vector Mascot Specification

- **Icon Set — Reicon (`https://reicon.dev`):**
  - Mentora strictly adopts **Reicon** (`reicon-react`), an open-source, pixel-perfect SVG icon library handcrafted on an obsessive 24px grid.
  - Replaces all generic emojis with semantic, consistent vector primitives.
  - Visual weights: `Outline` (stroke width 1.5px) for default navigation and interactive action buttons; `Filled` for active tabs, saved bookmarks, and verified identity badges.
  - Key icon mappings:
    - *Feed / Home:* `Home`
    - *Discovery / Match Cards:* `Cards`
    - *Learner / Mentor Profile:* `User`, `Profile`
    - *Smart Booking / Calendar:* `Calendar`, `Clock`
    - *Live Study Room:* `Video`, `Mic`, `Camera`, `ScreenShare`
    - *Post-Session Synthesis:* `Flash`, `MedalStar`, `Restart`
    - *Verification & Safety:* `Verify`, `ShieldCheck`, `ShieldTick`

- **Custom Mascot Design — Meowtor AI (Zero Copyright Risk):**
  - **Plagiarism & IP Shield:** Mentora completely replaces copyrighted third-party cartoon graphics with an original, bespoke SVG vector mascot designed in-house.
  - **Visual Anatomy:**
    - *Body Canvas:* Warm cream `#FBF5E6` / `#FFFDF7` with soft ear accents.
    - *Koban Medallion:* Golden oval coin `#F59E0B` embossed with an open academic book and star emblem on the forehead, symbolizing earned academic insight.
    - *Academic Attributes:* Deep collegiate blue collar (`#1E3A8A`) and tilted mortarboard cap.
    - *Scalability:* 100% scalable SVG vector rendering (`meowtor-avatar.svg` and `meowtor.svg`) with sub-millisecond load times and zero pixelation on high-DPI displays.

---

## 3. Responsive App Shell & Navigation Architecture
Performed: Le Nguyen Anh Tri | Reviewed: Nguyen Minh Duc | Edited: Lam Chi Hao (AI-assisted)

Mentora employs an adaptive dual-mode app shell designed for learners of all ages switching seamlessly between their role as a **Learner (Mentee)** and a **Peer Mentor**.

```
+-----------------------------------------------------------------------------------+
|  [Logo: Mentora 🐱]   [Search Goals, Mentors...]   (Role: Mentee v) [Bell] [Avatar] |
+------------------+----------------------------------------------------------------+
|  [v] Discovery   |                                                                |
|  [ ] My Sessions |                     MAIN CONTENT VIEWPORT                      |
|  [ ] Chat        |                                                                |
|  [ ] Resources   |          (Renders Active Route: Discover, Profile,             |
|  [ ] Analytics   |           Study Room, Calendar, or Post-Session)               |
|                  |                                                                |
|  ----------------|                                                                |
|  [Meowtor AI v]  |                                                                |
|  "94% Match with |                                              [ Meowtor 🐱 ]    |
|   Minh Duc!"     |                                              [ Quick Dock ]    |
+------------------+----------------------------------------------------------------+
|  (c) 2026 Mentora Platform - Goal-Driven Peer Mentorship Network |
+-----------------------------------------------------------------------------------+
```

![Academic Social Feed Interface](screenshots/screen0_feed.png)

### 3.1 Navigation Framework
- **Desktop (>= 1024px):** Fixed left navigation sidebar (240px width), sticky top app bar (64px height), flexible content canvas, and a floating Meowtor AI Quick Dock in the bottom-right corner.
- **Mobile (< 768px):** Sticky top bar with logo, notifications, and profile avatar; full-width scrollable viewport; persistent 5-item bottom navigation bar:
  1. *Discover* (Compass)
  2. *Sessions* (Calendar)
  3. *Meowtor AI* (Cat mascot icon with unread badge)
  4. *Messages* (Chat bubble)
  5. *Profile* (User avatar)
- **Role Switcher Dropdown:** Positioned in the top navigation bar, allowing verified mentors to switch instantly between "Learner View" (booking mentors, studying) and "Mentor Studio" (managing open slots, reviewing learner briefs, earnings/reputation).

---

## 4. Five Core Screen Specifications & Wireframe Blueprints
Performed: Le Nguyen Anh Tri | Reviewed: Nguyen Minh Duc | Edited: Lam Chi Hao (AI-assisted)

The following 5 screens define Mentora's primary end-to-end user experience, supporting the 9 functional requirements described in the Vision Document.

### 4.1 Screen 1: Mentor Profile & Mentoring Focus (Goal-Driven Showcase)
**Purpose:** Provides a transparent, verifiable mentor profile where mentors can support **any clear learning goal** (school subjects, exam prep, study-abroad orientation, career switching, portfolio building, interview practice, etc.). Mentors write their mentoring intent in natural language, and **Meowtor AI structures it into a clear Mentoring Focus** so mentees immediately understand fit.

```
+-----------------------------------------------------------------------------------+
| [<- Back to Discovery]                                       [Bookmark] [Share]   |
| +-------------------------------------------------------------------------------+ |
| | [Avatar: 96x96]  LAM NGUYEN HOANG HAO              [VERIFIED MENTOR BADGE (V)]| |
| |                  HCMUS - Computer Science (Year 3)                            | |
| |                  Focus: CS fundamentals, exam prep, study-abroad orientation  | |
| |                  * 4.95 / 5.0 (42 sessions)  |  Reputation Rank: Top 5%       | |
| |                  Rate: 0 VND (Peer Exchange) or 50,000 VND / 60 min           | |
| +-------------------------------------------------------------------------------+ |
|                                                                                   |
| [Tab: Overview]    [Tab: Mentoring Focus]    [Tab: Verified Proof]    [Reviews]   |
| --------------------------------------------------------------------------------- |
|                                                                                   |
| +-- [MENTORING FOCUS (AI-STRUCTURED BY MEOWTOR)] -------------------------------+ |
| | Raw mentor statement (free text):                                             | |
| | "I can help students build strong CS fundamentals, prepare for Data           | |
| |  Structures exams, and also guide younger students who are exploring CS       | |
| |  as a major or considering studying abroad in Japan."                         | |
| |                                                                               | |
| | Meowtor AI extracted focus tags:                                              | |
| |   [Academic] CS162: Data Structures & Algorithms                              | |
| |   [Academic] Discrete Math foundations (logic, graphs, combinatorics)         | |
| |   [Skill] C++ / Python debugging & memory optimization                        | |
| |   [Orientation] CS major exploration for high-school students                 | |
| |   [Study Abroad] Japan study-abroad roadmap & preparation                     | |
| |                                                                               | |
| | Proficiency levels:                                                           | |
| |   * Data Structures: Advanced (Verified transcript: 9.8/10)                   | |
| |   * Study Abroad Orientation: Intermediate (Personal experience + mentoring)  | |
| +-------------------------------------------------------------------------------+ |
|                                                                                   |
| +-- [OUT OF SCOPE / BOUNDARIES] ------------------------------------------------+ |
| | [X] WILL NOT SUPPORT:                                                         | |
| |   * Machine Learning / Deep Learning project mentoring (not yet experienced)  | |
| |   * Writing entire homework assignments or graded exam take-homes             | |
| +-------------------------------------------------------------------------------+ |
|                                                                                   |
| +-- [VERIFIED PROOF & CREDENTIALS] ------------------+ +-- [SESSION AVAILABILITY] + |
| | [V] Data Structures: A+ (Official HCMUS Portal)    | | This Week: 4 slots open  | |
| | [V] Computer Systems: A  (Spring 2025)             | | Next: Fri 19:00 - 20:00  | |
| | [V] Top 10 Hackathon Finalist 2025                 | | [Book a Session Now >]   | |
| +----------------------------------------------------+ +--------------------------+ |
|                                                                                   |
| +-- [LEARNER TESTIMONIALS] -----------------------------------------------------+ |
| | "Hao explained AVL Tree rotations with ASCII visual diagrams in 20 minutes!   | |
| |  Passed my midterm with an 8.5 thanks to him." - Minh Duc (HCMUS K23)         | |
| +-------------------------------------------------------------------------------+ |
+-----------------------------------------------------------------------------------+
```

![Screen 1: Mentor Scope Portfolio](screenshots/screen1_profile.png)

#### Component & Interaction Details:
- **Goal-Agnostic Mentoring Focus:** Mentors describe what they can help with in free text (academic, exam prep, study abroad, career, skills, etc.), and Meowtor AI converts it into structured tags and categories for fast scanning.
- **Verified Proof:** Proof blocks are flexible (transcript, certificates, awards, portfolio links, work experience) instead of being limited to GPA.
- **Mentor Scope Box:** Distinct dual-column card (Emerald green for "Can Support", Slate red for "Out of Scope") to prevent scope creep and mismatched expectations.
- **Booking CTA Button:** High-contrast Meowtor Gold button fixed to viewport bottom on mobile, triggering Screen 3 (Calendar Dispatcher).

---

### 4.2 Screen 2: Discovery & Match Cards (Goal-Driven Matching)
**Purpose:** Accelerates mentor discovery through swipeable/browsable cards driven by Meowtor's goal-based compatibility algorithm. Learners can filter by any learning goal—academic subjects, exam prep, study abroad, career skills, and more.

```
+-----------------------------------------------------------------------------------+
|  DISCOVER MENTORS                      [Filters: Goal v] [Time v] [Level: All v]  |
|  Active Filters: [CS162: Data Structures x] [Weekend Available x]  (Clear All)    |
+-----------------------------------------------------------------------------------+
|                                                                                   |
|               +---------------------------------------------------+               |
|               |  [MEOWTOR COMPATIBILITY MATCH: 94% EXCELLENT!]    |               |
|               |  🐱 "Hao matches your CS162 goal & free Sat!"     |               |
|               +---------------------------------------------------+               |
|               | [Mentor Photo / Avatar]    Hao Lam (Year 3, HCMUS) |              |
|               |                            Focus: CS Fundamentals  |              |
|               | ------------------------------------------------- |              |
|               | Mentoring Focus: AVL Trees, Graphs, Exam Prep     |              |
|               | Schedule Overlap: Saturday 14:00 - 18:00 (Matches)|              |
|               | Teaching Style: Socratic questioning & live code  |              |
|               | Hourly Rate: Free Peer Credit or 50k VND / hr     |              |
|               |                                                   |              |
|               | [Badge: Fast Responder (<15m)]  [Badge: Top 5%]   |              |
|               +---------------------------------------------------+              |
|               |                                                   |              |
|               |    [ (X) Pass ]     [ (Heart) Save ]    [ (Book) Schedule ]      |
|               +---------------------------------------------------+              |
|                                                                                   |
|               [ < Previous Card ]    Card 1 of 8    [ Next Card > ]               |
+-----------------------------------------------------------------------------------+
```

![Screen 2: Mutual Compatibility Match Cards](screenshots/screen2_discover.png)

#### Component & Interaction Details:
- **Meowtor Match Ribbon:** Prominently displays the compatibility percentage with Koban gold background (`#FBBF24`), giving immediate feedback on goal alignment.
- **Goal-Based Filters:** Learners can filter by any learning objective (academic subjects, exam prep, study abroad, career skills, etc.), not just course codes.
- **Multi-Touch Gestures:** On touchscreen/mobile devices, users can swipe right to save/book, or swipe left to pass to the next card.
- **Keyboard Shortcuts:** `Left Arrow` (Pass), `Right Arrow` (Save), `Spacebar` (Quick Book).

---

### 4.3 Screen 3: Interactive Booking & Smart Calendar Dispatcher
**Purpose:** Eliminates scheduling back-and-forth through an automated slot locking matrix with integrated study brief generation.

```
+-----------------------------------------------------------------------------------+
| BOOKING SESSION WITH: Hao Lam (CS162 - Data Structures Exam Prep)                 |
+-----------------------------------------------------------------------------------+
| 1. SELECT AVAILABLE TIME SLOT (Week: Oct 19 - Oct 25, 2026)                       |
|                                                                                   |
|  Time        Mon 19     Tue 20     Wed 21     Thu 22     Fri 23     Sat 24        |
|  08:00       [ Busy ]   [ Busy ]   [      ]   [ Busy ]   [      ]   [      ]      |
|  14:00       [      ]   [ Busy ]   [      ]   [      ]   [ Busy ]   [14:00-15:00]*|
|  19:00       [19:00]*   [      ]   [19:00]*   [      ]   [19:00]*   [      ]      |
|  20:30       [      ]   [      ]   [      ]   [      ]   [      ]   [20:30-21:30]*|
|  * = Available Slot (Click to Lock)                                               |
+-----------------------------------------------------------------------------------+
| 2. LEARNER STUDY BRIEF (Assisted by Meowtor AI)                                   |
|                                                                                   |
|  Learning Goal / Topic:                                                           |
|  [ Understanding Red-Black Tree recoloring & AVL rotation cases             ]     |
|                                                                                   |
|  🐱 Meowtor Suggestion:                                                          |
|  "I noticed your midterm is in 5 days. Would you like me to attach your last      |
|   exercise sheet questions #4 and #7 to this study brief?"                        |
|  [ + Attach Suggested Notes ]   [ Upload Assignment PDF / Screenshot ]            |
+-----------------------------------------------------------------------------------+
| 3. CONFIRMATION & PLATFORM LOCK                                                   |
|  Selected: Saturday, Oct 24 @ 14:00 - 15:00 (60 mins)                             |
|  Meeting Location: Google Meet (Auto-generated secure link)                       |
|  Timer Lock: Slot held for 09:42 to prevent double-booking                        |
|                                                                                   |
|  [ Cancel ]                                       [ CONFIRM & BOOK SESSION > ]    |
+-----------------------------------------------------------------------------------+
```

![Screen 3: Smart Booking Matrix](screenshots/screen3_booking.png)

#### Component & Interaction Details:
- **Conflict-Free Slot Lock:** Once a learner clicks a slot, a 10-minute pessimistic hold lock is placed on the backend database via Supabase Row-Level Security, preventing other learners from booking the same slot simultaneously.
- **Meowtor Pre-Session Suggestion:** Analyzes the learner's selected goal/topic and suggests relevant materials to streamline preparation.
- **Instant Meeting Link:** Upon confirmation, the backend generates a Google Meet / Zoom link and dispatches calendar invitations (`.ics`) to both parties.

---

### 4.4 Screen 4: Live Private Study Room & Collaborative Workspace
**Purpose:** Provides a focused, privacy-first virtual workspace uniting video interaction with real-time shared markdown notes and code execution.

```
+-----------------------------------------------------------------------------------+
| Mentora Study Room #CS162-8821  |  Time Remaining: 38:15  |  [End Session (Red)]  |
| [PRIVACY SHIELD (V): 100% Private - Zero In-Call Audio/Video Recording Active]    |
+-----------------------------------------+-----------------------------------------+
| [VIDEO CONFERENCING PANE (50% Width)]   | [COLLABORATIVE NOTEPAD & SCRATCHPAD]    |
|                                         |                                         |
| +-------------------------------------+ | [Tab: Shared Notes]   [Tab: C++ Code]   |
| |                                     | | --------------------------------------- |
| |                                     | | # Session Topic: AVL Tree Rebalance     |
| |        [Mentor Video Feed]          | |                                         |
| |        Hao Lam (Mic: ON, Cam: ON)   | | - Problem: Height difference > 1        |
| |                                     | | - Left-Right Case requires double rot:  |
| +-------------------------------------+ |   1. Rotate left on child node          |
| +-------------------------------------+ |   2. Rotate right on parent node        |
| |                                     | |                                         |
| |        [Learner Video Feed]         | | [C++ code block]                        |
| |        Anh Tri (Mic: ON, Cam: ON)   | | Node* rotateRight(Node* y) {            |
| |                                     | |     Node* x = y->left;                  |
| +-------------------------------------+ |     y->left = x->right;                 |
|                                         | |     x->right = y;                       |
| [Mic Mute] [Cam Off] [Share Screen]     | |     return x;                           |
| [Google Meet Mirror / Popout External]  | | }                                       |
|                                         | |                                       |
+-----------------------------------------+-----------------------------------------+
| 🐱 MEOWTOR SESSION ASSISTANT (Bottom Dock)                                        |
| [ * Mark as Key Takeaway ]  [ $ Insert LaTeX Formula ]  [ ? Flag Unresolved Item ]|
| Meowtor status: "Listening to your notes only. Ready to summarize when you wrap up."|
+-----------------------------------------------------------------------------------+
```

![Screen 4: Private Study Room](screenshots/screen4_study_room.png)

#### Component & Interaction Details:
- **Privacy Shield Header:** Explicit green banner assuring users of complete call confidentiality. Video and audio stream peer-to-peer or via Google Meet without backend ingestion.
- **Collaborative Markdown Editor:** Instant two-way synchronization via lightweight Operational Transformation or WebSocket events.
- **Quick-Tagging Actions:** Learners can click "*Mark as Key Takeaway*" to instruct Meowtor which paragraphs to prioritize for the post-session flashcards.

---

### 4.5 Screen 5: Post-Session Synthesis & Adaptive Study Dashboard
**Purpose:** Converts session notes into permanent learning assets immediately following session completion, delivering Meowtor's core post-session value.

```
+-----------------------------------------------------------------------------------+
| SESSION WRAP-UP COMPLETE! (Oct 24, 2026 - CS162: AVL Trees with Hao Lam)         |
+-----------------------------------------------------------------------------------+
|                                                                                   |
| +-- [1. MEOWTOR AI EXECUTIVE SUMMARY] ------------------------------------------+ |
| | 🐱 "Great session! You mastered Left-Right and Right-Left AVL rotations.      | |
| |  Key Takeaways:                                                               | |
| |  1. Balance Factor = Height(Left) - Height(Right). Valid values: {-1, 0, 1}.   | |
| |  2. Double rotation is mandatory when grandchild insertion sign differs.      | |
| |  [Download Summary PDF]   [Export to Markdown]                                | |
| +-------------------------------------------------------------------------------+ |
|                                                                                   |
| +-- [2. 3-DAY ADAPTIVE ACTION PLAN] --------------------------------------------+ |
| | [Day 1 - Tomorrow] : Re-code `rotateRight` from memory without looking.       | |
| | [Day 2 - Tuesday]  : Solve LeetCode #110 (Balanced Binary Tree).              | |
| | [Day 3 - Thursday] : Self-quiz with the 4 generated active-recall flashcards. | |
| +-------------------------------------------------------------------------------+ |
|                                                                                   |
| +-- [3. ACTIVE-RECALL FLASHCARDS (Card 1 of 4)] -------------------------------+ |
| | +---------------------------------------------------------------------------+ | |
| | | QUESTION: When is a Left-Right (LR) rotation required in an AVL Tree?     | | |
| | |                                                                           | | |
| | | [ CLICK CARD TO FLIP / REVEAL ANSWER ]                                    | | |
| | +---------------------------------------------------------------------------+ | |
| | Self-Rating:  [ [1] Hard - Review Soon ]   [ [2] Good ]   [ [3] Easy - Mastered]|
| +-------------------------------------------------------------------------------+ |
|                                                                                   |
| +-- [4. PEER RATING & REPUTATION FEEDBACK] -------------------------------------+ |
| | Rate Hao Lam: [ * ] [ * ] [ * ] [ * ] [ * ]  (5.0 Stars)                      | |
| | Multi-Dimensional Endorsement: [V] Clear Explanations  [V] Patient  [V] On Time | |
| | [ Submit Rating & Return to Dashboard > ]                                     | |
| +-------------------------------------------------------------------------------+ |
+-----------------------------------------------------------------------------------+
```

![Screen 5: Post-Session Synthesis](screenshots/screen5_post_session.png)

#### Component & Interaction Details:
- **Interactive Flashcard Carousel:** Clicking the card flips it with a smooth 3D CSS transition (`transform: rotateY(180deg)`), revealing the answer and algorithm diagram.
- **Adaptive Spaced Repetition Scheduling:** Rating buttons (Hard, Good, Easy) adjust the next review date in the learner's study calendar.
- **Multi-Dimensional Peer Review:** Learners rate specific competencies (clarity, patience, punctuality), feeding the mentor's verified reputation badges.

---

## 5. User Interaction Flows & State Transitions
Performed: Le Nguyen Anh Tri | Reviewed: Nguyen Minh Duc | Edited: Lam Chi Hao (AI-assisted)

The following Mermaid diagrams illustrate the key state transitions and interactions across the 5 core screens.

### 5.1 Discovery to Booking Lock State Machine

```mermaid
stateDiagram-v2
    [*] --> BrowseCards: Learner enters Discovery (Screen 2)
    BrowseCards --> FilterApplied: Select goal or schedule filter
    FilterApplied --> BrowseCards: Results updated
    BrowseCards --> ViewProfile: Click Mentor Card (Screen 1)
    ViewProfile --> CalendarDispatcher: Click "Book a Session" (Screen 3)
    BrowseCards --> CalendarDispatcher: Quick Book from Card

    state CalendarDispatcher {
        [*] --> SelectSlot: View weekly availability matrix
        SelectSlot --> SlotLocked: Click open slot (10m Pessimistic Hold)
        SlotLocked --> FillBrief: Complete Study Brief & Meowtor suggestions
        FillBrief --> Confirmed: Click "Confirm & Book"
        SlotLocked --> Expired: Timer exceeds 10 minutes
        Expired --> SelectSlot: Lock released to other learners
    }

    Confirmed --> StudyRoomReady: Calendar invite & Meet link dispatched
    StudyRoomReady --> [*]
```

### 5.2 Live Study Session & Post-Session Synthesis Workflow

```mermaid
flowchart TD
    subgraph S1 ["1. Join Session"]
        A["Learner and Mentor Join Study Room<br>(Via verified booking link)"] --> B["Distraction-Free Environment<br>(Zero server-side audio recording)"]
    end

    subgraph S2 ["2. Live Co-Authoring"]
        B --> C["Realtime Note Sync<br>(Types questions and notes)"]
        B --> D["Live Workspace Interaction<br>(Edits code and marks key takeaways)"]
    end

    subgraph S3 ["3. AI Synthesis"]
        C --> E["Learner Clicks End Session<br>(Dispatches collaborative notes)"]
        D --> E
        E --> F["Meowtor AI Engine<br>(LLM Model Synthesis)"]
        F --> G["Generates 3-Day Adaptive Plan<br>and 4 Active-Recall Flashcards"]
    end

    subgraph S4 ["4. Post-Session Review"]
        G --> H["Render Post-Session Dashboard<br>(Screen 5)"]
        H --> I["Learner Tests Flashcards<br>and Submits Mentor Rating"]
    end
```

### 5.3 Active-Recall Spaced Repetition Loop

```mermaid
flowchart LR
    Card["Flashcard Rendered<br>(Screen 5)"] --> Flip["Learner Clicks<br>to Flip Card"]
    Flip --> Rate{"Self Assessment<br>Rating"}
    Rate -- "1. Hard" --> D1["Reschedule in<br>24 Hours"]
    Rate -- "2. Good" --> D2["Reschedule in<br>3 Days"]
    Rate -- "3. Easy" --> D3["Reschedule in<br>7 Days"]
    D1 --> Mastery["Mastery Progress Bar Updated"]
    D2 --> Mastery
    D3 --> Mastery
```

---

## 6. Accessibility (a11y) & Usability Standards
Performed: Le Nguyen Anh Tri | Reviewed: Nguyen Minh Duc | Edited: Lam Chi Hao (AI-assisted)

Mentora is designed to ensure equitable access for all learners, regardless of age, educational background, device capabilities, or visual impairments.

### 6.1 WCAG 2.1 AA Compliance Checklist
- **Color Contrast:** All body text meets or exceeds a **4.5:1** contrast ratio against backgrounds. Large headings and interactive button labels meet or exceed **3:1**.
- **Non-Color Dependent Indicators:** Verification status is never communicated solely by color; emerald badges are paired with checkmark icons `(V)` and text labels ("Verified"). Error fields display both red borders and explicit error descriptions.
- **Touch Target Sizing:** All interactive buttons, navigation icons, and calendar slot chips maintain a minimum clickable area of **44x44 CSS pixels** on mobile and tablet viewports.
- **Keyboard Navigation & Focus Rings:** Every interactive element is accessible via standard `Tab` and `Shift+Tab` keystrokes. Focused elements display a high-contrast electric blue ring (`outline: 2px solid #2563EB; outline-offset: 2px;`).
- **Screen Reader Support (ARIA):** Modals, match cards, and calendar grids include explicit ARIA roles (`role="dialog"`, `aria-live="polite"` for Meowtor synthesis streaming, `aria-expanded` for accordion drawers).

### 6.2 Low-Bandwidth & Device Performance Optimization
- **Zero Heavy Assets:** Mentora avoids resource-intensive 3D WebGL mascots or bloated animations that drain device batteries. Meowtor is rendered via lightweight vector SVGs and clean CSS transitions.
- **Edge-First Font Loading:** `Inter` and `JetBrains Mono` are preloaded via Cloudflare Edge CDN with `font-display: swap`, ensuring instant text rendering without layout shifts (CLS < 0.05).
- **Responsive Breakpoint Matrix:**
  - `sm` (Mobile portrait): `640px`
  - `md` (Tablet portrait): `768px`
  - `lg` (Laptop / Desktop): `1024px`
  - `xl` (Wide desktop): `1280px`
