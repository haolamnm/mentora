"use client";

import {
  useCallback, useEffect, useId, useRef, useState,
  type PointerEvent as ReactPointerEvent, type WheelEvent as ReactWheelEvent,
} from "react";
import {
  ELEMENT_LIMIT,
  type BoardBackground, type Point, type ShapeElement, type ShapeKind,
  type StickyElement, type StrokeElement, type TextElement, type Whiteboard as Board,
  type WhiteboardElement,
} from "@/lib/workspace-api";
import styles from "./study.module.css";

type Tool =
  | "select" | "pan" | "pen" | "highlighter" | "eraser"
  | "line" | "arrow" | "rect" | "ellipse" | "text" | "sticky";
type View = { zoom: number; panX: number; panY: number };
type BBox = { x: number; y: number; w: number; h: number };
type Draft = { element: ShapeElement; shift: boolean };

type Props = {
  board: Board;
  readOnly: boolean;
  onChange: (board: Board) => void;
  viewKey?: string;
};

const W = 1000;
const H = 600;
const MIN_ZOOM = 0.25;
const MAX_ZOOM = 4;
const COLORS = ["#18223B", "#2346D5", "#B8322A", "#1E6B45", "#8A3FB8", "#B4521F", "#FFE45C", "#F4A7B9"];
const WIDTHS = [2, 4, 7];
const TOOLS: { tool: Tool; label: string; icon: string; key: string }[] = [
  { tool: "select", label: "Select", icon: "↖", key: "V" },
  { tool: "pan", label: "Pan", icon: "✥", key: "Space" },
  { tool: "pen", label: "Pen", icon: "✎", key: "P" },
  { tool: "highlighter", label: "Highlighter", icon: "▰", key: "H" },
  { tool: "eraser", label: "Eraser", icon: "⌫", key: "E" },
  { tool: "line", label: "Line", icon: "／", key: "L" },
  { tool: "arrow", label: "Arrow", icon: "↗", key: "A" },
  { tool: "rect", label: "Rectangle", icon: "▭", key: "R" },
  { tool: "ellipse", label: "Ellipse", icon: "◯", key: "O" },
  { tool: "text", label: "Text", icon: "T", key: "T" },
  { tool: "sticky", label: "Sticky note", icon: "▤", key: "N" },
];
const SHAPE_TOOLS: ShapeKind[] = ["line", "arrow", "rect", "ellipse"];

const clamp = (value: number, min = 0, max = 1) => Math.max(min, Math.min(max, value));
const id = () =>
  typeof crypto !== "undefined" && "randomUUID" in crypto
    ? crypto.randomUUID()
    : `el-${Date.now()}-${Math.random().toString(36).slice(2, 8)}`;

function bbox(element: WhiteboardElement): BBox {
  if (element.kind === "stroke") {
    const xs = element.points.map(p => p.x), ys = element.points.map(p => p.y);
    return { x: Math.min(...xs), y: Math.min(...ys), w: Math.max(...xs) - Math.min(...xs), h: Math.max(...ys) - Math.min(...ys) };
  }
  if (element.kind === "shape") {
    return {
      x: Math.min(element.x1, element.x2), y: Math.min(element.y1, element.y2),
      w: Math.abs(element.x2 - element.x1), h: Math.abs(element.y2 - element.y1),
    };
  }
  if (element.kind === "sticky") {
    return { x: element.x, y: element.y, w: element.width, h: element.height };
  }
  const lines = element.text.split("\n");
  const chars = Math.max(1, ...lines.map(line => line.length));
  return {
    x: element.x, y: element.y,
    w: Math.min(0.75, chars * element.font_size * 0.55 / W),
    h: Math.min(0.5, lines.length * element.font_size * 1.25 / H),
  };
}

function inside(box: BBox, point: Point, pad = 0.01) {
  return point.x >= box.x - pad && point.x <= box.x + box.w + pad
    && point.y >= box.y - pad && point.y <= box.y + box.h + pad;
}

function distanceToSegment(point: Point, a: Point, b: Point) {
  const dx = b.x - a.x, dy = b.y - a.y;
  const length = dx * dx + dy * dy;
  if (!length) return Math.hypot(point.x - a.x, point.y - a.y);
  const t = Math.max(0, Math.min(1, ((point.x - a.x) * dx + (point.y - a.y) * dy) / length));
  return Math.hypot(point.x - (a.x + t * dx), point.y - (a.y + t * dy));
}

function hits(element: WhiteboardElement, point: Point): boolean {
  const box = bbox(element);
  if (element.kind === "stroke") {
    if (!inside(box, point, 0.015)) return false;
    for (let i = 1; i < element.points.length; i += 1) {
      if (distanceToSegment(point, element.points[i - 1], element.points[i]) < 0.018) return true;
    }
    return distanceToSegment(point, element.points[0], element.points[0]) < 0.02;
  }
  if (element.kind === "shape") {
    if (element.shape === "line" || element.shape === "arrow") {
      return distanceToSegment(point, { x: element.x1, y: element.y1 }, { x: element.x2, y: element.y2 }) < 0.02;
    }
    return inside(box, point);
  }
  return inside(box, point);
}

function hitTest(elements: WhiteboardElement[], point: Point) {
  for (let i = elements.length - 1; i >= 0; i -= 1) {
    if (hits(elements[i], point)) return elements[i];
  }
  return null;
}

function strokePath(points: Point[]) {
  const xy = points.map(p => [p.x * W, p.y * H] as const);
  if (!xy.length) return "";
  if (xy.length === 1) return `M ${xy[0][0]} ${xy[0][1]} l 0.1 0.1`;
  let path = `M ${xy[0][0]} ${xy[0][1]}`;
  for (let i = 1; i < xy.length - 1; i += 1) {
    const midX = (xy[i][0] + xy[i + 1][0]) / 2;
    const midY = (xy[i][1] + xy[i + 1][1]) / 2;
    path += ` Q ${xy[i][0]} ${xy[i][1]} ${midX} ${midY}`;
  }
  const last = xy[xy.length - 1];
  path += ` L ${last[0]} ${last[1]}`;
  return path;
}

function arrowHead(element: ShapeElement) {
  const x1 = element.x1 * W, y1 = element.y1 * H, x2 = element.x2 * W, y2 = element.y2 * H;
  const angle = Math.atan2(y2 - y1, x2 - x1);
  const size = Math.max(7, element.width * 3);
  const p1 = `${x2},${y2}`;
  const p2 = `${x2 - size * Math.cos(angle - Math.PI / 6)},${y2 - size * Math.sin(angle - Math.PI / 6)}`;
  const p3 = `${x2 - size * Math.cos(angle + Math.PI / 6)},${y2 - size * Math.sin(angle + Math.PI / 6)}`;
  return `${p1} ${p2} ${p3}`;
}

function shapeEnd(start: Point, end: Point, shift: boolean, shape: ShapeKind): Point {
  if (!shift) return end;
  if (shape === "rect" || shape === "ellipse") {
    const size = Math.max(Math.abs(end.x - start.x), Math.abs(end.y - start.y));
    return { x: clamp(start.x + Math.sign(end.x - start.x || 1) * size), y: clamp(start.y + Math.sign(end.y - start.y || 1) * size) };
  }
  const dx = end.x - start.x, dy = end.y - start.y;
  const size = Math.max(Math.abs(dx), Math.abs(dy));
  return { x: clamp(start.x + Math.sign(dx || 1) * size), y: clamp(start.y + Math.sign(dy || 1) * size) };
}

function viewFromStorage(key: string | undefined): View {
  if (!key) return { zoom: 1, panX: 0, panY: 0 };
  try {
    const raw = window.sessionStorage.getItem(`mentora:whiteboard-view:${key}`);
    if (!raw) return { zoom: 1, panX: 0, panY: 0 };
    const parsed = JSON.parse(raw) as Partial<View>;
    return {
      zoom: clamp(Number(parsed.zoom) || 1, MIN_ZOOM, MAX_ZOOM),
      panX: Number(parsed.panX) || 0,
      panY: Number(parsed.panY) || 0,
    };
  } catch {
    return { zoom: 1, panX: 0, panY: 0 };
  }
}

/** Whiteboard v2: local viewport, stored scene, versioned with notes as before. */
export default function Whiteboard({ board, readOnly, onChange, viewKey }: Props) {
  const [tool, setTool] = useState<Tool>("pen");
  const [color, setColor] = useState(COLORS[1]);
  const [width, setWidth] = useState(3);
  const [selected, setSelected] = useState<string | null>(null);
  const [editing, setEditing] = useState<string | null>(null);
  const [editValue, setEditValue] = useState("");
  const [live, setLive] = useState<Point[]>([]);
  const [draft, setDraft] = useState<Draft | null>(null);
  const [preview, setPreview] = useState<WhiteboardElement[] | null>(null);
  const [past, setPast] = useState<Board[]>([]);
  const [future, setFuture] = useState<Board[]>([]);
  const [space, setSpace] = useState(false);
  const [view, setView] = useState<View>(() => viewFromStorage(viewKey));
  const lastEmitted = useRef(JSON.stringify(board));
  const liveRef = useRef<Point[]>([]);
  const draftRef = useRef<Draft | null>(null);
  const previewRef = useRef<WhiteboardElement[] | null>(null);
  const dragRef = useRef<
    | { mode: "move" | "resize"; id: string; start: Point; original: WhiteboardElement }
    | { mode: "erase"; removed: Set<string>; base: WhiteboardElement[] }
    | { mode: "pan"; startX: number; startY: number; panX: number; panY: number }
    | null
  >(null);
  const svgRef = useRef<SVGSVGElement | null>(null);
  const patternId = useId().replace(/:/g, "");

  useEffect(() => {
    if (!viewKey) return;
    try { window.sessionStorage.setItem(`mentora:whiteboard-view:${viewKey}`, JSON.stringify(view)); } catch { /* private mode */ }
  }, [view, viewKey]);

  useEffect(() => {
    const key = JSON.stringify(board);
    if (key === lastEmitted.current) return;
    lastEmitted.current = key;
    setPast([]); setFuture([]); setSelected(null); setEditing(null);
    setPreview(null); setLive([]); setDraft(null); liveRef.current = []; draftRef.current = null; previewRef.current = null;
  }, [board]);

  const displayed = preview ?? board.elements;
  const selectedElement = selected ? displayed.find(element => element.id === selected) ?? null : null;

  const commit = useCallback((next: Board) => {
    if (readOnly || JSON.stringify(next) === JSON.stringify(board)) return;
    if (next.elements.length > ELEMENT_LIMIT) return;
    setPast(history => [...history.slice(-39), board]);
    setFuture([]);
    lastEmitted.current = JSON.stringify(next);
    onChange(next);
  }, [board, onChange, readOnly]);

  const undo = useCallback((redo = false) => {
    if (readOnly) return;
    if (redo) {
      const next = future[0];
      if (!next) return;
      setFuture(items => items.slice(1));
      setPast(items => [...items, board]);
      lastEmitted.current = JSON.stringify(next);
      onChange(next);
      return;
    }
    const previous = past[past.length - 1];
    if (!previous) return;
    setPast(items => items.slice(0, -1));
    setFuture(items => [board, ...items]);
    lastEmitted.current = JSON.stringify(previous);
    onChange(previous);
    setSelected(null);
  }, [board, future, onChange, past, readOnly]);

  const duplicate = useCallback(() => {
    if (!selectedElement) return;
    const copy = { ...selectedElement, id: id() };
    if (copy.kind === "stroke") copy.points = copy.points.map(p => ({ x: clamp(p.x + 0.02), y: clamp(p.y + 0.02) }));
    else if (copy.kind === "shape") { copy.x1 = clamp(copy.x1 + 0.02); copy.y1 = clamp(copy.y1 + 0.02); copy.x2 = clamp(copy.x2 + 0.02); copy.y2 = clamp(copy.y2 + 0.02); }
    else { copy.x = clamp(copy.x + 0.02); copy.y = clamp(copy.y + 0.02); }
    commit({ ...board, elements: [...board.elements, copy] });
    setSelected(copy.id);
  }, [board, commit, selectedElement]);

  const remove = useCallback(() => {
    if (!selected) return;
    commit({ ...board, elements: board.elements.filter(element => element.id !== selected) });
    setSelected(null);
  }, [board, commit, selected]);

  useEffect(() => {
    if (readOnly) return;
    const isField = (target: EventTarget | null) =>
      target instanceof HTMLElement && !!target.closest("input,textarea,select,[contenteditable='true']");
    function down(event: KeyboardEvent) {
      if (isField(event.target)) return;
      if (event.code === "Space") { event.preventDefault(); setSpace(true); return; }
      const key = event.key.toLowerCase();
      if ((event.metaKey || event.ctrlKey) && key === "z") {
        event.preventDefault(); undo(event.shiftKey);
        return;
      }
      if ((event.metaKey || event.ctrlKey) && key === "d") {
        event.preventDefault(); duplicate();
        return;
      }
      if (event.key === "Delete" || event.key === "Backspace") {
        if (selected) { event.preventDefault(); remove(); }
        return;
      }
      if (event.key === "Escape") { setEditing(null); setSelected(null); return; }
      const found = TOOLS.find(item => item.key.toLowerCase() === key && item.key.length === 1);
      if (found) setTool(found.tool);
    }
    function up(event: KeyboardEvent) { if (event.code === "Space") setSpace(false); }
    window.addEventListener("keydown", down);
    window.addEventListener("keyup", up);
    return () => { window.removeEventListener("keydown", down); window.removeEventListener("keyup", up); };
  }, [readOnly, selected, undo, duplicate, remove]);

  function pointFromClient(clientX: number, clientY: number): Point {
    const svg = svgRef.current;
    if (!svg) return { x: 0, y: 0 };
    const rect = svg.getBoundingClientRect();
    const px = (clientX - rect.left) * (W / rect.width);
    const py = (clientY - rect.top) * (H / rect.height);
    return { x: clamp((px - view.panX) / view.zoom / W), y: clamp((py - view.panY) / view.zoom / H) };
  }

  function pointOf(event: ReactPointerEvent<SVGSVGElement>): Point {
    return pointFromClient(event.clientX, event.clientY);
  }

  function setElements(next: WhiteboardElement[]) {
    previewRef.current = next;
    setPreview(next);
  }

  function startMove(element: WhiteboardElement, point: Point) {
    dragRef.current = { mode: "move", id: element.id, start: point, original: element };
    setElements(board.elements);
  }

  function eraseAt(point: Point) {
    const drag = dragRef.current;
    if (!drag || drag.mode !== "erase") return;
    const hit = [...drag.base].reverse().find(element => !drag.removed.has(element.id) && hits(element, point));
    if (!hit) return;
    drag.removed.add(hit.id);
    setElements(drag.base.filter(element => !drag.removed.has(element.id)));
  }

  function onPointerDown(event: ReactPointerEvent<SVGSVGElement>) {
    if (readOnly || event.button !== 0) return;
    event.preventDefault();
    event.currentTarget.setPointerCapture(event.pointerId);
    if (tool === "pan" || space) {
      dragRef.current = { mode: "pan", startX: event.clientX, startY: event.clientY, panX: view.panX, panY: view.panY };
      return;
    }
    const point = pointOf(event);
    if (tool === "select") {
      const hit = hitTest(board.elements, point);
      setSelected(hit?.id ?? null);
      if (hit) startMove(hit, point);
      return;
    }
    if (tool === "eraser") {
      dragRef.current = { mode: "erase", removed: new Set(), base: board.elements };
      setElements(board.elements);
      eraseAt(point);
      return;
    }
    if (tool === "pen" || tool === "highlighter") {
      liveRef.current = [point];
      setLive([point]);
      return;
    }
    if (tool === "text" || tool === "sticky") {
      const element: TextElement | StickyElement = tool === "text"
        ? { id: id(), kind: "text", x: point.x, y: point.y, text: "", color, font_size: 20 }
        : {
          id: id(), kind: "sticky", x: clamp(point.x, 0, 0.8), y: clamp(point.y, 0, 0.86),
          width: 0.2, height: 0.14, text: "", color: "#FFE45C",
        };
      commit({ ...board, elements: [...board.elements, element] });
      setSelected(element.id); setEditing(element.id); setEditValue("");
      return;
    }
    if (SHAPE_TOOLS.includes(tool as ShapeKind)) {
      const next: Draft = {
        element: {
          id: id(), kind: "shape", shape: tool as ShapeKind,
          x1: point.x, y1: point.y, x2: point.x, y2: point.y,
          color, width, fill: null,
        },
        shift: event.shiftKey,
      };
      draftRef.current = next; setDraft(next);
    }
  }

  function onPointerMove(event: ReactPointerEvent<SVGSVGElement>) {
    const drag = dragRef.current;
    if (drag?.mode === "pan") {
      const rect = event.currentTarget.getBoundingClientRect();
      setView(v => ({
        ...v,
        panX: drag.panX + (event.clientX - drag.startX) * (W / rect.width),
        panY: drag.panY + (event.clientY - drag.startY) * (H / rect.height),
      }));
      return;
    }
    if (!readOnly && (tool === "pen" || tool === "highlighter") && liveRef.current.length) {
      if (liveRef.current.length >= 2000) return;
      const next = [...liveRef.current, pointOf(event)];
      liveRef.current = next; setLive(next);
      return;
    }
    if (draftRef.current) {
      const point = pointOf(event);
      const end = shapeEnd({ x: draftRef.current.element.x1, y: draftRef.current.element.y1 }, point, event.shiftKey, draftRef.current.element.shape);
      const next = { ...draftRef.current, element: { ...draftRef.current.element, x2: end.x, y2: end.y }, shift: event.shiftKey };
      draftRef.current = next; setDraft(next);
      return;
    }
    if (!drag) return;
    if (drag.mode === "erase") { eraseAt(pointOf(event)); return; }
    const point = pointOf(event);
    const dx = point.x - drag.start.x, dy = point.y - drag.start.y;
    if (drag.mode === "move") {
      setElements(board.elements.map(element => {
        if (element.id !== drag.id) return element;
        return moveElement(drag.original, dx, dy);
      }));
    } else {
      const box = bbox(drag.original);
      const nextWidth = clamp(box.w + dx, 0.05, 1);
      const nextHeight = clamp(box.h + dy, 0.05, 1);
      setElements(board.elements.map(element => {
        if (element.id !== drag.id || element.kind !== "sticky") return element;
        return { ...element, width: nextWidth, height: nextHeight };
      }));
    }
  }

  function onPointerUp() {
    const drag = dragRef.current;
    dragRef.current = null;
    if (drag?.mode === "pan") return;
    if (tool === "pen" || tool === "highlighter") {
      if (liveRef.current.length) {
        const stroke: StrokeElement = {
          id: id(), kind: "stroke", tool: tool === "pen" ? "pen" : "highlighter",
          color, width: tool === "highlighter" ? Math.max(width, 10) : width,
          points: liveRef.current,
        };
        commit({ ...board, elements: [...board.elements, stroke] });
      }
      liveRef.current = []; setLive([]);
      return;
    }
    if (draftRef.current) {
      const item = draftRef.current.element;
      if (Math.abs(item.x2 - item.x1) > 0.005 || Math.abs(item.y2 - item.y1) > 0.005) {
        commit({ ...board, elements: [...board.elements, item] });
      }
      draftRef.current = null; setDraft(null);
      return;
    }
    if (previewRef.current) {
      if (JSON.stringify(previewRef.current) !== JSON.stringify(board.elements)) {
        commit({ ...board, elements: previewRef.current });
      }
      previewRef.current = null; setPreview(null);
    }
  }

  function moveElement(element: WhiteboardElement, dx: number, dy: number): WhiteboardElement {
    if (element.kind === "stroke") {
      return { ...element, points: element.points.map(p => ({ x: clamp(p.x + dx), y: clamp(p.y + dy) })) };
    }
    if (element.kind === "shape") {
      return { ...element, x1: clamp(element.x1 + dx), y1: clamp(element.y1 + dy), x2: clamp(element.x2 + dx), y2: clamp(element.y2 + dy) };
    }
    return { ...element, x: clamp(element.x + dx), y: clamp(element.y + dy) };
  }

  function startResize(event: ReactPointerEvent<SVGRectElement>, element: WhiteboardElement) {
    if (readOnly) return;
    event.stopPropagation();
    event.currentTarget.ownerSVGElement?.setPointerCapture(event.pointerId);
    dragRef.current = { mode: "resize", id: element.id, start: pointFromClient(event.clientX, event.clientY), original: element };
    setElements(board.elements);
  }

  function zoomAt(factor: number, anchor?: { x: number; y: number }) {
    setView(current => {
      const nextZoom = clamp(current.zoom * factor, MIN_ZOOM, MAX_ZOOM);
      if (!anchor) return { ...current, zoom: nextZoom };
      return {
        zoom: nextZoom,
        panX: anchor.x - (anchor.x - current.panX) * (nextZoom / current.zoom),
        panY: anchor.y - (anchor.y - current.panY) * (nextZoom / current.zoom),
      };
    });
  }

  function onWheel(event: ReactWheelEvent<SVGSVGElement>) {
    if (readOnly || (!event.ctrlKey && !event.metaKey)) return;
    event.preventDefault();
    const rect = event.currentTarget.getBoundingClientRect();
    zoomAt(event.deltaY < 0 ? 1.1 : 0.9, {
      x: (event.clientX - rect.left) * (W / rect.width),
      y: (event.clientY - rect.top) * (H / rect.height),
    });
  }

  function startEdit(element: TextElement | StickyElement) {
    if (readOnly) return;
    setSelected(element.id); setEditing(element.id); setEditValue(element.text);
  }

  function finishEdit() {
    if (!editing) return;
    const element = board.elements.find(item => item.id === editing);
    if (element && (element.kind === "text" || element.kind === "sticky")) {
      const text = editValue.trimEnd();
      if (!text) commit({ ...board, elements: board.elements.filter(item => item.id !== editing) });
      else if (text !== element.text) commit({ ...board, elements: board.elements.map(item => item.id === editing ? { ...element, text } : item) });
    }
    setEditing(null); setEditValue("");
  }

  function renderEditor(element: TextElement | StickyElement) {
    const box = bbox(element);
    const sticky = element.kind === "sticky";
    return (
      <foreignObject key={`edit-${element.id}`} x={box.x * W} y={box.y * H} width={Math.max(box.w, 0.16) * W} height={Math.max(box.h, 0.08) * H}>
        <textarea
          autoFocus value={editValue}
          aria-label={sticky ? "Sticky note text" : "Text box text"}
          onChange={event => setEditValue(event.target.value)}
          onBlur={finishEdit}
          onPointerDown={event => event.stopPropagation()}
          onKeyDown={event => {
            if (event.key === "Escape") { event.preventDefault(); finishEdit(); }
            if (event.key === "Enter" && (event.metaKey || event.ctrlKey)) { event.preventDefault(); finishEdit(); }
          }}
          style={{
            width: "100%", height: "100%", resize: "none", border: "2px solid #2346D5", padding: 8,
            background: sticky ? element.color : "#fff", color: "#18223B",
            font: `${Math.max(13, Math.min(32, element.kind === "text" ? element.font_size : 14))}px/1.35 inherit`,
            boxSizing: "border-box",
          }}
        />
      </foreignObject>
    );
  }

  function renderElement(element: WhiteboardElement) {
    if (element.kind === "stroke") {
      return (
        <path
          key={element.id} data-element-id={element.id} data-element-kind="stroke"
          d={strokePath(element.points)} fill="none" stroke={element.color}
          strokeWidth={element.width} strokeLinecap="round" strokeLinejoin="round"
          opacity={element.tool === "highlighter" ? 0.35 : 1}
          style={element.tool === "highlighter" ? { mixBlendMode: "multiply" } : undefined}
        />
      );
    }
    if (element.kind === "shape") {
      const box = bbox(element);
      const common = { fill: element.fill ?? "none", stroke: element.color, strokeWidth: element.width, strokeLinecap: "round" as const };
      if (element.shape === "line" || element.shape === "arrow") {
        return (
          <g key={element.id} data-element-id={element.id} data-element-kind="shape">
            <line x1={element.x1 * W} y1={element.y1 * H} x2={element.x2 * W} y2={element.y2 * H} {...common} />
            {element.shape === "arrow" && <polygon points={arrowHead(element)} fill={element.color} />}
          </g>
        );
      }
      return element.shape === "rect"
        ? <rect key={element.id} data-element-id={element.id} data-element-kind="shape" x={box.x * W} y={box.y * H} width={Math.max(1, box.w * W)} height={Math.max(1, box.h * H)} {...common} />
        : <ellipse key={element.id} data-element-id={element.id} data-element-kind="shape" cx={(box.x + box.w / 2) * W} cy={(box.y + box.h / 2) * H} rx={Math.max(1, box.w * W / 2)} ry={Math.max(1, box.h * H / 2)} {...common} />;
    }
    if (element.kind === "text") {
      return (
        <text key={element.id} data-element-id={element.id} data-element-kind="text" x={element.x * W} y={element.y * H} fill={element.color}
          fontSize={element.font_size} fontFamily="inherit" dominantBaseline="hanging"
          onDoubleClick={() => startEdit(element)} style={{ cursor: readOnly ? "default" : "text" }}>
          {element.text.split("\n").map((line, index) => (
            <tspan key={index} x={element.x * W} dy={index ? element.font_size * 1.25 : 0}>{line || " "}</tspan>
          ))}
        </text>
      );
    }
    return (
      <g key={element.id} data-element-id={element.id} data-element-kind="sticky" onDoubleClick={() => startEdit(element)}>
        <rect x={element.x * W} y={element.y * H} width={element.width * W} height={element.height * H}
          fill={element.color} stroke="#D5B93F" rx={4} />
        <foreignObject x={element.x * W + 6} y={element.y * H + 6} width={Math.max(1, element.width * W - 12)} height={Math.max(1, element.height * H - 12)}>
          <div style={{ width: "100%", height: "100%", overflow: "hidden", whiteSpace: "pre-wrap", font: "14px/1.35 inherit", color: "#18223B" }}>
            {element.text || "Double-click to write"}
          </div>
        </foreignObject>
      </g>
    );
  }

  const background = board.background ?? "dots";
  const selectedBox = selectedElement ? bbox(selectedElement) : null;
  const selectedEditable = selectedElement?.kind === "sticky";

  return (
    <div className={styles.boardWrap} data-testid="whiteboard">
      {!readOnly && (
        <div className={styles.boardToolbar}>
          <div className={styles.toolGroup} role="toolbar" aria-label="Whiteboard tools">
            {TOOLS.map(item => (
              <button key={item.tool} type="button" title={`${item.label} (${item.key})`}
                aria-label={item.label} aria-pressed={tool === item.tool}
                className={tool === item.tool ? styles.toolActive : ""}
                onClick={() => { setTool(item.tool); setEditing(null); }}>
                <span aria-hidden="true">{item.icon}</span>
              </button>
            ))}
          </div>
          <div className={styles.toolGroup} role="group" aria-label="Colour">
            {COLORS.map(value => (
              <button key={value} type="button" title={`Colour ${value}`} aria-label={`Colour ${value}`}
                aria-pressed={color === value} className={styles.swatch}
                style={{ background: value }} onClick={() => setColor(value)} />
            ))}
          </div>
          <label className={styles.boardSelect}>Width
            <select value={width} onChange={event => setWidth(Number(event.target.value))} aria-label="Stroke width">
              {WIDTHS.map(value => <option key={value} value={value}>{value}</option>)}
            </select>
          </label>
          <label className={styles.boardSelect}>Paper
            <select value={background} aria-label="Background" onChange={event => commit({ ...board, background: event.target.value as BoardBackground })}>
              <option value="dots">Dots</option><option value="grid">Grid</option><option value="lines">Lines</option><option value="blank">Blank</option>
            </select>
          </label>
          <div className={styles.toolGroup}>
            <button type="button" disabled={!past.length} onClick={() => undo()} title="Undo (Ctrl/Cmd+Z)">Undo</button>
            <button type="button" disabled={!future.length} onClick={() => undo(true)} title="Redo (Ctrl/Cmd+Shift+Z)">Redo</button>
            <button type="button" disabled={!board.elements.length} onClick={() => { if (window.confirm("Clear the whole whiteboard?")) commit({ ...board, elements: [] }); }}>Clear</button>
          </div>
          <div className={styles.toolGroup} aria-label="Zoom">
            <button type="button" aria-label="Zoom out" onClick={() => zoomAt(0.85)}>−</button>
            <span className={styles.zoomLabel} data-testid="zoom-label">{Math.round(view.zoom * 100)}%</span>
            <button type="button" aria-label="Zoom in" onClick={() => zoomAt(1.15)}>+</button>
            <button type="button" onClick={() => setView({ zoom: 1, panX: 0, panY: 0 })}>Fit</button>
          </div>
          <span className={styles.boardCount}>{board.elements.length}/{ELEMENT_LIMIT}</span>
          {selectedElement && (
            <div className={styles.toolGroup} role="group" aria-label="Selected object">
              <button type="button" onClick={duplicate}>Duplicate</button>
              <button type="button" onClick={remove}>Delete</button>
            </div>
          )}
        </div>
      )}

      <svg
        ref={svgRef} role="application" aria-label="Whiteboard drawing area"
        className={`${styles.board} ${readOnly ? styles.boardReadOnly : ""} ${tool === "pan" || space ? styles.boardPan : ""}`}
        viewBox={`0 0 ${W} ${H}`} onPointerDown={onPointerDown} onPointerMove={onPointerMove}
        onPointerUp={onPointerUp} onPointerCancel={onPointerUp} onWheel={onWheel}
        onDoubleClick={event => {
          if (readOnly || tool !== "select") return;
          const point = pointFromClient(event.clientX, event.clientY);
          const hit = hitTest(board.elements, point);
          if (hit && (hit.kind === "text" || hit.kind === "sticky")) startEdit(hit);
        }}
      >
        <defs>
          <pattern id={`${patternId}-dots`} width="24" height="24" patternUnits="userSpaceOnUse">
            <circle cx="2" cy="2" r="1.1" fill="#C5CEDF" />
          </pattern>
          <pattern id={`${patternId}-grid`} width="40" height="40" patternUnits="userSpaceOnUse">
            <path d="M 40 0 L 0 0 0 40" fill="none" stroke="#E2E7F1" strokeWidth="1" />
          </pattern>
          <pattern id={`${patternId}-lines`} width="40" height="24" patternUnits="userSpaceOnUse">
            <line x1="0" y1="23" x2="40" y2="23" stroke="#E2E7F1" strokeWidth="1" />
          </pattern>
        </defs>
        <rect width={W} height={H} fill="#fff" />
        <g transform={`translate(${view.panX} ${view.panY}) scale(${view.zoom})`}>
          <rect width={W} height={H} fill={background === "blank" ? "#fff" : `url(#${patternId}-${background})`} />
          {displayed.map(element => editing === element.id && (element.kind === "text" || element.kind === "sticky")
            ? renderEditor(element)
            : renderElement(element))}
          {live.length > 0 && (
            <path d={strokePath(live)} fill="none" stroke={color} strokeWidth={tool === "highlighter" ? Math.max(width, 10) : width}
              strokeLinecap="round" strokeLinejoin="round" opacity={tool === "highlighter" ? 0.35 : 1} />
          )}
          {draft && <ShapePreview element={draft.element} />}
          {selectedBox && !editing && (
            <rect x={selectedBox.x * W - 3} y={selectedBox.y * H - 3}
              width={Math.max(6, selectedBox.w * W + 6)} height={Math.max(6, selectedBox.h * H + 6)}
              fill="none" stroke="#2346D5" strokeWidth={1.5} strokeDasharray="7 5" className={styles.selectionBox} data-testid="whiteboard-selection" />
          )}
          {selectedEditable && selectedElement && !readOnly && !editing && (
            <rect x={(selectedBox!.x + selectedBox!.w) * W - 5} y={(selectedBox!.y + selectedBox!.h) * H - 5}
              width={10} height={10} fill="#fff" stroke="#2346D5" strokeWidth={2}
              className={styles.resizeHandle} data-testid="whiteboard-resize"
              onPointerDown={event => startResize(event, selectedElement)} />
          )}
        </g>
      </svg>
      {!readOnly && board.elements.length === 0 && (
        <p className={styles.boardHint}>Pick a tool and draw. Notes and board save together.</p>
      )}
      {readOnly && board.elements.length === 0 && <p className={styles.boardHint}>No whiteboard drawing was saved.</p>}
    </div>
  );
}

function ShapePreview({ element }: { element: ShapeElement }) {
  const box = bbox(element);
  return element.shape === "line" || element.shape === "arrow"
    ? <line x1={element.x1 * W} y1={element.y1 * H} x2={element.x2 * W} y2={element.y2 * H} stroke={element.color} strokeWidth={element.width} strokeDasharray="6 4" />
    : <rect x={box.x * W} y={box.y * H} width={Math.max(1, box.w * W)} height={Math.max(1, box.h * H)} fill="none" stroke={element.color} strokeWidth={element.width} strokeDasharray="6 4" />;
}
