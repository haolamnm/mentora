"use client";

/**
 * Landing page (Tri's review 17 Nov: "do we need a landing page?" → yes, one compact page).
 * The hero is the product itself: a need card the visitor can write in right away; it
 * carries their words through sign-in into Find a mentor. Signed-in people go to their
 * own home. No invented numbers: every claim here is something the app really does.
 */
import Image from "next/image";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { FormEvent, useEffect, useState } from "react";
import MeowtorScene from "@/components/auth/MeowtorScene";
import { grotesk } from "@/lib/fonts";
import { homeFor, loadSession, needsOnboarding } from "@/lib/session";
import styles from "./landing.module.css";

/** Same rungs as the profile trust ladder (lib/trust.ts, PR #94). */
const TRUST_LEVELS = [
  { key: "new", label: "New mentor", rule: "Profile set up" },
  { key: "checked", label: "Grades checked", rule: "The Mentora team checked grade evidence" },
  { key: "reviewed", label: "Well reviewed", rule: "3+ reviews, average 4.0 or higher" },
  { key: "trusted", label: "Trusted mentor", rule: "10+ reviews, average 4.5 or higher" },
];
const EXAMPLES = ["AVL rotations before my exam", "Đạo hàm lớp 12", "IELTS speaking part 2", "Recursion, step by step"];

export default function Landing() {
  const router = useRouter();
  const [need, setNeed] = useState("");
  const [checking, setChecking] = useState(true);

  useEffect(() => {
    let alive = true;
    loadSession().then(session => {
      if (!alive) return;
      if (session.user) router.replace(needsOnboarding(session.user) ? "/onboarding" : homeFor(session.user));
      else setChecking(false);
    }).catch(() => { if (alive) setChecking(false); });
    return () => { alive = false; };
  }, [router]);

  function start(event: FormEvent) {
    event.preventDefault();
    const goal = need.trim();
    const next = goal ? `/discover?${new URLSearchParams({ goal })}` : "/discover";
    router.push(`/login?${new URLSearchParams({ next })}`);
  }

  return (
    <div className={`${styles.page} ${grotesk.className}`} aria-busy={checking}>
      <header className={styles.top}>
        <Link href="/" className={styles.brand}><Image src="/meowtor-avatar.svg" alt="" width={30} height={30} />Mentora</Link>
        <nav aria-label="Landing">
          <a href="#how">How it works</a>
          <a href="#mentors">For mentors</a>
          <Link className={styles.signIn} href="/login">Sign in</Link>
        </nav>
      </header>

      <main>
        <section className={styles.hero} aria-labelledby="hero-title">
          <div className={styles.heroText}>
            <h1 id="hero-title">Say what you&rsquo;re stuck on. Meet someone who&rsquo;s been there.</h1>
            <p className={styles.lead}>Mentora is peer mentoring for students. Write your problem the way you&rsquo;d tell a friend, and we find a student who has already learned it, with their grades checked by the Mentora team.</p>
            <form className={styles.need} onSubmit={start} data-testid="landing-need">
              <span className={styles.tab}>Your need</span>
              <label htmlFor="landing-need">What are you stuck on?</label>
              <textarea id="landing-need" rows={3} maxLength={300} value={need} onChange={e => setNeed(e.target.value)}
                placeholder="e.g. I keep mixing up left and right rotations in AVL trees, exam on Friday" />
              <div className={styles.chips} role="group" aria-label="Examples">
                {EXAMPLES.map(text => <button type="button" key={text} onClick={() => setNeed(text)}>{text}</button>)}
              </div>
              <div className={styles.needActions}>
                <button type="submit" className={styles.primary}>{need.trim() ? "Find my mentor" : "Browse mentors"}</button>
                <span>Free. Sign in with Google to see who fits.</span>
              </div>
            </form>
          </div>
          <div className={styles.heroArt}><MeowtorScene /></div>
        </section>

        <section id="how" className={styles.how} aria-labelledby="how-title">
          <h2 id="how-title">From stuck to studying in three steps</h2>
          <ol>
            <li>
              <strong>Say it in your words</strong>
              <p>No course code needed. Mentora reads what you wrote and puts the mentors who fit it first, and tells you why each one fits.</p>
            </li>
            <li>
              <strong>Connect, then book</strong>
              <p>Ask a mentor to connect. Once they accept, you see their week and hold a time that suits you both.</p>
            </li>
            <li>
              <strong>Study in a quiet room</strong>
              <p>Shared notes and a whiteboard for the hour. Afterwards Meowtor turns your notes into review cards you keep.</p>
            </li>
          </ol>
        </section>

        <section className={styles.trust} aria-labelledby="trust-title">
          <div>
            <h2 id="trust-title">Trust you can check</h2>
            <p>Every mentor profile shows a trust level. It rises when the Mentora team has checked their grade evidence, and then with ratings from learners after real sessions, never from ratings alone.</p>
          </div>
          <ol className={styles.ladder} aria-label="Trust levels">
            {TRUST_LEVELS.map((rung, i) => (
              <li key={rung.key} style={{ minHeight: 72 + i * 14 }}><strong>{rung.label}</strong><span>{rung.rule}</span></li>
            ))}
          </ol>
        </section>

        <section id="mentors" className={styles.mentors} aria-labelledby="mentors-title">
          <Image src="/meowtor.svg" alt="" width={120} height={120} />
          <div>
            <h2 id="mentors-title">Passed it? Help someone who hasn&rsquo;t yet.</h2>
            <p>List what you can help with, paint the hours you&rsquo;re free, and accept the learners you want to work with. Your sessions and ratings build your profile.</p>
          </div>
          <Link className={styles.secondary} href={`/login?${new URLSearchParams({ next: "/connections" })}`}>Become a mentor</Link>
        </section>
      </main>

      <footer className={styles.foot}>
        <span>Mentora, a student project for CSC13002 Introduction to Software Engineering, Group 09.</span>
        <Link href="/login">Sign in</Link>
      </footer>
    </div>
  );
}
