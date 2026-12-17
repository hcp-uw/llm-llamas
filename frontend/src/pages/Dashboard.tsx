import { useEffect, useState } from 'react'
import InteractionGraph from '../components/InteractionGraph'
import { getDemoGraph, type DemoGraph } from '../services/api'

export default function Dashboard() {
  const [status, setStatus] = useState('Checking backend…')
  const [graph, setGraph] = useState<DemoGraph | null>(null)

  useEffect(() => {
    const request = new AbortController()
    getDemoGraph(request.signal).then(
      (graph) => {
        if (!request.signal.aborted) {
          setGraph(graph)
          setStatus('Backend connected')
        }
      },
      () => {
        if (!request.signal.aborted) setStatus('Could not load sample graph')
      },
    )
    return () => request.abort()
  }, [])

  return (
    <main>
      <header>
        <h1>LLM Llamas</h1>
        <p role="status">{status}</p>
      </header>
      <section aria-labelledby="graph-title">
        <h2 id="graph-title">Sample agent interactions</h2>
        {graph && <InteractionGraph graph={graph} />}
      </section>
    </main>
  )
}
