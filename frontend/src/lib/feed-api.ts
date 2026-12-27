/**
 * Study feed client (specs/011-social-feed, contract: contracts/feed-api.md).
 * There is no sample fallback: a failing endpoint is shown as an unavailable
 * service, never as invented posts.
 */
import { api } from "./api";

export type PostKind = "question" | "offer" | "tip";
export type Author = { id: string; name: string; role: "learner" | "mentor" | "admin"; headline: string; avatar_url: string | null };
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
export type FeedPage = { items: Post[]; next_before: string | null };
export type PostInput = { kind: PostKind; body: string; tags: string[] };

export async function getFeed(options: { before?: string; author?: string } = {}): Promise<FeedPage> {
  const params = new URLSearchParams({ limit: "20" });
  if (options.before) params.set("before", options.before);
  if (options.author) params.set("author", options.author);
  return api<FeedPage>(`/feed?${params}`);
}

export async function getReplies(post: Post): Promise<Reply[]> {
  return api<Reply[]>(`/posts/${post.id}/replies`);
}

export async function createPost(input: PostInput): Promise<Post> {
  return api<Post>("/posts", "POST", input);
}

export async function setHelpful(post: Post, helpful: boolean) {
  return api<{ helpful_count: number; helped_by_me: boolean }>(`/posts/${post.id}/helpful`, "PUT", { helpful });
}

export async function addReply(post: Post, body: string): Promise<Reply[]> {
  return api<Reply[]>(`/posts/${post.id}/replies`, "POST", { body });
}

export async function deletePost(post: Post) {
  await api(`/posts/${post.id}`, "DELETE");
}

export async function deleteReply(reply: Reply) {
  await api(`/replies/${reply.id}`, "DELETE");
}

/** Kinds a role may post (mirrors the contract; the server enforces it). */
export function kindsFor(role: string): PostKind[] {
  return role === "mentor" ? ["question", "offer", "tip"] : ["question"];
}

export const KIND_TEXT: Record<PostKind, string> = { question: "Question", offer: "Open times", tip: "Study tip" };
