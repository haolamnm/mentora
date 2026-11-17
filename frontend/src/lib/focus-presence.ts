/**
 * Focus-room presence: where each person in a study room is looking right now.
 *
 * Tri approved Supabase Realtime for this on 17 Nov (a deliberate exception to "the client
 * talks only to FastAPI"): presence is throwaway UI state, nothing is stored, and the notes
 * and board still save only through the learning API. When the deployment has no Supabase
 * config (local dev), a BroadcastChannel stands in, so it works between tabs of one browser.
 *
 * Only what the room needs is shared: id, first name, role, pane, notes tab, scroll position.
 */
import type { RealtimeChannel } from "@supabase/supabase-js";
import { getSupabase } from "./supabase";

export type Pane = "notes" | "board";
export type Layout = "split" | Pane;
export type FocusState = {
  id: string;
  name: string;
  role: string;
  pane: Pane;            // the pane they last worked in
  layout: Layout;        // what they have on screen
  tab: "write" | "preview";
  scroll: number;        // notes scroll position, 0–1
  away: boolean;         // their tab is hidden
  at: number;            // ms timestamp of this update
};
export type PresenceMode = "live" | "local";

export type Presence = {
  mode: PresenceMode;
  update: (state: FocusState) => void;
  close: () => void;
};

const STALE_MS = 45_000;

/** Joins the room's presence channel; `onPeers` gets everyone else currently in it. */
export function joinFocusRoom(roomId: string, me: string, onPeers: (peers: FocusState[]) => void): Presence {
  const supabase = getSupabase();
  return supabase ? supabaseRoom(supabase, roomId, me, onPeers) : localRoom(roomId, me, onPeers);
}

function supabaseRoom(supabase: NonNullable<ReturnType<typeof getSupabase>>, roomId: string, me: string, onPeers: (p: FocusState[]) => void): Presence {
  const channel: RealtimeChannel = supabase.channel(`focus:${roomId}`, { config: { presence: { key: me } } });
  let ready = false;
  let pending: FocusState | null = null;
  channel.on("presence", { event: "sync" }, () => {
    const state = channel.presenceState<FocusState>();
    const peers = Object.entries(state).filter(([key]) => key !== me)
      .map(([, metas]) => metas.reduce((a, b) => (b.at > a.at ? b : a)) as FocusState);
    onPeers(peers);
  });
  channel.subscribe(status => {
    if (status !== "SUBSCRIBED") return;
    ready = true;
    if (pending) void channel.track(pending);
  });
  return {
    mode: "live",
    update: state => { pending = state; if (ready) void channel.track(state); },
    close: () => { void channel.untrack(); void supabase.removeChannel(channel); },
  };
}

type Message = { kind: "state"; state: FocusState } | { kind: "leave"; id: string } | { kind: "hello" };

function localRoom(roomId: string, me: string, onPeers: (p: FocusState[]) => void): Presence {
  if (typeof BroadcastChannel === "undefined") return { mode: "local", update: () => {}, close: () => {} };
  const channel = new BroadcastChannel(`mentora:focus:${roomId}`);
  const peers = new Map<string, FocusState>();
  let mine: FocusState | null = null;
  const emit = () => onPeers([...peers.values()].filter(p => Date.now() - p.at < STALE_MS));
  channel.onmessage = (event: MessageEvent<Message>) => {
    const msg = event.data;
    if (msg.kind === "hello") { if (mine) channel.postMessage({ kind: "state", state: mine } satisfies Message); return; }
    if (msg.kind === "leave") { peers.delete(msg.id); emit(); return; }
    if (msg.state.id === me) return;
    peers.set(msg.state.id, msg.state); emit();
  };
  channel.postMessage({ kind: "hello" } satisfies Message);
  // Re-announce now and then so a peer that missed "hello" still sees us; drop silent peers.
  const timer = setInterval(() => { if (mine) channel.postMessage({ kind: "state", state: { ...mine, at: Date.now() } } satisfies Message); emit(); }, 15_000);
  return {
    mode: "local",
    update: state => { mine = state; channel.postMessage({ kind: "state", state } satisfies Message); },
    close: () => { clearInterval(timer); channel.postMessage({ kind: "leave", id: me } satisfies Message); channel.close(); },
  };
}

/** "Hao is looking at the whiteboard", for the room bar and screen readers. */
export function whereText(peer: FocusState): string {
  if (peer.away) return `${peer.name} stepped away from the room`;
  if (peer.layout === "split") return `${peer.name} is in the room, working in the ${peer.pane === "board" ? "whiteboard" : "notes"}`;
  return `${peer.name} is looking at the ${peer.layout === "board" ? "whiteboard" : peer.tab === "preview" ? "notes preview" : "notes"}`;
}
