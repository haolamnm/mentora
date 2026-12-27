"use client";

import Link from "next/link";
import { FormEvent, useState } from "react";
import Avatar from "@/components/discovery/Avatar";
import { KIND_TEXT, addReply, deletePost, deleteReply, getReplies, setHelpful, type Author, type Post, type Reply } from "@/lib/feed-api";
import styles from "./feed.module.css";

const VN_TIME = { timeZone: "Asia/Ho_Chi_Minh" } as const;

export function timeAgo(iso: string): string {
  const minutes = Math.max(0, Math.round((Date.now() - new Date(iso).getTime()) / 60_000));
  if (minutes < 1) return "just now";
  if (minutes < 60) return `${minutes} min ago`;
  const hours = Math.round(minutes / 60);
  if (hours < 24) return `${hours} h ago`;
  return new Date(iso).toLocaleDateString("en-GB", { day: "numeric", month: "short", ...VN_TIME });
}

function slotText(starts: string, ends: string) {
  const day = new Date(starts).toLocaleDateString("en-GB", { weekday: "long", day: "numeric", month: "short", ...VN_TIME });
  const time = (iso: string) => new Date(iso).toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit", ...VN_TIME });
  return `${day}, ${time(starts)}–${time(ends)}`;
}

export function AuthorLink({ author, children }: { author: Author; children: React.ReactNode }) {
  return author.role === "mentor"
    ? <Link href={`/mentors/${author.id}`} className={styles.authorLink}>{children}</Link>
    : <span>{children}</span>;
}

type Props = { post: Post; me: Author; canBook: boolean; connect?: React.ReactNode; onChange: (post: Post) => void; onDelete: (post: Post) => void };

/** One post: who wrote it, what kind it is, and Helpful / Reply / Book actions. */
export default function PostCard({ post, me, canBook, connect, onChange, onDelete }: Props) {
  const [open, setOpen] = useState(false);
  const [replies, setReplies] = useState<Reply[] | null>(null);
  const [draft, setDraft] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  async function toggleHelpful() {
    setError("");
    try { onChange({ ...post, ...(await setHelpful(post, !post.helped_by_me)) }); }
    catch (e) { setError((e as Error).message); }
  }

  async function toggleReplies() {
    const next = !open;
    setOpen(next);
    if (next && replies === null) {
      try { setReplies(await getReplies(post)); }
      catch (e) { setError((e as Error).message); }
    }
  }

  async function reply(event: FormEvent) {
    event.preventDefault();
    const body = draft.trim();
    if (!body) return;
    setBusy(true); setError("");
    try {
      const list = await addReply(post, body);
      setReplies(list); setDraft("");
      onChange({ ...post, reply_count: list.length });
    } catch (e) { setError((e as Error).message); }
    finally { setBusy(false); }
  }

  async function removeReply(item: Reply) {
    setError("");
    try {
      await deleteReply(item);
      const list = (replies ?? []).filter(r => r.id !== item.id);
      setReplies(list);
      onChange({ ...post, reply_count: list.length });
    } catch (e) { setError((e as Error).message); }
  }

  async function remove() {
    setError("");
    try { await deletePost(post); onDelete(post); }
    catch (e) { setError((e as Error).message); }
  }

  return (
    <article className={styles.post} aria-labelledby={`post-${post.id}`} data-testid="post">
      <header className={styles.postHead}>
        <Avatar id={post.author.id} name={post.author.name} url={post.author.avatar_url} size={48} />
        <div className={styles.who}>
          <h3 id={`post-${post.id}`}><AuthorLink author={post.author}>{post.author.name}</AuthorLink></h3>
          <p>{post.author.headline || (post.author.role === "mentor" ? "Mentor" : post.author.role === "admin" ? "Administrator" : "Learner")}</p>
          <p><time dateTime={post.created_at}>{timeAgo(post.created_at)}</time></p>
        </div>
        <span className={`${styles.kind} ${styles[post.kind]}`}>{KIND_TEXT[post.kind]}</span>
      </header>

      <p className={styles.body}>{post.body}</p>
      {post.tags.length > 0 && <ul className={styles.tags} aria-label="Tags">{post.tags.map(tag => <li key={tag}>#{tag}</li>)}</ul>}

      {post.kind === "offer" && (
        <div className={styles.offerBox}>
          {post.next_open ? (
            <>
              <div><small>Next open time</small><strong>{slotText(post.next_open.starts_at, post.next_open.ends_at)}</strong></div>
              {canBook
                ? <Link className={styles.bookButton} href={`/booking?mentor=${encodeURIComponent(post.author.id)}`}>Book this mentor</Link>
                : connect ?? <Link className={styles.bookButton} href={`/mentors/${encodeURIComponent(post.author.id)}`}>Ask to connect first</Link>}
            </>
          ) : <div><small>Next open time</small><strong>All booked for now</strong></div>}
        </div>
      )}

      <div className={styles.counts}>
        {post.helpful_count > 0 && <span>{post.helpful_count} found this helpful</span>}
        {post.reply_count > 0 && <button type="button" onClick={toggleReplies}>{post.reply_count} {post.reply_count === 1 ? "reply" : "replies"}</button>}
      </div>
      <div className={styles.actions}>
        <button type="button" aria-pressed={post.helped_by_me} onClick={toggleHelpful}>{post.helped_by_me ? "Helpful ✓" : "Helpful"}</button>
        <button type="button" aria-expanded={open} onClick={toggleReplies}>Reply</button>
        {post.mine && <button type="button" onClick={remove}>Delete</button>}
      </div>
      {error && <p role="alert" className={styles.inlineError}>{error}</p>}

      {open && (
        <div className={styles.thread}>
          {replies === null ? <p className={styles.muted}>Loading replies…</p> : replies.map(item => (
            <div key={item.id} className={styles.reply}>
              <Avatar id={item.author.id} name={item.author.name} url={item.author.avatar_url} size={32} />
              <div>
                <p className={styles.replyWho}><AuthorLink author={item.author}>{item.author.name}</AuthorLink> <time dateTime={item.created_at}>{timeAgo(item.created_at)}</time>{item.mine && <button type="button" className={styles.replyDelete} aria-label="Delete your reply" onClick={() => void removeReply(item)}>Delete</button>}</p>
                <p>{item.body}</p>
              </div>
            </div>
          ))}
          <form className={styles.replyForm} onSubmit={reply}>
            <Avatar id={me.id} name={me.name} url={me.avatar_url} size={32} />
            <label className={styles.srOnly} htmlFor={`reply-${post.id}`}>Write a reply</label>
            <input id={`reply-${post.id}`} value={draft} maxLength={1000} placeholder="Write a reply" onChange={e => setDraft(e.target.value)} />
            <button type="submit" disabled={busy || !draft.trim()}>Reply</button>
          </form>
        </div>
      )}
    </article>
  );
}
