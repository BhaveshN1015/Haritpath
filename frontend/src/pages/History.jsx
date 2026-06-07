import { useState, useEffect } from 'react'
import { getLogs } from '../api'
import LogResult from '../components/chat/LogResult'
import styles from './History.module.css'

export default function History() {
  const [logs, setLogs] = useState([])
  const [selected, setSelected] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    getLogs()
      .then((res) => {
        setLogs(res.data)
        if (res.data.length > 0) setSelected(res.data[0])
      })
      .catch(console.error)
      .finally(() => setLoading(false))
  }, [])

  if (loading) return <div className={styles.loading}><div className={styles.spinner} /></div>

  return (
    <div className="page-wide">
      <h1 className={styles.title}>History <span className={styles.sub}>(last 30 days)</span></h1>

      {logs.length === 0 ? (
        <div className={styles.empty}>
          <p>No logs yet. Start by logging your day!</p>
        </div>
      ) : (
        <div className={styles.layout}>
          <div className={styles.sidebar}>
            {logs.map((log) => (
              <button
                key={log.id}
                className={`${styles.logItem} ${selected?.id === log.id ? styles.logItemActive : ''}`}
                onClick={() => setSelected(log)}
              >
                <div className={styles.logDate}>
                  {new Date(log.log_date).toLocaleDateString('en-IN', { weekday: 'short', day: 'numeric', month: 'short' })}
                </div>
                <div className={styles.logMetrics}>
                  <span className={styles.logSpend}>₹{Number(log.total_spend_inr).toFixed(0)}</span>
                  <span className={styles.logCo2}>{Number(log.total_co2_kg).toFixed(1)} kg</span>
                </div>
              </button>
            ))}
          </div>
          <div className={styles.detail}>
            {selected ? <LogResult log={selected} /> : <p className={styles.selectHint}>Select a day to see details</p>}
          </div>
        </div>
      )}
    </div>
  )
}
