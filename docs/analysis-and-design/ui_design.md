# UI/UX Design System & Layout Specifications
## Mentora - Design Tokens, Components & Screen Architecture

**Course:** CSC13002 - Introduction to Software Engineering (24C04)  
**Author:** Tri Le  
**Review:** Hao Lam  
**Edit:** Duc Nguyen, Dat Nguyen  
**Version:** 1.1  
**Date:** 2026-10-15  

---

## 1. Design Philosophy & Brand Identity
*Author: Tri Le | Review: Hao Lam | Edit: Duc Nguyen*

Mentora's visual design bridges the gap between **rigorous university academics** and **approachable peer-to-peer collaboration**. Students navigating rigorous university coursework often feel overwhelmed by high-friction platforms or impersonal forums. Mentora replaces anxiety with clarity, empowerment, and warmth.

### 1.1 Brand Mascot: Meowtor 🐱 (The Academic Cat Companion)
Inspired by the charisma, resourcefulness, and sharp wit of a golden-coin cat mascot (reminiscent of Meowth with an academic graduation upgrade), **Meowtor** serves as the interactive guide across the platform. Meowtor is not an intrusive AI bot that interrupts video calls; instead, Meowtor acts as an empathetic study mentor:
- **Pre-Session:** Computes mutual compatibility percentages, highlights syllabus overlap, and helps mentees draft structured Study Briefs.
- **Post-Session:** Synthesizes raw collaborative notes into executive summaries, generates a 3-day adaptive study plan, and creates active-recall flashcards.
- **Mascot Persona:** Encouraging, witty, slightly mischievous yet academically disciplined. Meowtor's signature golden coin represents earned academic mastery and peer reputation tokens.

### 1.2 Core Design Principles
1. **Academic Clarity Over Clutter:** Interfaces prioritize high-density information (syllabi, schedules, formula notation) without visual noise. Generous whitespace and a disciplined 8pt grid prevent cognitive fatigue.
2. **Mutual Transparency & Trust:** Profiles clearly distinguish verified student credentials from unverified self-claims. Mentors explicitly state their teaching boundaries (*Mentor Scope*), eliminating mismatched expectations upfront.
3. **Privacy-Preserving Assurance:** Visual cues prominently display privacy states. Students are continuously reassured that their 1-on-1 video sessions feature **strictly zero audio/video recording or transcription eavesdropping**.
4. **Zero-Latency & High Accessibility (a11y):** All UI elements conform to **WCAG 2.1 AA** standards, featuring high contrast ratios (minimum 4.5:1 for body text), complete keyboard focusability, and lightweight rendering with zero heavy 3D assets.

---

## 2. Design Tokens & System Variables
*Author: Tri Le | Review: Hao Lam | Edit: Dat Nguyen*

Mentora leverages **Tailwind CSS 4** with CSS variable design tokens. The color scheme harmonizes Mentora's primary Academic Midnight Navy with the Meowtor mascot palette: Warm Cream, Koban Gold, Tawny Ochre, and Iris Blue.

### 2.1 Color Palette & Contrast Tokens

| Token Name | Hex Code | RGB | Role / Usage | WCAG Contrast (vs Background) |
| :--- | :---: | :---: | :--- | :---: |
| `color-brand-midnight` | `#0F172A` | `15, 23, 42` | Primary dark background, high-contrast headings | 15.8:1 on light canvas (AAA) |
| `color-brand-indigo` | `#1E3A8A` | `30, 58, 138` | Primary academic brand, active states, key headers | 9.2:1 on light canvas (AAA) |
| `color-brand-electric` | `#2563EB` | `37, 99, 235` | Interactive CTAs, text hyperlinks, focus outlines | 4.8:1 on white (AA) |
| `color-meowtor-gold` | `#F59E0B` | `245, 158, 11` | Koban gold coin accent, AI match %, highlight badges | 8.4:1 on midnight (AAA) |
| `color-meowtor-amber` | `#D97706` | `217, 119, 6` | Gold shadow, interactive hover on gold tokens | 4.6:1 on white (AA) |
| `color-meowtor-cream` | `#FBF5E6` | `251, 245, 230` | Meowtor body card background, warm alert callouts | Surface tint (AA) |
| `color-meowtor-tawny` | `#92400E` | `146, 64, 14` | Mascot tail accent, warm borders, mentor badges | 6.8:1 on cream (AAA) |
| `color-meowtor-coral` | `#FDA4AF` | `253, 164, 175` | Inner ear blush, favorite bookmark heart fills | Decorative / Accent |
| `color-surface-canvas` | `#F8FAFC` | `248, 250, 252` | Global application canvas background | Neutral Base |
| `color-surface-card` | `#FFFFFF` | `255, 255, 255` | Elevated card surfaces, modal dialog containers | Neutral Elevated |
| `color-text-main` | `#1E293B` | `30, 41, 59` | Primary body typography, table contents | 12.6:1 on white (AAA) |
| `color-text-muted` | `#64748B` | `100, 116, 139` | Secondary captions, timestamps, disabled labels | 4.6:1 on white (AA) |
| `color-status-success` | `#10B981` | `16, 185, 129` | Verified badge, slot available, grade A proof | 4.7:1 on dark / light |
| `color-status-danger` | `#EF4444` | `239, 68, 68` | Slot locked, cancel session, validation error | 4.5:1 on white (AA) |

### 2.2 Typography Tokens

The system utilizes **Inter** for clean readability across desktop and mobile screens, and **JetBrains Mono** for code snippets, LaTeX equations, and course codes.

```
Display:         32px / 40px (Bold, tracking -0.02em)   -- Hero headlines, Match score %
Heading 1 (H1):  24px / 32px (Bold, tracking -0.015em)  -- Page titles, Modal headers
Heading 2 (H2):  18px / 26px (SemiBold)                 -- Section titles, Card headers
Heading 3 (H3):  15px / 22px (SemiBold)                 -- Sub-headers, Tab labels
Body Large:      14px / 20px (Regular & Medium)         -- Bio text, session descriptions
Body Medium:     13px / 18px (Regular)                  -- Default content, form inputs
Microcopy/Badge: 11px / 16px (Medium & SemiBold)        -- Status chips, tags, timestamps
Monospace Code:  12px / 18px (Regular, JetBrains Mono)  -- LaTeX, course codes, code blocks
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
  - `shadow-lg`: `0 10px 15px -3px rgba(15, 23, 42, 0.1), 0 4px 6px -4px rgba(15, 23, 42, 0.05)` (Active modals, Meowtor dock).

---

## 3. Responsive App Shell & Navigation Architecture
*Author: Tri Le | Review: Hao Lam | Edit: Duc Nguyen*

Mentora employs an adaptive dual-mode app shell designed for university students switching seamlessly between their role as a **Learner (Mentee)** and a **Peer Mentor**.

```
+-----------------------------------------------------------------------------------+
|  [Logo: Mentora 🐱]   [Search Courses, Tutors...]   (Role: Mentee v) [Bell] [Avatar] |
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
|  (c) 2026 Mentora Platform - High-Performance Zero-Cost Student Mentorship Network |
+-----------------------------------------------------------------------------------+
```

### 3.1 Navigation Framework
- **Desktop (>= 1024px):** Fixed left navigation sidebar (240px width), sticky top app bar (64px height), flexible content canvas, and a floating Meowtor AI Quick Dock in the bottom-right corner.
- **Mobile (< 768px):** Sticky top bar with logo, notifications, and profile avatar; full-width scrollable viewport; persistent 5-item bottom navigation bar:
  1. *Discover* (Compass)
  2. *Sessions* (Calendar)
  3. *Meowtor AI* (Cat mascot icon with unread badge)
  4. *Messages* (Chat bubble)
  5. *Profile* (User avatar)
- **Role Switcher Dropdown:** Positioned in the top navigation bar, allowing verified mentors to switch instantly between "Student View" (booking tutors, studying) and "Mentor Studio" (managing open slots, reviewing student briefs, earnings/reputation).

---

## 4. Five Core Screen Specifications & Wireframe Blueprints
*Author: Tri Le | Review: Hao Lam | Edit: Dat Nguyen*

The following 5 screens define Mentora's primary end-to-end user experience, supporting the 9 functional requirements described in the Vision Document.

### 4.1 Screen 1: Academic Profile & Mentor Portfolio (LinkedIn-Style Showcase)
**Purpose:** Provides a transparent, verifiable academic portfolio where peer mentors showcase verified university grades, student badges, and explicitly declare their teaching boundaries (*Mentor Scope*).

```
+-----------------------------------------------------------------------------------+
| [<- Back to Discovery]                                       [Bookmark] [Share]   |
| +-------------------------------------------------------------------------------+ |
| | [Avatar: 96x96]  LAM NGUYEN HOANG HAO              [VERIFIED TUTOR BADGE (V)] | |
| |                  HCMUS - Computer Science (Year 3)  GPA: 3.82 / 4.0           | |
| |                  * 4.95 / 5.0 (42 sessions)  |  Reputation Rank: Top 5%       | |
| |                  Rate: 0 VND (Peer Exchange) or 50,000 VND / 60 min           | |
| +-------------------------------------------------------------------------------+ |
|                                                                                   |
| [Tab: Overview]    [Tab: Scope & Subjects]    [Tab: Verified Badges]    [Reviews] |
| --------------------------------------------------------------------------------- |
|                                                                                   |
| +-- [MENTOR SCOPE (Teaching Boundaries)] ---------------------------------------+ |
| | [V] CAN TEACH:                                                                | |
| |   * CS162: Data Structures & Algorithms (Grade: 9.8/10 - Verified Transcript)  | |
| |   * MTH251: Discrete Mathematics (Logic, Graph Theory, Combinatorics)          | |
| |   * C++ / Python Pointer Debugging & Memory Optimization                      | |
| | [X] WILL NOT TEACH / OUT OF SCOPE:                                            | |
| |   * Machine Learning / Deep Learning courses (Not yet completed)              | |
| |   * Writing entire homework assignments or graded exam take-homes             | |
| +-------------------------------------------------------------------------------+ |
|                                                                                   |
| +-- [VERIFIED TRANSCRIPT BADGES] ------------------+ +-- [SESSION AVAILABILITY] + |
| | [V] Data Structures: A+ (Official HCMUS Portal)  | | This Week: 4 slots open  | |
| | [V] Computer Systems: A  (Spring 2025)           | | Next: Fri 19:00 - 20:00  | |
| | [V] Top 10 Hackathon Finalist 2025               | | [Book a Session Now >]   | |
| +--------------------------------------------------+ +--------------------------+ |
|                                                                                   |
| +-- [STUDENT TESTIMONIALS] -----------------------------------------------------+ |
| | "Hao explained AVL Tree rotations with ASCII visual diagrams in 20 minutes!   | |
| |  Passed my midterm with an 8.5 thanks to him." - Minh Duc (HCMUS K23)         | |
| +-------------------------------------------------------------------------------+ |
+-----------------------------------------------------------------------------------+
```

#### Component & Interaction Details:
- **Verified Badges:** Highlighted with emerald green border and checkmark; hovering triggers a tooltip showing verification timestamp and institution issuer.
- **Mentor Scope Box:** Distinct dual-column card (Emerald green for "Can Teach", Slate red for "Out of Scope") to prevent scope creep and academic integrity violations.
- **Booking CTA Button:** High-contrast Meowtor Gold button fixed to viewport bottom on mobile, triggering Screen 3 (Calendar Dispatcher).

---

### 4.2 Screen 2: Discovery & Match Cards (Tinder-Style Mutual Matching)
**Purpose:** Accelerates tutor discovery through swipeable/browsable cards driven by Meowtor's mutual compatibility algorithm.

```
+-----------------------------------------------------------------------------------+
|  DISCOVER MENTORS                      [Filters: Course v] [Time v] [Uni: All v]  |
|  Active Filters: [CS162: Data Structures x] [Available Weekend x]  (Clear All)    |
+-----------------------------------------------------------------------------------+
|                                                                                   |
|               +---------------------------------------------------+               |
|               |  [MEOWTOR COMPATIBILITY MATCH: 94% EXCELLENT!]    |               |
|               |  🐱 "Hao matches your CS162 syllabus & free Sat!" |               |
|               +---------------------------------------------------+               |
|               | [Mentor Photo / Avatar]    Hao Lam (Year 3, HCMUS) |              |
|               |                            GPA: 3.82 | A+ in CS162 |              |
|               | ------------------------------------------------- |              |
|               | Key Strengths: AVL Trees, Graphs, Complexity O(n) |              |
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

#### Component & Interaction Details:
- **Meowtor Match Ribbon:** Prominently displays the compatibility percentage with Koban gold background (`#F59E0B`), giving immediate feedback on syllabus fit.
- **Multi-Touch Gestures:** On touchscreen/mobile devices, users can swipe right to save/book, or swipe left to pass to the next card.
- **Keyboard Shortcuts:** `Left Arrow` (Pass), `Right Arrow` (Save), `Spacebar` (Quick Book).

---

### 4.3 Screen 3: Interactive Booking & Smart Calendar Dispatcher
**Purpose:** Eliminates scheduling back-and-forth through an automated slot locking matrix with integrated study brief generation.

```
+-----------------------------------------------------------------------------------+
| BOOKING SESSION WITH: Hao Lam (CS162 - Data Structures)                           |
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
| 2. MENTEE STUDY BRIEF (Assisted by Meowtor AI)                                    |
|                                                                                   |
|  Topic / Question:                                                                |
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

#### Component & Interaction Details:
- **Conflict-Free Slot Lock:** Once a mentee clicks a slot, a 10-minute pessimistic hold lock is placed on the backend database via Supabase Row-Level Security, preventing other students from booking the same slot simultaneously.
- **Meowtor Pre-Session Suggestion:** Analyzes the student's selected topic and suggests relevant syllabus questions to streamline preparation.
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
| |        [Mentee Video Feed]          | | ```cpp                                  |
| |        Anh Tri (Mic: ON, Cam: ON)   | | Node* rotateRight(Node* y) {            |
| |                                     | |     Node* x = y->left;                  |
| +-------------------------------------+ |     y->left = x->right;                 |
|                                         | |     x->right = y;                       |
| [Mic Mute] [Cam Off] [Share Screen]     | |     return x;                           |
| [Google Meet Mirror / Popout External]  | | }                                       |
|                                         | | ```                                   |
+-----------------------------------------+-----------------------------------------+
| 🐱 MEOWTOR SESSION ASSISTANT (Bottom Dock)                                        |
| [ * Mark as Key Takeaway ]  [ $ Insert LaTeX Formula ]  [ ? Flag Unresolved Item ]|
| Meowtor status: "Listening to your notes only. Ready to summarize when you wrap up."|
+-----------------------------------------------------------------------------------+
```

#### Component & Interaction Details:
- **Privacy Shield Header:** Explicit green banner assuring users of complete call confidentiality. Video and audio stream peer-to-peer or via Google Meet without backend ingestion.
- **Collaborative Markdown Editor:** Instant two-way synchronization via lightweight Operational Transformation or WebSocket events.
- **Quick-Tagging Actions:** Mentees can click "*Mark as Key Takeaway*" to instruct Meowtor which paragraphs to prioritize for the post-session flashcards.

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

#### Component & Interaction Details:
- **Interactive Flashcard Carousel:** Clicking the card flips it with a smooth 3D CSS transition (`transform: rotateY(180deg)`), revealing the answer and algorithm diagram.
- **Adaptive Spaced Repetition Scheduling:** Rating buttons (Hard, Good, Easy) adjust the next review date in the student's study calendar.
- **Multi-Dimensional Peer Review:** Mentees rate specific competencies (clarity, patience, punctuality), feeding the tutor's verified reputation badges.

---

## 5. User Interaction Flows & State Transitions
*Author: Tri Le | Review: Hao Lam | Edit: Duc Nguyen*

The following Mermaid diagrams illustrate the key state transitions and interactions across the 5 core screens.

### 5.1 Discovery to Booking Lock State Machine

```mermaid
stateDiagram-v2
    [*] --> BrowseCards: Mentee enters Discovery (Screen 2)
    BrowseCards --> FilterApplied: Select course code or schedule filter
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
        Expired --> SelectSlot: Lock released to other students
    }
    
    Confirmed --> StudyRoomReady: Calendar invite & Meet link dispatched
    StudyRoomReady --> [*]
```

### 5.2 Live Study Session & Post-Session Synthesis Workflow

```mermaid
sequenceDiagram
    autonumber
    actor Mentee as Student (Mentee)
    actor Mentor as Peer Mentor
    participant Room as Study Room UI (Screen 4)
    participant Engine as Realtime Note Sync
    participant AI as Meowtor AI Engine (Gemini)
    participant Dashboard as Post-Session Dashboard (Screen 5)

    Mentee->>Room: Join Study Room via verified link
    Mentor->>Room: Join Study Room via verified link
    Note over Room: P2P Video Call active (Google Meet)<br/>Zero server-side audio recording
    Mentee->>Engine: Types question & notes into shared scratchpad
    Mentor->>Engine: Live edits C++ code & marks key takeaways
    Mentee->>Room: Clicks "End Session"
    Room->>AI: Dispatches finalized collaborative markdown notes
    AI->>AI: Synthesizes core takeaways (Gemini Flash)
    AI->>AI: Generates 3-day adaptive plan & 4 flashcards
    AI->>Dashboard: Renders Post-Session Dashboard (Screen 5)
    Mentee->>Dashboard: Reviews summary & tests active-recall cards
    Mentee->>Dashboard: Submits multi-dimensional rating for Mentor
```

### 5.3 Active-Recall Spaced Repetition Loop

```mermaid
flowchart LR
    Card["Flashcard Rendered<br>(Screen 5)"] --> Flip["Student Clicks<br>to Flip Card"]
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
*Author: Tri Le | Review: Hao Lam | Edit: Dat Nguyen*

Mentora is designed to ensure equitable access for all university students, regardless of device capabilities or visual impairments.

### 6.1 WCAG 2.1 AA Compliance Checklist
- **Color Contrast:** All body text meets or exceeds a **4.5:1** contrast ratio against backgrounds. Large headings and interactive button labels meet or exceed **3:1**.
- **Non-Color Dependent Indicators:** Verification status is never communicated solely by color; emerald badges are paired with checkmark icons `(V)` and text labels ("Verified"). Error fields display both red borders and explicit error descriptions.
- **Touch Target Sizing:** All interactive buttons, navigation icons, and calendar slot chips maintain a minimum clickable area of **44x44 CSS pixels** on mobile and tablet viewports.
- **Keyboard Navigation & Focus Rings:** Every interactive element is accessible via standard `Tab` and `Shift+Tab` keystrokes. Focused elements display a high-contrast electric blue ring (`outline: 2px solid #2563EB; outline-offset: 2px;`).
- **Screen Reader Support (ARIA):** Modals, match cards, and calendar grids include explicit ARIA roles (`role="dialog"`, `aria-live="polite"` for Meowtor synthesis streaming, `aria-expanded` for accordion drawers).

### 6.2 Low-Bandwidth & Device Performance Optimization
- **Zero Heavy Assets:** Mentora avoids resource-intensive 3D WebGL mascots or bloated animations that drain student phone batteries. Meowtor is rendered via lightweight vector SVGs and clean CSS transitions.
- **Edge-First Font Loading:** `Inter` and `JetBrains Mono` are preloaded via Cloudflare Edge CDN with `font-display: swap`, ensuring instant text rendering without layout shifts (CLS < 0.05).
- **Responsive Breakpoint Matrix:**
  - `sm` (Mobile portrait): `640px`
  - `md` (Tablet portrait): `768px`
  - `lg` (Laptop / Desktop): `1024px`
  - `xl` (Wide desktop): `1280px`
