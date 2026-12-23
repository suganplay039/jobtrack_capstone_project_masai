import { useEffect, useState } from "react"
import { Link, useSearchParams } from "react-router-dom"
import { apiFetch, formatDate, label, STATUSES } from "../api"
import StatusBadge from "../components/StatusBadge"

export default function Applications() {
  const [searchParams, setSearchParams] = useSearchParams()
  const status = searchParams.get("status") || ""

  const [applications, setApplications] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState("")
  const [deleteError, setDeleteError] = useState("")

  // Re-fetch from the API whenever the status filter changes.
  useEffect(() => {
    setLoading(true)
    setError("")
    const query = status ? `?status=${status}` : ""
    apiFetch("/applications" + query)
      .then(setApplications)
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false))
  }, [status])

  const handleDelete = async (app) => {
    if (!window.confirm(`Delete ${app.role} at ${app.company_name}?`)) return
    setDeleteError("")
    try {
      await apiFetch(`/applications/${app.id}`, { method: "DELETE" })
      setApplications((prev) => prev.filter((a) => a.id !== app.id))
    } catch (err) {
      setDeleteError(err.message)
    }
  }

  const filters = [["", "All"], ...STATUSES.map((s) => [s, label(s)])]

  return (
    <div className="space-y-4">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <h1 className="text-2xl font-bold">Applications</h1>
        <Link
          to="/applications/new"
          className="self-start bg-blue-600 text-white text-sm px-3 py-1.5 rounded hover:bg-blue-700"
        >
          Add application
        </Link>
      </div>

      <div className="flex flex-wrap gap-2">
        {filters.map(([value, text]) => (
          <button
            key={text}
            onClick={() => setSearchParams(value ? { status: value } : {})}
            className={
              "px-3 py-1 rounded text-sm border " +
              (status === value
                ? "bg-blue-600 text-white border-blue-600"
                : "bg-white text-slate-700 hover:bg-slate-100")
            }
          >
            {text}
          </button>
        ))}
      </div>

      {deleteError && <p className="text-red-600">Could not delete: {deleteError}</p>}

      {loading ? (
        <p>Loading applications...</p>
      ) : error ? (
        <p className="text-red-600">Error: {error}</p>
      ) : applications.length === 0 ? (
        <p className="text-slate-500">No applications found.</p>
      ) : (
        <ul className="space-y-2">
          {applications.map((app) => (
            <li
              key={app.id}
              className="bg-white border rounded-lg p-4 flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between"
            >
              <div>
                <Link to={`/applications/${app.id}`} className="font-medium text-blue-700 hover:underline">
                  {app.company_name} · {app.role}
                </Link>
                <div className="flex items-center gap-2 mt-1 text-sm text-slate-500">
                  <StatusBadge status={app.status} />
                  <span>Applied {formatDate(app.applied_on)}</span>
                </div>
              </div>
              <div className="flex gap-3 text-sm">
                <Link to={`/applications/${app.id}`} className="text-blue-600 hover:underline">
                  View
                </Link>
                <button onClick={() => handleDelete(app)} className="text-red-600 hover:underline">
                  Delete
                </button>
              </div>
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}
