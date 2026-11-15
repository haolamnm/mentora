/**
 * SAMPLE feed content for UI review while the feed API (contracts/feed-api.md) is not
 * built. Authors are the synthetic demo accounts or names marked "(sample)"; nothing
 * here is a real person or a real post, and the screens label the feed as sample.
 */
import type { Author, Post, Reply } from "./feed-api";

const ago = (minutes: number) => new Date(Date.now() - minutes * 60_000).toISOString();
const ahead = (hours: number) => {
  const d = new Date(Date.now() + hours * 3_600_000);
  d.setMinutes(0, 0, 0);
  return d.toISOString();
};

export const SAMPLE_AUTHORS: Record<string, Author> = {
  hao: { id: "mentor-hao", name: "Hao Lam (demo)", role: "mentor", headline: "Third-year computer science student", avatar_url: null },
  minh: { id: "learner-minh", name: "Minh Tran (demo)", role: "learner", headline: "Grade 12, preparing for the national exam", avatar_url: null },
  linh: { id: "sample-linh", name: "Linh Pham (sample)", role: "mentor", headline: "IELTS 8.0, English education student", avatar_url: null },
  quang: { id: "sample-quang", name: "Quang Vo (sample)", role: "learner", headline: "First-year economics student", avatar_url: null },
};

export function samplePosts(): Post[] {
  const { hao, minh, linh, quang } = SAMPLE_AUTHORS;
  const base = { helped_by_me: false, mine: false, next_open: null };
  return [
    {
      ...base, id: "sample-1", kind: "offer", author: hao, created_at: ago(40),
      body: "I have open hours this week for CS162. We can go through AVL rotations step by step, then you try two past exam questions while I watch and give hints.",
      tags: ["CS162", "AVL"], helpful_count: 12, reply_count: 2,
      next_open: { slot_id: "sample-slot", starts_at: ahead(48), ends_at: ahead(49) },
    },
    {
      ...base, id: "sample-2", kind: "question", author: minh, created_at: ago(95),
      body: "Can someone explain when to use the chain rule and when to use the product rule? I keep mixing them up in đạo hàm exercises.",
      tags: ["Toán 12", "đạo hàm"], helpful_count: 5, reply_count: 1,
    },
    {
      ...base, id: "sample-3", kind: "tip", author: linh, created_at: ago(60 * 5),
      body: "IELTS Speaking part 2: write four keywords, not sentences, during your one minute. Then speak about each keyword for about 30 seconds. Practise with a timer.",
      tags: ["IELTS", "speaking"], helpful_count: 31, reply_count: 0,
    },
    {
      ...base, id: "sample-4", kind: "question", author: quang, created_at: ago(60 * 26),
      body: "Is there anyone who can help me plan a study schedule for microeconomics? The midterm is in three weeks and I am behind on the reading.",
      tags: ["microeconomics", "study plan"], helpful_count: 3, reply_count: 0,
    },
  ];
}

export function sampleReplies(postId: string): Reply[] {
  const { hao, minh, linh } = SAMPLE_AUTHORS;
  const replies: Record<string, Reply[]> = {
    "sample-1": [
      { id: "r1", post_id: "sample-1", author: minh, created_at: ago(30), mine: false, body: "Do you also cover red-black trees?" },
      { id: "r2", post_id: "sample-1", author: hao, created_at: ago(20), mine: false, body: "A short intro, yes. AVL first, then we compare the two." },
    ],
    "sample-2": [
      { id: "r3", post_id: "sample-2", author: linh, created_at: ago(70), mine: false, body: "Look at the outside: a function inside a function means chain rule; two functions multiplied means product rule. Sometimes you need both." },
    ],
  };
  return replies[postId] ?? [];
}
