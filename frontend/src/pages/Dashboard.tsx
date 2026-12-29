import { useEffect, useState } from 'react'
import InteractionGraph from '../components/InteractionGraph'
import { getDemoGraph, runDemoTrace, type DemoGraph, type FindingTraceResult } from '../services/api'

export default function Dashboard() {
  const [status, setStatus] = useState<'checking' | 'connected' | 'unavailable'>('checking')
  const [graph, setGraph] = useState<DemoGraph | null>(null)
  const [result, setResult] = useState<FindingTraceResult | null>(null)
  const [selectedEventId, setSelectedEventId] = useState<string | null>(null)
  const [tracing, setTracing] = useState(false)
  const [traceError, setTraceError] = useState('')
  const traces = result?.traces ?? []
  const trace = traces.find((item) => item.flagged_event_id === selectedEventId) ?? traces[0] ?? null
  const findings = result?.findings.filter((finding) => finding.event_id === trace?.flagged_event_id) ?? []
  const eventCount = graph?.interactions.reduce((total, edge) => total + edge.event_count, 0)
  const statusText = {
    checking: 'Checking backend',
    connected: 'Backend connected',
    unavailable: 'Backend unavailable',
  }[status]

  useEffect(() => {
    const request = new AbortController()
    getDemoGraph(request.signal).then(
      (graph) => {
        if (!request.signal.aborted) {
          setGraph(graph)
          setStatus('connected')
        }
      },
      () => {
        if (!request.signal.aborted) setStatus('unavailable')
      },
    )
    return () => request.abort()
  }, [])

  async function traceSample() {
    setTracing(true)
    setTraceError('')
    try {
      setResult(await runDemoTrace())
    } catch {
      setTraceError('Could not run the sample trace. Try again.')
    } finally {
      setTracing(false)
    }
  }

  return (
    <div className="dashboard">
      <header className="topbar">
        <div className="topbar-content">
          <div className="brand">
            <span className="brand-mark" aria-hidden="true" />
            <span>LLM Llamas</span>
          </div>
          <p className="connection-status" data-status={status} role="status">{statusText}</p>
        </div>
      </header>

      <main>
        <div className="page-heading">
          <div>
            <h1>Threat trace</h1>
            <p>Review sample findings and follow possible exposure between agents.</p>
          </div>
          <div className="trace-action">
            <button
              className="trace-button"
              type="button"
              disabled={!graph || tracing}
              onClick={traceSample}
            >
              {tracing ? 'Running trace…' : 'Run sample trace'}
            </button>
            {traceError && <p className="trace-error" role="alert">{traceError}</p>}
          </div>
        </div>

        <div className="workspace">
          <aside className="findings-panel panel" aria-labelledby="findings-title" aria-busy={tracing}>
            <div className="panel-heading">
              <h2 id="findings-title">Flagged interactions</h2>
              {result && <span className="finding-count">{traces.length}</span>}
            </div>
            {traces.length > 0 ? (
              <ul className="finding-list" aria-label="Select a flagged interaction">
                {traces.map((item) => {
                  const event = item.exposures[0]
                  return (
                    <li key={item.flagged_event_id}>
                      <button
                        type="button"
                        className="finding-option"
                        aria-pressed={trace?.flagged_event_id === item.flagged_event_id}
                        onClick={() => setSelectedEventId(item.flagged_event_id)}
                      >
                        <strong>{event.source_agent_id} → {event.target_agent_id}</strong>
                        <code>{item.flagged_event_id}</code>
                      </button>
                    </li>
                  )
                })}
              </ul>
            ) : (
              <p className="empty-findings">
                {result ? 'No flagged interactions in this session.' : 'Run the sample trace to see what was flagged.'}
              </p>
            )}
            <div className="finding-detail" aria-live="polite">
              {findings.length > 0 && (
                <div className="finding-reasons">
                  <h3>Why it was flagged</h3>
                  <ul>
                    {findings.map((finding) => (
                      <li key={finding.finding_id}>
                        <p>{finding.summary}</p>
                        <small>{finding.detector}</small>
                      </li>
                    ))}
                  </ul>
                </div>
              )}
              {trace && (
                <div className="trace-evidence">
                  <h3>Exposure evidence</h3>
                  <ol className="trace-events">
                    {trace.exposures.map((event, index) => (
                      <li key={event.event_id} data-kind={index === 0 ? 'flagged' : 'exposure'}>
                        <div className="evidence-meta">
                          <span>{index === 0 ? 'Flagged event' : 'Possible exposure'}</span>
                          <code>{event.event_id}</code>
                        </div>
                        <strong>{event.source_agent_id} → {event.target_agent_id}</strong>
                      </li>
                    ))}
                  </ol>
                </div>
              )}
            </div>
          </aside>

          <section className="graph-panel panel" aria-labelledby="graph-title">
            <div className="panel-heading">
              <h2 id="graph-title">Interaction graph</h2>
              {graph && <p>{graph.agents.length} agents · {eventCount} interactions</p>}
            </div>
            {graph ? (
              <>
                <InteractionGraph graph={graph} trace={trace} />
                <ul className="graph-legend" aria-label="Graph legend">
                  <li><i aria-hidden="true" />Interaction</li>
                  <li data-kind="flagged"><i aria-hidden="true" />Flagged event</li>
                  <li data-kind="exposure"><i aria-hidden="true" />Possible exposure</li>
                </ul>
              </>
            ) : (
              <div className="graph-placeholder">
                {status === 'unavailable' ? 'Could not load the sample graph.' : 'Loading interaction graph…'}
              </div>
            )}
          </section>
        </div>
      </main>
    </div>
  )
}
