// sau.diagram frontend: React Flow canvas whose nodes can hold metrics and widgets.
// Build: `bun run build` (writes the bundle into the Python package).
// Classic JSX (React.createElement): Bun bundles react/jsx-runtime as undefined.
import React, { createContext, useContext, useEffect, useMemo, useRef, useState } from "react";
// Namespace import: Bun leaves the named CJS export undefined.
import * as ReactDOMClient from "react-dom/client";
import {
  applyNodeChanges,
  Background,
  Controls,
  Handle,
  MarkerType,
  Position,
  ReactFlow,
  ReactFlowProvider,
  useReactFlow,
} from "@xyflow/react";

const createRoot = ReactDOMClient.createRoot ?? ReactDOMClient.default.createRoot;

// Values that change often (widget values, focus) go through context, so the node
// objects stay the same and React Flow does not re-measure (and hide) them on each render.
const Live = createContext(null);

const SIDES = {
  right: [Position.Right, Position.Left],
  left: [Position.Left, Position.Right],
  down: [Position.Bottom, Position.Top],
  up: [Position.Top, Position.Bottom],
};

// Stops a click on a widget from also counting as a click on the node.
const stop = (e) => e.stopPropagation();

function Sparkline({ points, color }) {
  if (!points || points.length < 2) return null;
  const min = Math.min(...points);
  const span = Math.max(...points) - min || 1;
  const xy = points.map((p, i) => [(i / (points.length - 1)) * 100, 28 - ((p - min) / span) * 26]);
  const line = xy.map(([x, y]) => `${x},${y}`).join(" ");
  return (
    <svg className="sau-spark" viewBox="0 0 100 30" preserveAspectRatio="none">
      <polygon points={`0,30 ${line} 100,30`} fill={color} opacity="0.15" />
      <polyline points={line} fill="none" stroke={color} strokeWidth="1.5" vectorEffect="non-scaling-stroke" />
    </svg>
  );
}

// Same look as st.metric: label, big value, coloured delta with arrow, optional sparkline.
function Metric({ c, theme }) {
  const delta = c.delta ?? null;
  const negative = typeof delta === "number" ? delta < 0 : String(delta ?? "").trim().startsWith("-");
  const inverse = c.delta_color === "inverse";
  const good = negative === inverse;
  const color = c.delta_color === "off" ? theme.muted : good ? theme.success : theme.danger;
  return (
    <div className="sau-metric">
      <div className="sau-metric-label">{c.label}</div>
      <div className="sau-metric-value">{String(c.value)}</div>
      {delta !== null && delta !== "" && (
        <span className="sau-metric-delta" style={{ color, background: `${color}1f` }}>
          {negative ? "↓" : "↑"} {String(delta).replace(/^[-+]/, "")}
        </span>
      )}
      <Sparkline points={c.chart} color={c.delta_color === "off" ? theme.primary : color} />
    </div>
  );
}

function Control({ node, c, value, setValue, api }) {
  const commit = (v) => setValue(node, c.key, v, true);
  const local = (v) => setValue(node, c.key, v, false);
  const label = <span className="sau-ctl-label">{c.label ?? c.key}</span>;
  switch (c.type) {
    case "slider":
      return (
        <label className="sau-ctl">
          {label}
          <span className="sau-row">
            <input
              type="range" min={c.min ?? 0} max={c.max ?? 100} step={c.step ?? 1}
              value={value} onChange={(e) => local(Number(e.target.value))}
              onPointerUp={(e) => commit(Number(e.target.value))}
              onKeyUp={(e) => commit(Number(e.target.value))}
            />
            <b>{value}</b>
          </span>
        </label>
      );
    case "number":
      return (
        <label className="sau-ctl">
          {label}
          <input type="number" min={c.min} max={c.max} step={c.step ?? 1} value={value}
            onChange={(e) => commit(Number(e.target.value))} />
        </label>
      );
    case "toggle":
      return (
        <label className="sau-ctl sau-toggle">
          <input type="checkbox" checked={!!value} onChange={(e) => commit(e.target.checked)} />
          <span className="sau-switch" />
          {label}
        </label>
      );
    case "select":
      return (
        <label className="sau-ctl">
          {label}
          <select value={value ?? ""} onChange={(e) => commit(e.target.value)}>
            {(c.options ?? []).map((o) => <option key={o} value={o}>{o}</option>)}
          </select>
        </label>
      );
    case "text":
      return (
        <label className="sau-ctl">
          {label}
          <input type="text" value={value ?? ""} placeholder={c.placeholder}
            onChange={(e) => local(e.target.value)} onBlur={(e) => commit(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && commit(e.target.value)} />
        </label>
      );
    case "button":
      return (
        <button className={`sau-btn ${c.primary ? "primary" : ""}`}
          onClick={() => api.setTriggerValue("action", { node, key: c.key })}>
          {c.label ?? c.key}
        </button>
      );
    default:
      return null;
  }
}

function WidgetNode({ data }) {
  const { spec } = data;
  const { theme, sides, values, setValue, api, focus, near } = useContext(Live);
  const dim = focus && !near.includes(spec.id);
  const selected = focus === spec.id;
  return (
    <div className={`sau-node ${selected ? "selected" : ""}`} style={{ opacity: dim ? 0.3 : 1 }}>
      <Handle type="target" position={sides[1]} />
      <div className="sau-title">{spec.label}</div>
      {spec.subtitle && <div className="sau-sub">{spec.subtitle}</div>}
      {spec.controls?.length > 0 && (
        // nodrag/nowheel: let widgets take the pointer instead of moving the canvas
        <div className="sau-body nodrag nowheel" onClick={stop} onDoubleClick={stop}>
          {spec.controls.map((c) =>
            c.type === "metric" ? (
              <Metric key={c.key} c={c} theme={theme} />
            ) : (
              <Control key={c.key} node={spec.id} c={c} value={values?.[spec.id]?.[c.key]}
                setValue={setValue} api={api} />
            ),
          )}
        </div>
      )}
      <Handle type="source" position={sides[0]} />
    </div>
  );
}

const nodeTypes = { widget: WidgetNode };

function buildNodes(specNodes, previous = []) {
  const kept = new Map(previous.map((n) => [n.id, n]));
  return specNodes.map((n) => {
    const old = kept.get(n.id);
    // Keep measured size and any dragged position; only the content is refreshed.
    return old ? { ...old, data: { spec: n } } : { id: n.id, type: "widget", position: { x: n.x, y: n.y }, data: { spec: n } };
  });
}

function Canvas({ spec, api }) {
  const { fitView } = useReactFlow();
  const [values, setValues] = useState(spec.values);
  const layoutKey = JSON.stringify(spec.nodes.map((n) => [n.id, n.x, n.y]));
  const contentKey = JSON.stringify(spec.nodes);
  const valuesKey = JSON.stringify(spec.values);
  const valuesRef = useRef(values);
  valuesRef.current = values;
  const [nodes, setNodes] = useState(() => buildNodes(spec.nodes));

  useEffect(() => setValues(spec.values), [valuesKey]);
  useEffect(() => {
    setNodes(buildNodes(spec.nodes));
    requestAnimationFrame(() => fitView({ padding: 0.15 }));
  }, [layoutKey]);
  useEffect(() => setNodes((prev) => buildNodes(spec.nodes, prev)), [contentKey]);

  const setValue = (node, key, v, commit) => {
    const next = { ...valuesRef.current, [node]: { ...valuesRef.current[node], [key]: v } };
    valuesRef.current = next;
    setValues(next);
    if (commit) api.setStateValue("inputs", next);
  };

  const t = spec.theme;
  const live = {
    theme: t, sides: SIDES[spec.direction] ?? SIDES.down, values, setValue, api,
    focus: spec.focus, near: spec.near,
  };
  const edges = useMemo(
    () =>
      spec.edges.map((e) => {
        const lit = spec.focus && (e.source === spec.focus || e.target === spec.focus);
        const color = lit ? t.primary : t.muted;
        return {
          id: e.id, source: e.source, target: e.target, type: "smoothstep",
          label: e.label || undefined, animated: !!lit,
          markerEnd: { type: MarkerType.ArrowClosed, color },
          style: { stroke: color, strokeWidth: lit ? 2 : 1.25, opacity: !spec.focus || lit ? 1 : 0.25 },
          labelStyle: { fill: t.text, fontSize: 11 },
          labelBgStyle: { fill: t.background },
        };
      }),
    [JSON.stringify(spec.edges), spec.focus, JSON.stringify(t)],
  );

  return (
    <Live.Provider value={live}>
      <ReactFlow
        nodes={nodes}
        edges={edges}
        nodeTypes={nodeTypes}
        onNodesChange={(changes) => setNodes((ns) => applyNodeChanges(changes, ns))}
        onNodeClick={(_, node) => api.setTriggerValue("clicked", node.id)}
        nodesConnectable={false}
        fitView
        fitViewOptions={{ padding: 0.15 }}
        minZoom={0.3}
        proOptions={{ hideAttribution: true }}
        colorMode={spec.dark ? "dark" : "light"}
      >
        <Background gap={18} color={t.border} />
        <Controls showInteractive={false} />
      </ReactFlow>
    </Live.Provider>
  );
}

const roots = new WeakMap();

export default function mount(component) {
  const { data, parentElement, setStateValue, setTriggerValue } = component;
  let host = parentElement.querySelector(".sau-flow-host");
  if (!host) {
    host = document.createElement("div");
    host.className = "sau-flow-host";
    parentElement.appendChild(host);
  }
  host.style.height = `${data.height}px`;
  const t = data.theme;
  Object.entries({
    "--sau-primary": t.primary, "--sau-text": t.text, "--sau-muted": t.muted,
    "--sau-bg": t.background, "--sau-surface": t.surface, "--sau-border": t.border,
  }).forEach(([k, v]) => host.style.setProperty(k, v));

  // shortcut: the root is kept for the element's lifetime (no unmount), so dragged
  // positions survive reruns; upgrade if Streamlit documents a per-rerun cleanup contract.
  let root = roots.get(host);
  if (!root) {
    root = createRoot(host);
    roots.set(host, root);
  }
  root.render(
    <ReactFlowProvider>
      <Canvas spec={data} api={{ setStateValue, setTriggerValue }} />
    </ReactFlowProvider>,
  );
}
