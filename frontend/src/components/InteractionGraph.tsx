import { useMemo } from 'react'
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
  const nodes = useMemo(() => graph.agents.map<Node>((agent, index) => ({
    id: agent,
    position: index === 0 ? { x: 138, y: 0 } : { x: (index - 1) * 252, y: 80 + index * 64 },
    data: { label: agent },
  })), [graph.agents])
  const evidence = new Map(trace?.exposures.map((event) => [
    edgeId(event.source_agent_id, event.target_agent_id),
    event.event_id === trace.flagged_event_id ? 'Flagged event' : 'Possible exposure',
  ]))
  const edges: Edge[] = graph.interactions.map(({ source, target, event_count }) => {
    const id = edgeId(source, target)
    const traceLabel = evidence.get(id)
    const count = `${event_count} ${event_count === 1 ? 'interaction' : 'interactions'}`
    const edge: Edge = {
      id,
      source,
      target,
      label: count,
      ariaLabel: `${source} to ${target}, ${count}${traceLabel ? `, ${traceLabel}` : ''}`,
      markerEnd: { type: MarkerType.ArrowClosed, color: '#70809d' },
    }
    if (!traceLabel) return edge

    const color = traceLabel === 'Flagged event' ? '#ff91a2' : '#efbd70'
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
        colorMode="dark"
        defaultEdgeOptions={{
          labelBgPadding: [6, 4],
          labelBgBorderRadius: 5,
        }}
        nodesDraggable={false}
        nodesConnectable={false}
        fitView
        fitViewOptions={{ padding: 0.17 }}
      >
        <Background color="#28344b" gap={18} size={1.3} />
        <Controls showInteractive={false} />
      </ReactFlow>
    </div>
  )
}
