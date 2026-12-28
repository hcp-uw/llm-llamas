import { useEffect, useState } from 'react'
import InteractionGraph from '../components/InteractionGraph'
import { getDemoGraph, runDemoTrace, type DemoGraph, type ThreatTrace } from '../services/api'

export default function Dashboard() {
  const [status, setStatus] = useState('Checking backend…')
  const [graph, setGraph] = useState<DemoGraph | null>(null)
  const [trace, setTrace] = useState<ThreatTrace | null>(null)
  const [tracing, setTracing] = useState(false)
  const [traceError, setTraceError] = useState('')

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

  async function traceSample() {
    setTracing(true)
    setTraceError('')
    try {
      setTrace(await runDemoTrace())
    } catch {
      setTraceError('Could not run the sample trace. Try again.')
    } finally {
      setTracing(false)
    }
  }

  return (
    <main>
      <header>
        <h1>LLM Llamas</h1>
        <p role="status">{status}</p>
      </header>
      <section aria-labelledby="graph-title">
        <h2 id="graph-title">Sample agent interactions</h2>
        {graph && (
          <>
            <button className="trace-button" type="button" disabled={tracing} onClick={traceSample}>
              {tracing ? 'Running trace…' : 'Run sample trace'}
            </button>
            {traceError && <p role="alert">{traceError}</p>}
            <InteractionGraph graph={graph} trace={trace} />
            <div aria-live="polite">
              {trace && (
                <>
                  <h3>Exposure evidence</h3>
                  <ol className="trace-events">
                    {trace.exposures.map((event) => (
                      <li key={event.event_id}>
                        <strong>{event.source_agent_id} → {event.target_agent_id}</strong>
                        {' · '}
                        {event.event_id === trace.flagged_event_id ? 'Flagged event' : 'Possible exposure'}
                        {' · '}
                        <code>{event.event_id}</code>
                      </li>
                    ))}
                  </ol>
                </>
              )}
            </div>
          </>
        )}
      </section>
    </main>
  )
}
