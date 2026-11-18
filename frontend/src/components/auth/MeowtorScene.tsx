"use client";

/**
 * The sign-in scene: Meowtor holding a learner's need on an index card, with the
 * match on the card behind it. It cycles through a few made-up examples so a new
 * visitor sees what Mentora does in one glance. Purely decorative (aria-hidden):
 * the heading next to it says the same thing in words.
 */
import Image from "next/image";
import { useEffect, useState } from "react";
import styles from "./scene.module.css";

const EXAMPLES = [
  { need: "I keep mixing up left and right rotations in AVL trees. Exam on Friday.", tag: "CS162", match: "Linh got an A in CS162", when: "Free Thu 19:00" },
  { need: "Đạo hàm lớp 12, mình làm bài tập mà không hiểu vì sao.", tag: "Toán 12", match: "Khoa tutors calculus", when: "Free Sat 09:00" },
  { need: "I freeze in IELTS speaking part 2 after 30 seconds.", tag: "IELTS", match: "Mai scored 7.5 speaking", when: "Free tonight 20:30" },
];

export default function MeowtorScene() {
  const [i, setI] = useState(0);
  useEffect(() => {
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    const timer = setInterval(() => setI(n => (n + 1) % EXAMPLES.length), 4200);
    return () => clearInterval(timer);
  }, []);
  const e = EXAMPLES[i];
  return (
    <div className={styles.scene} aria-hidden="true">
      <div className={styles.match} key={`m${i}`}>
        <span className={styles.matchTab}>Matched</span>
        <strong>{e.match}</strong>
        <span>{e.when}</span>
      </div>
      <div className={styles.need} key={`n${i}`}>
        <span className={styles.needTab}>{e.tag}</span>
        <p>&ldquo;{e.need}&rdquo;</p>
      </div>
      <Image className={styles.cat} src="/meowtor.svg" alt="" width={168} height={168} priority />
      <ol className={styles.dots}>{EXAMPLES.map((_, n) => <li key={n} className={n === i ? styles.on : undefined} />)}</ol>
    </div>
  );
}
