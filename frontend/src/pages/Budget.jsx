import { useState, useEffect } from 'react'
import { getBudget, setBudget } from '../api'
import styles from './Budget.module.css'

const CATS = [
  { key: 'transport', label: '🚗 Transport', desc: 'Cab, petrol, metro, bus' },
  { key: 'food', label: '🍽️ Food', desc: 'Meals and groceries' },
  { key: 'energy', label: '⚡ Energy', desc: 'Electricity and gas' },
  { key: 'shopping', label: '🛍️ Shopping', desc: 'Clothes, electronics, goods' },
]

export default function Budget() {
  const [form, setForm] = useState({ overall_limit: '', transport_limit: '', food_limit: '', energy_limit: '', shopping_limit: '' })
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [saved, setSaved] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    getBudget()
      .then((res) => {
        if (res.data) {
          setForm({
            overall_limit: res.data.overall_limit || '',
            transport_limit: res.data.transport_limit || '',
            food_limit: res.data.food_limit || '',
            energy_limit: res.data.energy_limit || '',
            shopping_limit: res.data.shopping_limit || '',
          })
        }
      })
      .catch(console.error)
      .finally(() => setLoading(false))
  }, [])

  const handleSave = async () => {
    setSaving(true)
    setError('')
    try {
      const payload = {}
      Object.entries(form).forEach(([k, v]) => { if (v !== '') payload[k] = parseFloat(v) })
      await setBudget(payload)
      setSaved(true)
      setTimeout(() => setSaved(false), 3000)
    } catch (err) {
      setError('Failed to save budget. Please try again.')
    } finally {
      setSaving(false)
    }
  }

  if (loading) return <div style={{ padding: '3rem', textAlign: 'center', color: 'var(--color-text-muted)' }}>Loading…</div>

  return (
    <div className="page">
      <h1 className={styles.title}>Monthly Budget</h1>
      <p className={styles.sub}>Set spending limits for this month. You'll get an in-app alert when you hit 80%.</p>

      <div className="card" style={{ marginBottom: '1rem' }}>
        <label className="label">Overall monthly limit (₹)</label>
        <input className="input" type="number" min="0" value={form.overall_limit}
          onChange={(e) => setForm((f) => ({ ...f, overall_limit: e.target.value }))}
          placeholder="e.g. 15000" />
        <p className={styles.inputHint}>This is your total across all categories.</p>
      </div>

      <div className={styles.catGrid}>
        {CATS.map((cat) => (
          <div key={cat.key} className="card">
            <label className="label">{cat.label}</label>
            <p className={styles.catDesc}>{cat.desc}</p>
            <input className="input" type="number" min="0" value={form[`${cat.key}_limit`]}
              onChange={(e) => setForm((f) => ({ ...f, [`${cat.key}_limit`]: e.target.value }))}
              placeholder="₹ limit" />
          </div>
        ))}
      </div>

      {error && <p className="error-msg" style={{ margin: '1rem 0' }}>{error}</p>}
      {saved && <p className="success-msg" style={{ margin: '1rem 0' }}>✓ Budget saved for this month!</p>}

      <button className="btn btn-primary" onClick={handleSave} disabled={saving} style={{ marginTop: '0.5rem' }}>
        {saving ? 'Saving…' : 'Save budget'}
      </button>
    </div>
  )
}
