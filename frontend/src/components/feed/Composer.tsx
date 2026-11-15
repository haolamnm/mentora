"use client";

import { FormEvent, useState } from "react";
import Avatar from "@/components/discovery/Avatar";
import { KIND_TEXT, kindsFor, type Author, type PostInput, type PostKind } from "@/lib/feed-api";
import { parseTags } from "@/lib/session";
import styles from "./feed.module.css";

const PROMPTS: Record<PostKind, string> = {
  question: "What are you stuck on? Ask the community",
  offer: "Tell learners what you can help with this week",
  tip: "Share a study tip that worked for you",
};

/** Write a post. Kinds follow the author's role; the server enforces the same rule. */
export default function Composer({ me, onPost }: { me: Author; onPost: (input: PostInput) => Promise<void> }) {
  const kinds = kindsFor(me.role);
  const [kind, setKind] = useState<PostKind>(kinds[0]);
  const [body, setBody] = useState("");
  const [tags, setTags] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  async function submit(event: FormEvent) {
    event.preventDefault();
    const text = body.trim();
    const tagList = parseTags(tags.replace(/#/g, ""));
    if (!text) { setError("Write something before posting."); return; }
    if (tagList.length > 5) { setError("Use at most 5 tags."); return; }
    setBusy(true); setError("");
    try { await onPost({ kind, body: text, tags: tagList }); setBody(""); setTags(""); }
    catch (e) { setError((e as Error).message); }
    finally { setBusy(false); }
  }

  return (
    <form className={styles.composer} onSubmit={submit} aria-label="Write a post">
      <div className={styles.composerRow}>
        <Avatar id={me.id} name={me.name} url={me.avatar_url} size={48} />
        <label className={styles.srOnly} htmlFor="post-body">Post text</label>
        <textarea id="post-body" rows={body ? 4 : 2} maxLength={2000} value={body} placeholder={PROMPTS[kind]} onChange={e => setBody(e.target.value)} />
      </div>
      {kinds.length > 1 && (
        <div className={styles.kinds} role="radiogroup" aria-label="Kind of post">
          {kinds.map(item => (
            <button key={item} type="button" role="radio" aria-checked={kind === item} onClick={() => setKind(item)}>{KIND_TEXT[item]}</button>
          ))}
        </div>
      )}
      <div className={styles.composerFoot}>
        <label className={styles.tagField}><span>Tags</span><input value={tags} placeholder="CS162, IELTS" onChange={e => setTags(e.target.value)} /></label>
        <button type="submit" className={styles.primary} disabled={busy}>{busy ? "Posting…" : "Post"}</button>
      </div>
      <p className={styles.muted}>Everyone on Mentora can see this. Don&rsquo;t share phone numbers or personal details.</p>
      {error && <p role="alert" className={styles.inlineError}>{error}</p>}
    </form>
  );
}
