/**
 * Study feed client (specs/004-social-feed, contract: contracts/feed-api.md).
 * Tri's lane is UI only. While the feed endpoints are not on the server (404), the
 * client returns labelled SAMPLE posts and keeps any interaction in memory, and the
 * screens say "Sample feed, nothing is saved". Real responses always win.
 */
import { ApiError, api } from "./api";
import { samplePosts, sampleReplies } from "./feed-samples";

export type PostKind = "question" | "offer" | "tip";
export type Author = { id: string; name: string; role: "learner" | "mentor"; headline: string; avatar_url: string | null };
export type Post = {
  id: string;
  kind: PostKind;
  body: string;
  tags: string[];
  created_at: string;
  author: Author;
  helpful_count: number;
  helped_by_me: boolean;
  reply_count: number;
  mine: boolean;
  next_open: { slot_id: string; starts_at: string; ends_at: string } | null;
};
export type Reply = { id: string; post_id: string; body: string; created_at: string; author: Author; mine: boolean };
export type FeedPage = { items: Post[]; next_before: string | null; sample: boolean };
export type PostInput = { kind: PostKind; body: string; tags: string[] };

const missing = (error: unknown) => error instanceof ApiError && error.status === 404;

export async function getFeed(options: { before?: string; author?: string } = {}): Promise<FeedPage> {
  const params = new URLSearchParams({ limit: "20" });
  if (options.before) params.set("before", options.before);
  if (options.author) params.set("author", options.author);
  try {
    return { ...(await api<Omit<FeedPage, "sample">>(`/feed?${params}`)), sample: false };
  } catch (error) {
    if (!missing(error)) throw error;
    const items = samplePosts().filter(post => !options.author || post.author.id === options.author);
    return { items, next_before: null, sample: true };
  }
}

export async function getReplies(post: Post, sample: boolean): Promise<Reply[]> {
  if (sample) return sampleReplies(post.id);
  return api<Reply[]>(`/posts/${post.id}/replies`);
}

/** In sample mode these return what the server would, built locally and never saved. */
export async function createPost(input: PostInput, me: Author, sample: boolean): Promise<Post> {
  if (!sample) return api<Post>("/posts", "POST", input);
  return {
    id: `local-${Date.now()}`, ...input, created_at: new Date().toISOString(), author: me,
    helpful_count: 0, helped_by_me: false, reply_count: 0, mine: true, next_open: null,
  };
}

export async function setHelpful(post: Post, helpful: boolean, sample: boolean) {
  if (!sample) return api<{ helpful_count: number; helped_by_me: boolean }>(`/posts/${post.id}/helpful`, "PUT", { helpful });
  return { helpful_count: post.helpful_count + (helpful ? 1 : -1), helped_by_me: helpful };
}

export async function addReply(post: Post, body: string, me: Author, sample: boolean, current: Reply[]): Promise<Reply[]> {
  if (!sample) return api<Reply[]>(`/posts/${post.id}/replies`, "POST", { body });
  return [...current, { id: `local-${Date.now()}`, post_id: post.id, body, created_at: new Date().toISOString(), author: me, mine: true }];
}

export async function deletePost(post: Post, sample: boolean) {
  if (!sample) await api(`/posts/${post.id}`, "DELETE");
}

/** Kinds a role may post (mirrors the contract; the server enforces it). */
export function kindsFor(role: string): PostKind[] {
  return role === "mentor" ? ["question", "offer", "tip"] : ["question"];
}

export const KIND_TEXT: Record<PostKind, string> = { question: "Question", offer: "Open times", tip: "Study tip" };
