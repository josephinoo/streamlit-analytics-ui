// Mounts the built bundle in a fake DOM: catches bundling errors like an undefined jsx().
import { Window } from "happy-dom";
import { expect, test } from "bun:test";

const win = new Window({ url: "http://localhost/" });
Object.assign(globalThis, {
  window: win, document: win.document, navigator: win.navigator,
  HTMLElement: win.HTMLElement, Element: win.Element, Node: win.Node,
  getComputedStyle: win.getComputedStyle.bind(win),
  requestAnimationFrame: (f) => setTimeout(f, 0),
  ResizeObserver: class { observe() {} unobserve() {} disconnect() {} },
  DOMMatrixReadOnly: class { constructor() { this.m22 = 1; } },
});

test("mounts nodes, metric and slider", async () => {
  const { default: mount } = await import(
    "../../src/streamlit_analytics_ui/components/diagrams/frontend/diagram.js"
  );
  const parent = document.createElement("div");
  document.body.appendChild(parent);
  const calls = [];
  mount({
    parentElement: parent,
    setStateValue: (k, v) => calls.push([k, v]),
    setTriggerValue: (k, v) => calls.push([k, v]),
    data: {
      nodes: [
        { id: "a", label: "a", x: 0, y: 0, controls: [
          { type: "metric", key: "m", label: "Revenue", value: "$1k", delta: "+2%", chart: [1, 3, 2] },
          { type: "slider", key: "s", label: "Budget", value: 5 },
        ] },
        { id: "b", label: "b", x: 0, y: 200, controls: [] },
      ],
      edges: [{ id: "e0", source: "a", target: "b", label: "" }],
      values: { a: { s: 5 }, b: {} }, focus: null, near: ["a", "b"],
      direction: "down", height: 400, dark: false,
      theme: { primary: "#55f", muted: "#777", success: "#0a0", danger: "#d00",
               text: "#111", background: "#fff", surface: "#eee", border: "#ddd" },
    },
  });
  await new Promise((r) => setTimeout(r, 50));
  const html = parent.innerHTML;
  expect(html).toContain("sau-node");
  expect(html).toContain("Revenue");
  expect(html).toContain('type="range"');
});
