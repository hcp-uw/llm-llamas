const apiUrl = (import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000').replace(/\/+$/, '')

export interface DemoGraph {
  agents: string[]
  interactions: { source: string; target: string; event_count: number }[]
}

interface AgentEvent {
  event_id: string
  session_id: string
  timestamp: string
  source_agent_id: string
  target_agent_id: string
  kind: 'message' | 'handoff'
}

export interface ThreatTrace {
  flagged_event_id: string
  exposures: AgentEvent[]
}

export interface FindingTraceResult {
  session_id: string
  findings: { finding_id: string; event_id: string; detector: string; summary: string }[]
  traces: ThreatTrace[]
}

export async function getDemoGraph(signal: AbortSignal): Promise<DemoGraph> {
  const response = await fetch(`${apiUrl}/demo/graph`, { signal })
  if (!response.ok) throw new Error('Could not load sample graph')
  return response.json()
}

export async function runDemoTrace(): Promise<FindingTraceResult> {
  const demo = await fetch(`${apiUrl}/demo/findings`)
  if (!demo.ok) throw new Error('Could not load sample findings')

  const response = await fetch(`${apiUrl}/security/trace-findings`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: await demo.text(),
  })
  if (!response.ok) throw new Error('Could not run the threat trace')
  return response.json()
}
