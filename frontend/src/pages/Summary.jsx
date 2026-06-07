import { useState, useEffect } from 'react'
import { PieChart, Pie, Cell, Tooltip, ResponsiveContainer, Legend } from 'recharts'
import { getMonthlySummaries, generateSummary } from '../api'
import styles from './Summary.module.css'

const CAT_COLORS = {
  transport: '#378ADD',
  food: '#EF9F27',
  energy: '#1D9E75',
  shopping: '#97C459',
}

export default function Summary() {
  const [summaries, setSummaries] = useState([])
  const [selected, setSelected] = useState(null)
  const [loading, setLoading] = useState(true)
  const [generating, setGenerating] = useState(false)

  useEffect(() => {
    getMonthlySummaries()
      .then((res) => {
        setSummaries(res.data)
        if (res.data.length > 0) setSelected(res.data[0])
      })
      .catch(console.error)
      .finally(() => setLoading(false))
  }, [])

  const handleGenerate = async () => {
    setGenerating(true)
    try {
      const res = await generateSummary()
      setSummaries((prev) => {
        const filtered = prev.filter((s) => s.id !== res.data.id)
        return [res.data, ...filtered]
      })
      setSelected(res.data)
    } catch (err) {
      alert(err.response?.data?.detail || 'No logs found for this month to summarise.')
    } finally {
      setGenerating(false)
    }
  }

  if (loading) return <div style={{ padding: '3rem', textAlign: 'center' }}>Loading…</div>

  const pieData = selected ? [
    { name: 'Transport', value: parseFloat(selected.transport_co2_kg) },
    { name: 'Food', value: parseFloat(selected.food_co2_kg) },
    { name: 'Energy', value: parseFloat(selected.energy_co2_kg) },
    { name: 'Shopping', value: parseFloat(selected.shopping_co2_kg) },
  ].filter((d) => d.value > 0) : []

  return (
    <div className="page-wide">
      <div className={styles.header}>
        <h1 className={styles.title}>Monthly Summary</h1>
        <button className="btn btn-primary" onClick={handleGenerate} disabled={generating}>
          {generating ? 'Generating…' : '+ Generate this month'}
        </button>
      </div>

      {summaries.length === 0 ? (
        <div className={styles.empty}>
          <p>No summaries yet. Click "Generate this month" after logging a few days.</p>
        </div>
      ) : (
        <div className={styles.layout}>
          <div className={styles.tabs}>
            {summaries.map((s) => (
              <button key={s.id}
                className={`${styles.tab} ${selected?.id === s.id ? styles.tabActive : ''}`}
                onClick={() => setSelected(s)}>
                {new Date(s.month_year).toLocaleDateString('en-IN', { month: 'short', year: 'numeric' })}
              </button>
            ))}
          </div>

          {selected && (
            <div className={styles.content}>
              <div className="grid4" style={{ marginBottom: '1rem' }}>
                <div className={styles.statCard} style={{ borderColor: '#B5D4F4' }}>
                  <span className={styles.statLabel}>Total CO₂</span>
                  <span className={styles.statVal} style={{ color: 'var(--color-green-700)' }}>{parseFloat(selected.total_co2_kg).toFixed(1)} kg</span>
                </div>
                <div className={styles.statCard} style={{ borderColor: '#9FE1CB' }}>
                  <span className={styles.statLabel}>CO₂ saved vs baseline</span>
                  <span className={styles.statVal} style={{ color: 'var(--color-teal-700)' }}>+{parseFloat(selected.co2_saved_vs_baseline).toFixed(1)} kg</span>
                </div>
                <div className={styles.statCard} style={{ borderColor: '#F6D08A' }}>
                  <span className={styles.statLabel}>Total spent</span>
                  <span className={styles.statVal} style={{ color: 'var(--color-blue-700)' }}>₹{parseFloat(selected.total_spend_inr).toFixed(0)}</span>
                </div>
                <div className={styles.statCard} style={{ borderColor: '#C5E3A0' }}>
                  <span className={styles.statLabel}>Days logged</span>
                  <span className={styles.statVal}>{selected.days_logged} / 30</span>
                </div>
              </div>

              <div className={styles.mainGrid}>
                {pieData.length > 0 && (
                  <div className="card">
                    <p className="section-title">CO₂ by category</p>
                    <ResponsiveContainer width="100%" height={220}>
                      <PieChart>
                        <Pie data={pieData} cx="50%" cy="50%" innerRadius={55} outerRadius={85} paddingAngle={3} dataKey="value">
                          {pieData.map((entry) => (
                            <Cell key={entry.name} fill={CAT_COLORS[entry.name.toLowerCase()] || '#B5D4F4'} />
                          ))}
                        </Pie>
                        <Tooltip formatter={(v) => [`${parseFloat(v).toFixed(2)} kg CO₂`]} />
                        <Legend iconType="circle" iconSize={10} />
                      </PieChart>
                    </ResponsiveContainer>
                  </div>
                )}

                <div>
                  {selected.ai_monthly_insight && (
                    <div className={styles.insightCard}>
                      <p className={styles.insightTitle}>🌿 AI Insight</p>
                      <p className={styles.insightText}>{selected.ai_monthly_insight}</p>
                    </div>
                  )}
                  <div className="card" style={{ marginTop: '1rem' }}>
                    <p className="section-title">Spend breakdown</p>
                    {['transport', 'food', 'energy', 'shopping'].map((cat) => (
                      <div key={cat} className={styles.spendRow}>
                        <span>{cat.charAt(0).toUpperCase() + cat.slice(1)}</span>
                        <span style={{ color: CAT_COLORS[cat], fontWeight: 500 }}>
                          ₹{parseFloat(selected[`${cat}_spend_inr`]).toFixed(0)}
                        </span>
                      </div>
                    ))}
                  </div>
                </div>
              </div>

              <p className={styles.treeLine}>
                🌳 CO₂ saved ≈ {Math.max(0, Math.round(parseFloat(selected.co2_saved_vs_baseline) / 8))} trees worth of absorption this month
              </p>
            </div>
          )}
        </div>
      )}
    </div>
  )
}
