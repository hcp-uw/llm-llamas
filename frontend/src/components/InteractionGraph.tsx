import { Background, Controls, MarkerType, ReactFlow } from '@xyflow/react'
import type { Edge, Node } from '@xyflow/react'
import '@xyflow/react/dist/style.css'
import type { DemoGraph } from '../services/api'

export default function InteractionGraph({ graph }: { graph: DemoGraph }) {
  const nodes: Node[] = graph.agents.map((agent, index) => ({
    id: agent,
    position: index === 0 ? { x: 160, y: 0 } : { x: (index - 1) * 320, y: 160 },
    data: { label: agent },
  }))
  const edges: Edge[] = graph.interactions.map(({ source, target, event_count }) => ({
    id: JSON.stringify([source, target]),
    source,
    target,
    label: `${event_count} ${event_count === 1 ? 'interaction' : 'interactions'}`,
  }))
  return (
    <div className="graph">
      <ReactFlow
        nodes={nodes}
        edges={edges}
        defaultEdgeOptions={{ markerEnd: { type: MarkerType.ArrowClosed } }}
        nodesDraggable={false}
        nodesConnectable={false}
        fitView
      >
        <Background />
        <Controls showInteractive={false} />
      </ReactFlow>
    </div>
  )
}
