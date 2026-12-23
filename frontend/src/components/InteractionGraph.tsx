import { Background, Controls, MarkerType, ReactFlow } from '@xyflow/react'
import type { Edge, Node } from '@xyflow/react'
import '@xyflow/react/dist/style.css'
import type { DemoGraph, ThreatTrace } from '../services/api'

interface InteractionGraphProps {
  graph: DemoGraph
  trace: ThreatTrace | null
}

function edgeId(source: string, target: string) {
  return JSON.stringify([source, target])
}

export default function InteractionGraph({ graph, trace }: InteractionGraphProps) {
  const nodes: Node[] = graph.agents.map((agent, index) => ({
    id: agent,
    position: index === 0 ? { x: 160, y: 0 } : { x: (index - 1) * 320, y: 80 + index * 60 },
    data: { label: agent },
  }))
  const evidence = new Map(trace?.exposures.map((event) => [
    edgeId(event.source_agent_id, event.target_agent_id),
    event.event_id === trace.flagged_event_id ? 'Flagged event' : 'Possible exposure',
  ]))
  const edges: Edge[] = graph.interactions.map(({ source, target, event_count }) => {
    const id = edgeId(source, target)
    const traceLabel = evidence.get(id)
    const count = `${event_count} ${event_count === 1 ? 'interaction' : 'interactions'}`
    const edge: Edge = { id, source, target, label: count }
    if (!traceLabel) return edge

    const color = '#a14319'
    return {
      ...edge,
      label: `${count} · ${traceLabel}`,
      style: { stroke: color, strokeWidth: 2.5 },
      markerEnd: { type: MarkerType.ArrowClosed, color },
    }
  })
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
