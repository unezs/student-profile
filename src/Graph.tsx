import { graphlib, layout } from "@dagrejs/dagre";
import { useRef, useEffect, useState } from "react";
import { Check, Minus, Plus, Maximize2 } from "lucide-react";
import { Catalog, Scores } from "./model";

export function Graph({
  c,
  scores,
  target,
  edit,
}: {
  c: Catalog;
  scores: Scores;
  target: Scores;
  edit: (id: number) => void;
}) {
  const [mine, setMine] = useState(false),
    [zoom, setZoom] = useState(1);
  const ids = Object.keys(mine ? scores : target)
    .map(Number)
    .filter((i) => !mine || scores[i] > 0);
  const edges = c.edges.filter(([a, b]) => ids.includes(a) && ids.includes(b));
  const connected = new Set(edges.flat());
  const graph = new graphlib.Graph().setGraph({
    nodesep: 16,
    ranksep: 56,
    marginx: 12,
    marginy: 22,
  });
  for (const id of connected)
    graph.setNode(String(id), { width: 166, height: 48 });
  for (const [a, b] of edges) graph.setEdge(String(a), String(b), {});
  if (connected.size) layout(graph);
  const loose = ids.filter((i) => !connected.has(i));
  const rawWidth = graph.graph().width || 0;
  const width = Math.max(rawWidth, Math.min(3, loose.length) * 182);
  const offset = (width - rawWidth) / 2;
  const top = graph.graph().height || 0;
  const height = top + Math.ceil(loose.length / 3) * 70 + 12;
  const pos: Record<number, number[]> = {};
  for (const id of connected) {
    const { x, y } = graph.node(String(id));
    pos[id] = [x + offset, y];
  }
  loose.forEach((id, i) => {
    const col = i % 3;
    pos[id] = [
      width / 2 + (col - (Math.min(3, loose.length - i + col) - 1) / 2) * 182,
      top + 42 + Math.floor(i / 3) * 70,
    ];
  });
  const frame = useRef<HTMLDivElement>(null);
  const [available, setAvailable] = useState(700);
  useEffect(() => {
    const observer = new ResizeObserver(([entry]) =>
      setAvailable(entry.contentRect.width),
    );
    observer.observe(frame.current!);
    return () => observer.disconnect();
  }, []);
  const ratio = Math.max(0.74, Math.min(1, (available - 4) / width)) * zoom;

  return (
    <>
      <div className="toolbar">
        <div className="switch">
          {["Специальность", "Мои навыки"].map((v, i) => (
            <button
              key={v}
              aria-pressed={mine === !!i}
              onClick={() => {
                setMine(!!i);
                setZoom(1);
              }}
            >
              {v}
            </button>
          ))}
        </div>
        <div className="tools">
          <button
            title="Уменьшить"
            onClick={() => setZoom(Math.max(0.65, zoom - 0.15))}
          >
            <Minus />
          </button>
          <button title="Сбросить масштаб" onClick={() => setZoom(1)}>
            <Maximize2 />
          </button>
          <button
            title="Увеличить"
            onClick={() => setZoom(Math.min(2, zoom + 0.15))}
          >
            <Plus />
          </button>
        </div>
      </div>
      <div className="canvas" ref={frame}>
        {ids.length ? (
          <div
            className="diagram"
            style={{ width: width * ratio, height: height * ratio }}
          >
            <div
              style={{
                width,
                height,
                transform: "scale(" + ratio + ")",
                transformOrigin: "top left",
              }}
            >
              <svg width={width} height={height}>
                <defs>
                  <marker
                    id="tip"
                    viewBox="0 0 8 8"
                    refX="7"
                    refY="4"
                    markerWidth="6"
                    markerHeight="6"
                    orient="auto"
                  >
                    <path d="M0 0 L8 4 L0 8Z" fill="#969bb4" />
                  </marker>
                </defs>
                {edges.map(([a, b]) => {
                  const points: {x:number;y:number}[] = graph.edge(String(a), String(b)).points;
                  return (
                    <path
                      key={a + "-" + b}
                      d={
                        "M" +
                        points
                          .map(({ x, y }) => [x + offset, y].join(","))
                          .join(" L")
                      }
                      stroke="#a3a9c0"
                      fill="none"
                      strokeWidth="1.6"
                      markerEnd="url(#tip)"
                    />
                  );
                })}
              </svg>
              {ids.map((i) => {
                const n = scores[i] || 0,
                  t = target[i],
                  ok = t ? n >= t : false;
                return (
                  <button
                    className={
                      "node " + (ok ? "done" : n && t ? "partial" : "")
                    }
                    key={i}
                    style={{ left: pos[i][0] - 83, top: pos[i][1] - 24 }}
                    onClick={() => edit(i)}
                  >
                    <span>{c.skills[i]}</span>
                    <b>
                      {ok ? <Check /> : null}
                      {n}
                      {!mine && "/" + t}
                    </b>
                  </button>
                );
              })}
            </div>
          </div>
        ) : (
          <p>Укажите уровни навыков в профиле</p>
        )}
      </div>
      <footer>
        {mine ? (
          <span>Уровень навыка от 1 до 3</span>
        ) : (
          <>
            <span>
              <i className="dot green" />
              Освоено
            </span>
            <span>
              <i className="dot purple" />
              Повысить уровень
            </span>
            <span>
              <i className="dot" />
              Изучить
            </span>
          </>
        )}
      </footer>
    </>
  );
}
