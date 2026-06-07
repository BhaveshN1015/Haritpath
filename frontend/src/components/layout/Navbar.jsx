import { Link, useLocation, useNavigate } from 'react-router-dom'
import { useAuth } from '../../hooks/useAuth'
import styles from './Navbar.module.css'

const NAV_LINKS = [
  { path: '/dashboard', label: 'Dashboard', icon: '⊞' },
  { path: '/log', label: 'Log Today', icon: '✏️' },
  { path: '/history', label: 'History', icon: '📅' },
  { path: '/budget', label: 'Budget', icon: '₹' },
  { path: '/summary', label: 'Summary', icon: '📊' },
]

export default function Navbar() {
  const { user, logoutUser } = useAuth()
  const location = useLocation()
  const navigate = useNavigate()

  const handleLogout = () => {
    logoutUser()
    navigate('/login')
  }

  return (
    <nav className={styles.nav}>
      <div className={styles.inner}>
        <Link to="/dashboard" className={styles.brand}>
          <span className={styles.brandIcon}>🌿</span>
          <span className={styles.brandName}>HaritPath</span>
        </Link>

        <div className={styles.links}>
          {NAV_LINKS.map((link) => (
            <Link
              key={link.path}
              to={link.path}
              className={`${styles.link} ${location.pathname === link.path ? styles.active : ''}`}
            >
              <span className={styles.linkIcon}>{link.icon}</span>
              <span className={styles.linkLabel}>{link.label}</span>
            </Link>
          ))}
        </div>

        <div className={styles.right}>
          {user && (
            <span className={styles.userName}>
              {user.profile?.name || user.email?.split('@')[0]}
            </span>
          )}
          <button className={styles.logoutBtn} onClick={handleLogout}>
            Sign out
          </button>
        </div>
      </div>
    </nav>
  )
}
