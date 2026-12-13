import {
  ReactFlow,
  Background,
  Controls,
  MiniMap,
  useNodesState,
  useEdgesState,
  addEdge,
  type Node,
  type Edge,
} from "@xyflow/react";
import { useState, useEffect } from "react";
export function Graph({
  plan,
  run,
}: {
  plan: string[];
  run: (p: string[]) => void;
}) {
  const key = "nexus:v1:" + plan.join("-");
  const [nodes, setNodes, change] = useNodesState<Node<{ label: string }>>(
    plan.map((label, i) => ({
      id: String(i),
      position: { x: 200, y: i * 110 },
      data: { label },
    })),
  );
  const [edges, set, edit] = useEdgesState<Edge>(
    plan.slice(1).map((_, i) => ({
      id: "e" + i,
      source: String(i),
      target: String(i + 1),
      animated: true,
    })),
  );
  const [rev, V] = useState(0);
  useEffect(() => {
    V(Number(localStorage.getItem(key)));
  }, [key]);
  const ordered: string[] = [];
  let current = nodes.find((n) => !edges.some((e) => e.target === n.id));
  while (current && ordered.length < nodes.length) {
    ordered.push(current.data.label);
    const next: Edge | undefined = edges.find((e) => e.source === current?.id);
    current = nodes.find((n) => n.id === next?.target);
  }
  const extra = ["wait", "approval", "validate"];
  const ok =
    !current &&
    edges.length === nodes.length - 1 &&
    ordered.length === nodes.length &&
    ordered.length <= 15 &&
    JSON.stringify(ordered.filter((x) => !extra.includes(x))) ===
      JSON.stringify(plan) &&
    plan.includes(ordered[0]) &&
    ordered.at(-1) === plan.at(-1);
  function insert(i: number, label: string) {
    const edge = edges[i],
      id = crypto.randomUUID();
    const from = nodes.find((n) => n.id === edge.source)!;
    setNodes((a) => [
      ...a.map((n) =>
        n.position.y > from.position.y
          ? { ...n, position: { ...n.position, y: n.position.y + 110 } }
          : n,
      ),
      {
        id,
        position: { x: from.position.x, y: from.position.y + 110 },
        data: { label },
      },
    ]);
    set((a) => [
      ...a.filter((e) => e.id !== edge.id),
      { ...edge, target: id },
      { id, source: id, target: edge.target, animated: true },
    ]);
  }
  const encoded = JSON.stringify({ nodes, edges });
  return (
    <>
      <div className="line" style={{ flexWrap: "wrap" }}>
        {extra.map((x) => (
          <button
            key={x}
            disabled={!ok || !edges.length || nodes.length >= 15}
            onClick={() =>
              insert(
                edges.findIndex((e) => e.target === String(plan.length - 1)),
                x,
              )
            }
          >
            + {x}
          </button>
        ))}
        <button
          disabled={!ok}
          onClick={() => {
            localStorage.setItem(key + ":" + (rev + 1), encoded);
            localStorage.setItem(key, String(rev + 1));
            V(rev + 1);
          }}
        >
          Save v{rev + 1}
        </button>
        {rev > 0 && (
          <select
            aria-label="Restore"
            style={{ width: 130 }}
            value=""
            onChange={(e) => {
              const data = JSON.parse(
                localStorage.getItem(key + ":" + e.target.value)!,
              );
              setNodes(data.nodes);
              set(data.edges);
            }}
          >
            <option value="" disabled>
              Restore
            </option>
            {Array.from({ length: rev }, (_, i) => (
              <option key={i} value={i + 1}>
                v{i + 1}
              </option>
            ))}
          </select>
        )}
        <a
          href={"data:application/json," + encodeURIComponent(encoded)}
          download="workflow.json"
        >
          ↓ JSON
        </a>
      </div>
      <div style={{ height: 440 }}>
        <ReactFlow
          nodes={nodes}
          edges={edges}
          onNodesChange={change}
          onEdgesChange={edit}
          onConnect={(e) => set((a) => addEdge(e, a))}
          fitView
        >
          <Background />
          <MiniMap />
          <Controls />
        </ReactFlow>
      </div>
      <button disabled={!ok} onClick={() => run(ordered)}>
        Run validated chain
      </button>
      {!ok && <p>Connect one linear chain in template order (≤15 nodes).</p>}
    </>
  );
}
