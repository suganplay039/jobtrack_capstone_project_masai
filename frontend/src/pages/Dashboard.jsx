import { useEffect, useState } from "react"
import { apiFetch, label, STATUSES } from "../api"

export default function Dashboard() {
  const [stats, setStats] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState("")

  useEffect(() => {
    apiFetch("/stats")
      .then(setStats)
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false))
  }, [])

  if (loading) return <p>Loading dashboard...</p>
  if (error) return <p className="text-red-600">Error: {error}</p>

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Dashboard</h1>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
        <div className="bg-white p-4 rounded-lg border">
          <div className="text-3xl font-bold">{stats.total}</div>
          <div className="text-sm text-slate-500">Total applications</div>
        </div>
        <div className="bg-white p-4 rounded-lg border">
          <div className="text-3xl font-bold">
            {stats.avg_offer_lpa === null ? "No offers yet" : `${stats.avg_offer_lpa} LPA`}
          </div>
          <div className="text-sm text-slate-500">Average offer</div>
        </div>
      </div>

      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        {STATUSES.map((s) => (
          <div key={s} className="bg-white p-4 rounded-lg border">
            <div className="text-2xl font-bold">{stats.by_status[s]}</div>
            <div className="text-sm text-slate-500">{label(s)}</div>
          </div>
        ))}
      </div>

      <div className="bg-white p-4 rounded-lg border">
        <h2 className="font-semibold mb-3">Applications per company</h2>
        {stats.per_company.length === 0 ? (
          <p className="text-slate-500 text-sm">No applications yet.</p>
        ) : (
          <ul className="divide-y">
            {stats.per_company.map((row) => (
              <li key={row.company} className="flex justify-between py-2 text-sm">
                <span>{row.company}</span>
                <span className="font-medium">{row.applications}</span>
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  )
}
