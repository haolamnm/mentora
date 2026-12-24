"use client";

/**
 * When2meet-style week grid for booking (Tri's review 17 Nov). Seven day columns in
 * Vietnam time, 30-minute rows. Learners see each open time as a block where it falls
 * in the week and click one to hold it; their own sessions are drawn as busy blocks.
 * Mentors drag down a day column to paint a range, then publish it as one or more
 * sessions. Only the existing slot API is used: painting ends in POST /slots calls.
 */
import { useEffect, useMemo, useRef, useState, type PointerEvent } from "react";
import { DURATIONS, minutesOf, type Booking, type Slot } from "@/lib/booking-api";
import styles from "./week.module.css";

const VN = "Asia/Ho_Chi_Minh";
const ROW = 22; // px per 30 minutes
const STATE_TEXT = { available: "Open", held_by_you: "Held for you", held: "Someone is booking this", booked: "Booked" } as const;

/** Vietnam-time date key (YYYY-MM-DD) and minute of day for an instant. */
function vn(iso: string | number) {
  const parts = new Intl.DateTimeFormat("en-CA", { timeZone: VN, year: "numeric", month: "2-digit", day: "2-digit", hour: "2-digit", minute: "2-digit", hourCycle: "h23" })
    .formatToParts(new Date(iso));
  const get = (t: string) => parts.find(p => p.type === t)?.value ?? "00";
  return { key: `${get("year")}-${get("month")}-${get("day")}`, minute: Number(get("hour")) * 60 + Number(get("minute")) };
}
const addDays = (key: string, n: number) => new Date(Date.parse(`${key}T00:00:00Z`) + n * 86_400_000).toISOString().slice(0, 10);
const daysBetween = (a: string, b: string) => Math.round((Date.parse(`${b}T00:00:00Z`) - Date.parse(`${a}T00:00:00Z`)) / 86_400_000);
const toIso = (key: string, minute: number) => new Date(`${key}T${String(Math.floor(minute / 60)).padStart(2, "0")}:${String(minute % 60).padStart(2, "0")}:00+07:00`).toISOString();
const hhmm = (minute: number) => `${String(Math.floor(minute / 60) % 24).padStart(2, "0")}:${String(minute % 60).padStart(2, "0")}`;
const dayName = (key: string, style: "short" | "long" = "short") => new Intl.DateTimeFormat("en-GB", { weekday: style, day: "numeric", month: "short", timeZone: "UTC" }).format(new Date(`${key}T00:00:00Z`));
const slotLabel = (s: Slot) => {
  const a = vn(s.starts_at);
  return `${dayName(a.key)}, ${hhmm(a.minute)}, ${minutesOf(s)} minutes, ${STATE_TEXT[s.state]}`;
};

export type Painted = { day: string; from: number; to: number };

type Props = {
  slots: Slot[];
  bookings?: Booking[];
  selectedId?: string;
  mode: "learner" | "mentor";
  disabled?: boolean;
  showMentor?: boolean;
  now: number;
  /** Instant to bring into view (e.g. the time a mentor just published). */
  focus?: string;
  onPick?: (slot: Slot) => void;
  onPublish?: (startsAt: string[], minutes: number, label: string) => void;
};

export default function WeekGrid({ slots, bookings = [], selectedId, mode, disabled, showMentor, now, focus, onPick, onPublish }: Props) {
  const today = vn(now).key;
  // Start on today, or on the first day that has something to act on if this week is empty.
  const [start, setStart] = useState(() => {
    const first = slots.find(s => s.state === "held_by_you") ?? slots.filter(s => s.state === "available").sort((a, b) => a.starts_at.localeCompare(b.starts_at))[0];
    const key = first ? vn(first.starts_at).key : today;
    return daysBetween(today, key) >= 7 ? key : today;
  });
  useEffect(() => {
    if (!focus) return;
    const key = vn(focus).key;
    const offset = daysBetween(start, key);
    if (offset < 0 || offset >= 7) void Promise.resolve().then(() => setStart(daysBetween(today, key) < 7 ? today : key));
  }, [focus]); // eslint-disable-line react-hooks/exhaustive-deps

  const days = useMemo(() => Array.from({ length: 7 }, (_, i) => addDays(start, i)), [start]);
  const inWeek = (key: string) => days.includes(key);
  const mine = bookings.filter(b => b.status === "confirmed");
  // A booked slot that is one of your own sessions is drawn as yours, not as "taken".
  const mineAt = new Set(mine.map(b => `${b.mentor_id}|${Date.parse(b.starts_at)}`));
  const isMine = (s: Slot) => s.state === "booked" && mineAt.has(`${s.mentor_id}|${Date.parse(s.starts_at)}`);
  const slotStarts = new Set(slots.map(s => `${s.mentor_id}|${Date.parse(s.starts_at)}`));

  // Rows cover 08:00–22:00, stretched to fit anything in this week (some slots are early).
  const [top, bottom] = useMemo(() => {
    let lo = 8 * 60, hi = 22 * 60;
    for (const item of [...slots, ...mine]) {
      const a = vn(item.starts_at);
      if (!inWeek(a.key)) continue;
      const end = a.minute + minutesOf(item);
      lo = Math.min(lo, Math.floor(a.minute / 60) * 60);
      hi = Math.max(hi, Math.min(24 * 60, Math.ceil(end / 60) * 60));
    }
    return [lo, hi];
  }, [slots, mine, days]); // eslint-disable-line react-hooks/exhaustive-deps
  const rows = (bottom - top) / 30;

  // Mentor painting: pointer down in a day column, drag, release.
  const [paint, setPaint] = useState<Painted | null>(null);
  const [painting, setPainting] = useState(false);
  const anchor = useRef(0);
  const [length, setLength] = useState<number>(60);
  const [paintError, setPaintError] = useState("");
  const indexAt = (event: PointerEvent<HTMLDivElement>) => {
    const rect = event.currentTarget.getBoundingClientRect();
    return Math.min(rows - 1, Math.max(0, Math.floor((event.clientY - rect.top) / ROW)));
  };
  function down(day: string, event: PointerEvent<HTMLDivElement>) {
    if (mode !== "mentor" || disabled || (event.target as HTMLElement).closest("button")) return;
    const i = indexAt(event);
    if (Date.parse(toIso(day, top + i * 30)) <= now) { setPaintError("Pick a time in the future."); return; }
    event.currentTarget.setPointerCapture(event.pointerId);
    anchor.current = i; setPaintError(""); setPainting(true);
    setPaint({ day, from: top + i * 30, to: top + (i + 1) * 30 });
  }
  function move(day: string, event: PointerEvent<HTMLDivElement>) {
    if (!painting || !paint || paint.day !== day) return;
    const i = indexAt(event);
    const a = Math.min(anchor.current, i), b = Math.max(anchor.current, i);
    setPaint({ day, from: top + a * 30, to: top + (b + 1) * 30 });
  }

  const paintedMinutes = paint ? paint.to - paint.from : 0;
  const chunk = Math.min(length, paintedMinutes);
  const count = paint && chunk >= 30 ? Math.floor(paintedMinutes / chunk) : 0;
  const paintLabel = paint ? `${dayName(paint.day, "long")}, ${hhmm(paint.from)}–${hhmm(paint.to)}` : "";

  return (
    <div className={styles.wrap} data-testid="week-grid" data-mode={mode}>
      <div className={styles.toolbar}>
        <button type="button" onClick={() => setStart(addDays(start, -7) < today ? today : addDays(start, -7))} disabled={start <= today} aria-label="Previous week">←</button>
        <strong data-testid="week-range">{dayName(days[0])} – {dayName(days[6])}</strong>
        <button type="button" onClick={() => setStart(addDays(start, 7))} aria-label="Next week">→</button>
        {start !== today && <button type="button" className={styles.today} onClick={() => setStart(today)}>Today</button>}
        <span className={styles.legend} aria-hidden="true">
          <i className={styles.lOpen} /> Open <i className={styles.lTaken} /> Taken <i className={styles.lMine} /> {mode === "mentor" ? "Booked with you" : "Your session"}
        </span>
      </div>

      {mode === "mentor" && <p className={styles.howto}>Drag down a day to paint when you are free, then publish it as sessions.</p>}

      <div className={styles.scroller}>
        <div className={styles.grid} style={{ gridTemplateRows: `auto ${rows * ROW}px` }}>
          <div />
          {days.map(key => <div key={key} className={`${styles.dayHead} ${key === today ? styles.isToday : ""}`} title={dayName(key, "long")}><span>{dayName(key).split(" ")[0]}</span> <b>{dayName(key).split(" ").slice(1).join(" ")}</b></div>)}
          <div className={styles.times} aria-hidden="true">
            {Array.from({ length: rows / 2 }, (_, i) => <span key={i} style={{ top: i * 2 * ROW }}>{hhmm(top + i * 60)}</span>)}
          </div>
          {days.map(key => (
            <div key={key} className={`${styles.col} ${mode === "mentor" ? styles.paintable : ""}`} style={{ backgroundSize: `100% ${ROW * 2}px` }}
              onPointerDown={e => down(key, e)} onPointerMove={e => move(key, e)} onPointerUp={() => setPainting(false)} onPointerCancel={() => setPainting(false)}
              role="group" aria-label={dayName(key, "long")}>
              {mine.filter(b => vn(b.starts_at).key === key && !slotStarts.has(`${b.mentor_id}|${Date.parse(b.starts_at)}`)).map(b => {
                const a = vn(b.starts_at);
                return <div key={b.id} className={styles.busy} style={{ top: (a.minute - top) / 30 * ROW, height: minutesOf(b) / 30 * ROW - 2 }}
                  title={`${b.topic} (${mode === "mentor" ? b.learner_name : b.mentor_name})`}><span>{hhmm(a.minute)} {b.topic}</span></div>;
              })}
              {slots.filter(s => vn(s.starts_at).key === key).map(s => {
                const a = vn(s.starts_at);
                const taken = s.state === "booked" || s.state === "held";
                const caption = `${isMine(s) ? (mode === "mentor" ? "Booked" : "Yours") : `${minutesOf(s)}m`}${showMentor ? ` · ${s.mentor_name.replace(/\s*\(.*\)$/, "")}` : ""}`;
                return (
                  <button key={s.id} type="button" data-testid="slot" data-state={s.state} aria-pressed={selectedId === s.id}
                    aria-label={`${hhmm(a.minute)} ${caption}, ${slotLabel(s)}${isMine(s) ? (mode === "mentor" ? ", booked with you" : ", your session") : ""}`} disabled={disabled || mode !== "learner" || taken} onClick={() => onPick?.(s)}
                    className={`${styles.block} ${styles[s.state]} ${isMine(s) ? styles.mine : ""} ${selectedId === s.id ? styles.selected : ""}`}
                    style={{ top: (a.minute - top) / 30 * ROW, height: minutesOf(s) / 30 * ROW - 2 }}>
                    <strong>{hhmm(a.minute)}</strong>{" "}
                    <span>{caption}</span>
                  </button>
                );
              })}
              {paint?.day === key && <div className={styles.paint} style={{ top: (paint.from - top) / 30 * ROW, height: (paint.to - paint.from) / 30 * ROW - 2 }} aria-hidden="true" />}
            </div>
          ))}
        </div>
      </div>

      {mode === "mentor" && paintError && <p role="alert" className={styles.paintError}>{paintError}</p>}
      {mode === "mentor" && paint && !painting && (
        <div className={styles.publish} data-testid="painted">
          <div><strong>{paintLabel}</strong><span>{paintedMinutes} minutes painted</span></div>
          <label>Each session
            <select value={length} onChange={e => setLength(Number(e.target.value))}>
              {DURATIONS.map(m => <option key={m} value={m}>{m} minutes</option>)}
            </select>
          </label>
          <button type="button" className={styles.go} disabled={disabled || count === 0}
            onClick={() => { onPublish?.(Array.from({ length: count }, (_, i) => toIso(paint.day, paint.from + i * chunk)), chunk, paintLabel); setPaint(null); }}>
            {count > 1 ? `Publish ${count} × ${chunk}-minute sessions` : `Publish ${chunk}-minute session`}
          </button>
          <button type="button" className={styles.clear} onClick={() => setPaint(null)}>Clear</button>
        </div>
      )}
    </div>
  );
}
