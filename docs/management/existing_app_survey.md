# Mentora - Existing App Survey
## Comparative Analysis of Peer Tutoring Platforms

**Course:** CSC13002 - Introduction to Software Engineering (24C04)  
**Author:** Dat Nguyen  
**Review:** Tri Le, Hao Lam, Duc Nguyen, Duc Van  
**Edit:** Dat Nguyen, Tri Le  
**Version:** 1.2  
**Date:** 2026-10-17

## 1. Objective
*Author: Dat Nguyen | Review: Hao Lam | Edit: Duc Van*

This survey reviews five existing tutoring platforms to identify strengths, weaknesses, and interaction patterns that can be adapted into Mentora. The goal is to understand how leading learning platforms help users discover tutors, verify expertise, book sessions, and build trust before making a purchase or commitment.

## 2. Mentora Product Features
*Author: Dat Nguyen | Review: Hao Lam | Edit: Tri Le*

Mentora is designed as an academic peer tutoring platform serving learners across all levels — secondary school, high school, and university undergraduates across all faculties (Economics, Law, Medicine, Social Sciences, STEM) as well as standardized test preparation (IELTS, TOEIC) — supporting student learning through course-grounded matching, structured study sessions, and non-teaching AI active recall guidance. The core features of Mentora include:

- Meowtor-powered semantic compatibility matching based on course syllabus, learning goals, and schedule overlap (% match).
- Session booking and conflict-free calendar slot management.
- Tutor profile verification, academic transcripts, and student feedback review.
- Two-Person Shared Academic Workspace uniting zero-barrier WYSIWYG note-taking and an interactive stylus whiteboard for real-time handwriting, math derivations, and diagram sketching (replacing intrusive video calls).
- Assignment and homework delivery by mentors, with deadlines and submission tracking.
- Reminder notifications for sessions, deadlines, and learning tasks.
- Schedule planning and time management for both tutors and students.
- Meowtor AI study companion (powered by the LLM model) that supports active recall (pre-session diagnostic study briefs, session takeaways distillation, diagnostic quizzes, and spaced-repetition flashcards) while strictly never teaching in place of the mentor and never solving homework or exams.

These features are the main reference point for evaluating the existing platforms in this survey.

## 3. Surveyed Applications
*Author: Dat Nguyen | Review: Hao Lam | Edit: Duc Nguyen*

- [VietTutor](https://viettutor.vn/)
- [Gia sư Dân Trí](https://giasudantri.vn/gioi-thieu/)
- [Superprof](https://www.superprof.vn/)
- [Wyzant](https://www.wyzant.com/)
- [Preply](https://preply.com/)

## 4. Comparative Analysis
*Author: Dat Nguyen | Review: Hao Lam | Edit: Duc Van*

| App | Core positioning | Search and filtering | Booking flow | Pricing and trust | UI/UX strengths | Weaknesses for Mentora adoption |
|---|---|---|---|---|---|---|
| VietTutor | Tutor marketplace for academic subjects and skill support | Strong local search by subject and region; profile-first discovery | Simple inquiry and contact model; less streamlined for instant scheduling | Clear tutoring service packages but still local-market oriented | Easy to browse by need and qualification; familiar local market pattern | Less emphasis on automated matching and digital booking efficiency |
| Gia sư Dân Trí | Local tutoring marketplace with subject categories and tutor lists | Search by subject, grade, and area; categories are easy to navigate | Booking is often a contact-based workflow | Usually transparent pricing by subject but with more manual coordination | Very understandable for Vietnamese students and parents | Lower digital experience and weaker real-time scheduling support |
| Superprof | Global tutoring marketplace with a strong tutor-search experience | Search by subject, level, and budget with broad teacher coverage | Quick tutor inquiry and flexible scheduling model | Good trust and pricing transparency, but quality varies by tutor | Clear pricing structure, large tutor network, strong search UI | Less focused on university peer learning and course-based academic matching |
| Wyzant | Professional tutoring marketplace with strong tutor profiles and reviews | Excellent filtering by subject, price, availability, and rating | Easy scheduling and tutor matching; users can compare profiles quickly | Strong trust signals through reviews, certifications, and profiles | Very polished UX, clear profile cards, strong trust layers | Expensive; relies on video calls rather than privacy-first shared academic workspaces; lacks course-grounded curriculum tracking |
| Preply | Online language learning marketplace with strong digital booking flow | Strong subject and tutor filters; search is highly optimized for conversion | Smooth lesson booking and session management through its web and mobile apps | Clear pricing and tutor cards; more standardized and user-friendly | Excellent onboarding, responsive design, high conversion UX | Focuses mostly on language tutoring; mandatory video calling causes screen fatigue; lacks collaborative whiteboard and syllabus tracking |

### 4.1 Reference Screenshots

#### VietTutor
**Key Features**

App: [VietTutor](https://viettutor.vn/)

![VietTutor course catalog and tutoring services](../surveyed_app/viettutor/keyfeature.png)
*Figure 1. VietTutor's course catalog displays course cards, prices, and options to purchase or request a consultation. The page also links to one-to-one tutoring services.*

**User Flow Screens**

![VietTutor login and registration screen](../surveyed_app/viettutor/userflow_1.png)
*Figure 2. The account screen provides separate forms for existing users to log in and new users to register.*

![VietTutor contact information page](../surveyed_app/viettutor/userflow_2.png)
*Figure 3. The contact page introduces VietTutor's consultation service and directs families to its contact options.*

![VietTutor course detail screen](../surveyed_app/viettutor/userflow_3.png)
*Figure 4. A course detail page shows course information, a rating, price/contact details, and actions to add the course to a cart, buy it, or request consultation.*

![VietTutor consultation options](../surveyed_app/viettutor/userflow_4.png)
*Figure 5. The consultation dialog offers contact channels including Zalo, phone hotlines, and Messenger.*

*Figure 4.1: VietTutor landing interface displaying local subject categories and tutor listing cards. Users browse tutors by subject and city, but session booking relies on manual phone or message inquiries rather than automated calendar booking.*

#### Gia sư Dân Trí
**Key Features**

App: [Gia sư Dân Trí](https://giasudantri.vn/gioi-thieu/)

![Gia sư Dân Trí homepage and tutor categories](../surveyed_app/giasu/keyfeature.png)
*Figure 6. The homepage presents parent and tutor navigation, registration options, consultation contacts, and tutor categories organized by school level.*

**User Flow Screens**

![Gia sư Dân Trí tutor request form](../surveyed_app/giasu/userflow_1.png)
*Figure 7. The tutor request form collects parent and student details, learning needs, and other requirements so the service can follow up with the family.*

![Gia sư Dân Trí tutoring information article](../surveyed_app/giasu/userflow_2.png)
*Figure 8. An informational article explains the considerations for finding a tutor for a Grade 3 student and links the content to relevant grade-level categories.*

![Gia sư Dân Trí tutor qualifications and pricing](../surveyed_app/giasu/userflow_3.png)
*Figure 9. The article continues with tutor qualifications, service commitments, a tuition table, and contact information for families seeking a tutor.*

*Figure 4.2: Gia sư Dân Trí homepage showcasing grade-based and subject-based tutor directories. The platform uses a traditional agency inquiry form where students or parents submit requests for manual coordinator matching.*

#### Superprof
**Key Features**

App: [Superprof](https://www.superprof.vn/)

![Superprof tutor search and listings](../surveyed_app/superprof/keyfeature.png)
*Figure 10. The tutor-discovery page combines a subject search field and subject shortcuts with tutor cards showing profiles, ratings, and hourly prices.*

**User Flow Screens**

![Superprof tutor search results](../surveyed_app/superprof/userflow_1.png)
*Figure 11. Search results for Chinese tutors show tutor cards with location, teaching format, ratings, and price information.*

![Superprof tutor profile](../surveyed_app/superprof/userflow_2.png)
*Figure 12. A tutor profile presents the teacher's experience, course details, teaching format, rate, reviews, and a contact action.*

![Superprof lesson request form](../surveyed_app/superprof/userflow_3.png)
*Figure 13. The lesson request screen lets the student introduce their learning goals, select a meeting time, and send a message to the tutor.*

![Superprof messages and pending request](../surveyed_app/superprof/userflow_4.png)
*Figure 14. The messaging area shows a pending tutor request and the student's message, allowing the student to follow up on the inquiry.*

*Figure 4.3: Superprof search interface showing tutor cards with hourly rates, verified review ratings, and first-lesson-free badges. Students send direct lesson requests, but there is no specific university course syllabus tracking.*

#### Wyzant
**Key Features**

App: [Wyzant](https://www.wyzant.com/)

![Wyzant tutor discovery homepage](../surveyed_app/wyzant/keyfeature.png)
*Figure 15. The homepage highlights subject search, trending subjects, tutor-network information, and a three-step overview: choose a tutor, share learning goals, and book a lesson.*

**User Flow Screens**

![Wyzant chemistry tutor search](../surveyed_app/wyzant/userflow_1.png)
*Figure 16. The chemistry search screen lets students browse tutors and refine results by hourly rate, credentials, availability, language, and student level.*

![Wyzant chemistry tutor search results](../surveyed_app/wyzant/userflow_2.png)
*Figure 17. The search results list chemistry tutors with filters for hourly rate, credentials, availability, language, and student level, plus ratings, prices, and profile links.*

![Wyzant tutor profile and reviews](../surveyed_app/wyzant/userflow_3.png)
*Figure 18. A tutor profile displays ratings, experience, qualifications, reviews, hourly rate, and a contact option.*

![Wyzant message and scheduling form](../surveyed_app/wyzant/userflow_4.png)
*Figure 19. The contact form lets a student describe their tutoring goals, choose a lesson type, select an available time, and message the tutor.*

*Figure 4.4: Wyzant tutor comparison page with rich filtering by subject, hourly rate, and student rating. Tutor profile cards display verified subject qualifications, total tutoring hours, and student reviews to build trust.*

#### Preply
**Key Features**

App: [Preply](https://preply.com/)

![Preply tutor discovery homepage](../surveyed_app/preply/keyfeature.png)
*Figure 20. The homepage promotes tutor-led learning, links to language tutor categories, and displays platform statistics and example tutor cards.*

**User Flow Screens**

![Preply exam goal selection](../surveyed_app/preply/userflow_1.png)
*Figure 21. The onboarding flow asks learners which exam they want to prepare for, helping tailor tutor recommendations to their goal.*

![Preply exam preparation timeline](../surveyed_app/preply/userflow_2.png)
*Figure 22. The learner selects how soon the exam will take place, providing a timeline for planning lessons.*

![Preply lesson budget selection](../surveyed_app/preply/userflow_3.png)
*Figure 23. A budget slider lets the learner set an hourly price range before continuing to tutor recommendations.*

![Preply trial lesson checkout](../surveyed_app/preply/userflow_4.png)
*Figure 24. The checkout screen summarizes the selected tutor and trial lesson, shows the price and cancellation details, and provides payment options.*

Together, these screenshots show representative key features and user-flow screens for each platform. The flows differ by service: some support online lesson requests and payment, while others direct families to consultation forms or contact channels.

*Figure 4.5: Preply tutor search and instant booking flow with calendar availability filters. Students can filter tutors by open time slots and book trial lessons directly with automated timezone scheduling.*

## 5. Key Findings
*Author: Dat Nguyen | Review: Hao Lam | Edit: Tri Le*

### 5.1 Strong patterns in existing market leaders
The surveyed platforms share several common patterns that are highly relevant to Mentora:

- Profile-first discovery: Users usually evaluate tutors based on biography, expertise, subject, rating, and availability before choosing.
- Clear subject taxonomy: Listing tutors by course, subject, or skill is essential for reducing search friction.
- Trust signals: Reviews, ratings, badges, and tutor verification are critical in converting users into bookings.
- Booking simplicity: The best apps minimize the number of steps between search and session confirmation.
- Localized UX: The successful apps adapt their layout and categories to the real needs of the target user base.

### 5.2 Weaknesses in current market platforms
Most existing tutoring apps either rely on manual contact and basic category filters (local platforms) or depend heavily on high-bandwidth video calling (international platforms). This creates friction for students who want a faster, more structured, and privacy-preserving process. Common issues include:

- Limited automation in matching and scheduling; absence of semantic compatibility scoring.
- Overreliance on high-bandwidth, intrusive video calls (Meet/Zoom style) that create screen fatigue and coordination friction, while lacking lightweight dual-cursor academic workspaces and stylus-enabled whiteboards.
- Weak or inconsistent tutor verification.
- Minimal support for digital collaboration and retention during and after sessions.
- Less emphasis on student experience after the booking is made.
- Poorer data organization for course-based academic support.
- Little emphasis on follow-up learning management (mentor-assigned homework, deadline tracking, reminders, and study schedules).

### 5.3 Strengths that Mentora should adopt
Mentora should combine the best practices of these apps while avoiding their limitations:

- Use profile cards similar to Wyzant and Preply for clear tutor comparison.
- Implement **Meowtor Semantic Compatibility Matching (% match)** to eliminate search friction by analyzing course syllabi, student goals, and mutual schedules.
- Provision a **Two-Person Shared Academic Workspace** (WYSIWYG Markdown + stylus whiteboard) to eliminate video call anxiety, preserve student privacy, and run at $0 operating cost.
- Use course-based filtering and subject tags like local tutoring marketplaces.
- Display review scores and verification status prominently.
- Support direct scheduling and booking rather than only manual inquiry.
- Keep the interface simple and fast for students who need immediate help.
- Add mentor-assigned homework, deadline reminders, and schedule management as a differentiating feature for post-booking learning support.
- Add Meowtor AI active-recall guidance (pre-session briefs, key takeaways, flashcards, diagnostic quizzes — guidance only, strictly no direct answers or homework solving).

## 6. Comparative Observations by Dimension
*Author: Dat Nguyen | Review: Hao Lam | Edit: Duc Nguyen*

### 6.1 Tutor discovery
Superprof, Wyzant, and Preply perform best in this dimension because they reduce search effort and present trust signals quickly. VietTutor and Gia sư Dân Trí are more localized and practical, but their interfaces are less optimized for scalable digital experiences. Mentora should prioritize a course-based search model enriched by Meowtor's semantic compatibility ribbons (% match).

### 6.2 Booking process
Superprof, Preply, and Wyzant stand out because they support direct booking with less manual coordination. Local platforms often still rely on messaging or direct contact. For Mentora, a lightweight booking workflow with confirmation, session status tracking, and calendar support is a clear improvement.

### 6.3 Trust and credibility
Wyzant and Superprof are strong examples of trust-building through detailed profiles, reviews, and tutor verification. Mentora should implement a similar strategy with verified tutor profiles, course badges, rating histories, and moderation of user feedback.

### 6.4 Learning follow-up: homework, reminders, and scheduling
The surveyed platforms are centered on discovery, trust, and booking. Mentora extends the journey after booking: mentors assign homework with deadlines, students receive reminders, and both sides manage a shared schedule. This is a differentiation opportunity rather than something to copy from the surveyed apps, and its value should be validated with student feedback.

### 6.5 Student experience and conversion
Preply and Superprof are strong in conversion because the user journey is simple and clear. Mentora can borrow this by reducing the number of clicks between search, profile review, and booking. The design should prioritize speed, clarity, and confidence.

## 7. Patterns Adopted for Mentora
*Author: Dat Nguyen | Review: Hao Lam | Edit: Duc Van*

Based on the survey, Mentora should adopt the following design and product patterns:

1. Course-first & Semantic Matching: Users search by course code, subject, and tutor expertise, enriched by Meowtor AI compatibility ribbons (% match).
2. Tutor profile transparency: Every tutor profile contains verified credentials, reviews, availability, and prior teaching outcomes.
3. Simplified booking workflow: Users schedule a tutoring session with minimal friction and automated slot holds.
4. Two-Person Shared Academic Workspace: A lightweight in-browser workspace combining dual-cursor WYSIWYG notes and an interactive stylus whiteboard for math derivations, formulas, and diagrams, replacing intrusive video calls.
5. Learning follow-up: Mentors assign homework with deadlines; students submit and track tasks, receive reminders for sessions and deadlines, and manage a weekly schedule.
6. Verification and trust layers: Tutor identity and teaching quality are validated before listing.
7. User-friendly interface: The design is simple, mobile-friendly, and responsive.
8. Meowtor AI study booster: Augments sessions with pre-session diagnostic briefs, key takeaway summaries, and active-recall quizzes/flashcards, strictly without solving homework or substituting for human tutoring.
9. Feedback loop: Multi-dimensional reviews and session history improve tutor quality and user confidence.

## 8. Conclusion
*Author: Dat Nguyen | Review: Hao Lam | Edit: Tri Le*

The surveyed applications show that successful tutoring platforms combine searchability, trust, and easy booking into a simple user journey. Local apps such as VietTutor and Gia sư Dân Trí are close to the market need but still rely on general matching patterns without as much digital optimization. International platforms such as Wyzant and Preply provide stronger examples of streamlined UX and trust-building.

Mentora should not copy any single platform blindly, but instead combine the core advantages of these systems: course-based discovery, transparent profiles and reviews, direct scheduling, homework and reminder support, and a modern digital experience. This combination will allow Mentora to serve learners across K-12 and university disciplines more effectively than traditional manual tutoring systems or generic video calling services, while remaining practical, affordable, privacy-first, and aligned with academic integrity.
