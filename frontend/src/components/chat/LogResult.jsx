import styles from './LogResult.module.css'

const CAT_CONFIG = {
  transport: { icon: '🚗', color: 'blue', label: 'Transport' },
  food: { icon: '🍽️', color: 'amber', label: 'Food' },
  energy: { icon: '⚡', color: 'teal', label: 'Energy' },
  shopping: { icon: '🛍️', color: 'green', label: 'Shopping' },
  other: { icon: '📦', color: 'blue', label: 'Other' },
}

export default function LogResult({ log }) {
  if (!log) return null

  return (
    <div className={styles.container}>
      <div className={styles.header}>
        <div>
          <p className={styles.date}>
            {new Date(log.log_date).toLocaleDateString('en-IN', {
              weekday: 'long', day: 'numeric', month: 'long'
            })}
          </p>
          <p className={styles.sub}>Today's carbon + expense breakdown</p>
        </div>
        <div className={styles.totals}>
          <div className={styles.totalItem}>
            <span className={styles.totalLabel}>Spent</span>
            <span className={styles.totalValueBlue}>₹{Number(log.total_spend_inr).toFixed(0)}</span>
          </div>
          <div className={styles.totalDivider} />
          <div className={styles.totalItem}>
            <span className={styles.totalLabel}>CO₂</span>
            <span className={styles.totalValueGreen}>{Number(log.total_co2_kg).toFixed(2)} kg</span>
          </div>
        </div>
      </div>

      {log.entries && log.entries.length > 0 && (
        <div className={styles.entries}>
          <p className="section-title">Activity breakdown</p>
          {log.entries.map((entry) => {
            const cfg = CAT_CONFIG[entry.category] || CAT_CONFIG.other
            return (
              <div key={entry.id} className={styles.entry}>
                <span className={styles.entryIcon}>{cfg.icon}</span>
                <span className={styles.entryLabel}>{entry.activity_label}</span>
                <div className={styles.entryMetrics}>
                  <span className={styles.entrySpend}>₹{Number(entry.spend_inr).toFixed(0)}</span>
                  <span className={styles.entryCo2}>{Number(entry.co2_kg).toFixed(2)} kg CO₂</span>
                </div>
              </div>
            )
          })}
        </div>
      )}

      {log.ai_tip && (
        <div className={styles.tip}>
          <span className={styles.tipIcon}>💡</span>
          <div>
            <p className={styles.tipTitle}>Money-saving tip</p>
            <p className={styles.tipText}>{log.ai_tip}</p>
            {log.potential_saving_inr > 0 && (
              <p className={styles.tipSaving}>
                Potential monthly saving: <strong>₹{Number(log.potential_saving_inr).toFixed(0)}</strong>
              </p>
            )}
          </div>
        </div>
      )}
    </div>
  )
}
