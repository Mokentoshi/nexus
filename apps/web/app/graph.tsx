import {
  ReactFlow,
  Background,
  Controls,
  MiniMap,
  useNodesState,
  useEdgesState,
  addEdge,
} from "@xyflow/react";
export function Graph({
  plan,
  run,
}: {
  plan: string[];
  run: (p: string[]) => void;
}) {
  const [nodes, , change] = useNodesState(
    plan.map((label, i) => ({
      id: String(i),
      position: { x: 200, y: i * 110 },
      data: { label },
    })),
  );
  const [edges, set, edit] = useEdgesState(
    plan.slice(1).map((_, i) => ({
      id: "e" + i,
      source: String(i),
      target: String(i + 1),
      animated: true,
    })),
  );
  const ok =
    edges.length === nodes.length - 1 &&
    nodes
      .slice(1)
      .every((n, i) =>
        edges.some((e) => e.source === String(i) && e.target === n.id),
      );
  return (
    <>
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
      <button
        disabled={!ok || nodes.length !== plan.length}
        onClick={() => run(nodes.map((n) => n.data.label))}
      >
        ▷ Run validated chain
      </button>
    </>
  );
}
