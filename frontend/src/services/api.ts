const apiUrl = (import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000').replace(/\/+$/, '')

export interface DemoGraph {
  agents: string[]
  interactions: { source: string; target: string; event_count: number }[]
}

export async function getDemoGraph(signal: AbortSignal): Promise<DemoGraph> {
  const response = await fetch(`${apiUrl}/demo/graph`, { signal })
  if (!response.ok) throw new Error('Could not load sample graph')
  return response.json()
}
