"use client";

import { useRef, useState, type PointerEvent } from "react";
import { STROKE_LIMIT, type Point, type Stroke, type Whiteboard as Board } from "@/lib/workspace-api";
import styles from "./study.module.css";

type Props = { board: Board; readOnly: boolean; onChange: (board: Board) => void };

const W = 600, H = 360;
const toPoints = (stroke: Stroke) => stroke.points.map(p => `${(p.x * W).toFixed(1)},${(p.y * H).toFixed(1)}`).join(" ");

/** Shared sketch saved with the notes as one version (strokes only: the API stores no colours). */
export default function Whiteboard({ board, readOnly, onChange }: Props) {
  const [live, setLive] = useState<Point[]>([]);
  const drawing = useRef(false);
  const full = board.strokes.length >= STROKE_LIMIT;

  function point(event: PointerEvent<SVGSVGElement>): Point {
    const box = event.currentTarget.getBoundingClientRect();
    const clamp = (v: number) => Math.max(0, Math.min(1, v));
    return { x: clamp((event.clientX - box.left) / box.width), y: clamp((event.clientY - box.top) / box.height) };
  }
  function down(event: PointerEvent<SVGSVGElement>) {
    if (readOnly || full || event.button !== 0) return;
    event.preventDefault();
    event.currentTarget.setPointerCapture(event.pointerId);
    drawing.current = true;
    setLive([point(event)]);
  }
  function move(event: PointerEvent<SVGSVGElement>) {
    if (!drawing.current) return;
    const next = point(event);
    setLive(points => (points.length < 500 ? [...points, next] : points));
  }
  function up() {
    if (!drawing.current) return;
    drawing.current = false;
    if (live.length) onChange({ strokes: [...board.strokes, { points: live }] });
    setLive([]);
  }

  return (
    <div className={styles.boardWrap}>
      <svg
        role="img" aria-label="Whiteboard drawing area" viewBox={`0 0 ${W} ${H}`}
        className={`${styles.board} ${readOnly ? styles.boardReadOnly : ""}`}
        onPointerDown={down} onPointerMove={move} onPointerUp={up} onPointerCancel={up}
      >
        {board.strokes.map((stroke, i) => <polyline key={i} points={toPoints(stroke)} />)}
        {live.length > 0 && <polyline points={toPoints({ points: live })} className={styles.liveStroke} />}
      </svg>
      {!readOnly && (
        <div className={styles.boardTools}>
          <button type="button" disabled={!board.strokes.length} onClick={() => onChange({ strokes: board.strokes.slice(0, -1) })}>Undo stroke</button>
          <button type="button" disabled={!board.strokes.length} onClick={() => onChange({ strokes: [] })}>Clear board</button>
          <span className={full ? styles.warn : undefined}>{board.strokes.length}/{STROKE_LIMIT} strokes{full ? ", board is full" : ""}</span>
        </div>
      )}
    </div>
  );
}
