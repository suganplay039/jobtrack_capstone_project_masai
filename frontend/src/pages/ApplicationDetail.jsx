import { useEffect, useState } from "react"
import { Link, useParams } from "react-router-dom"
import { apiFetch, formatDate, label, STATUSES } from "../api"
import StatusBadge from "../components/StatusBadge"

function Field({ name, children }) {
  return (
    <div>
      <dt className="text-sm text-slate-500">{name}</dt>
      <dd className="font-medium">{children}</dd>
    </div>
  )
}

export default function ApplicationDetail() {
  const { id } = useParams()

  const [application, setApplication] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState("")

  const [statusSaving, setStatusSaving] = useState(false)
  const [statusError, setStatusError] = useState("")

  const [tone, setTone] = useState("formal")
  const [draft, setDraft] = useState(null)
  const [drafting, setDrafting] = useState(false)
  const [draftError, setDraftError] = useState("")

  useEffect(() => {
    setLoading(true)
    setError("")
    apiFetch(`/applications/${id}`)
      .then(setApplication)
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false))
  }, [id])

  const changeStatus = async (e) => {
    const status = e.target.value
    setStatusSaving(true)
    setStatusError("")
    try {
      const updated = await apiFetch(`/applications/${id}`, {
        method: "PUT",
        body: JSON.stringify({ status }),
      })
      setApplication(updated)
    } catch (err) {
      setStatusError(err.message)
    } finally {
      setStatusSaving(false)
    }
  }

  const draftFollowUp = async () => {
    setDrafting(true)
    setDraftError("")
    setDraft(null)
    try {
      const data = await apiFetch("/ai/follow-up", {
        method: "POST",
        body: JSON.stringify({ application_id: Number(id), tone }),
      })
      setDraft(data)
    } catch (err) {
      setDraftError(err.message)
    } finally {
      setDrafting(false)
    }
  }

  if (loading) return <p>Loading application...</p>
  if (error) return <p className="text-red-600">Error: {error}</p>

  return (
    <div className="max-w-2xl space-y-6">
      <Link to="/applications" className="text-sm text-blue-600 hover:underline">
        ← Back to applications
      </Link>

      <div className="bg-white border rounded-lg p-4 space-y-4">
        <div className="flex flex-wrap items-center gap-2">
          <h1 className="text-2xl font-bold">
            {application.role} at {application.company_name}
          </h1>
          <StatusBadge status={application.status} />
        </div>

        <dl className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <Field name="Company">{application.company_name}</Field>
          <Field name="Role">{application.role}</Field>
          <Field name="Applied on">{formatDate(application.applied_on)}</Field>
          <Field name="Salary">
            {application.salary_lpa === null ? "Not given" : `${application.salary_lpa} LPA`}
          </Field>
          <div className="sm:col-span-2">
            <Field name="Notes">{application.notes || "No notes"}</Field>
          </div>
        </dl>

        <label className="block max-w-xs">
          <span className="text-sm font-medium">Change status</span>
          <select
            value={application.status}
            onChange={changeStatus}
            disabled={statusSaving}
            className="mt-1 block w-full rounded border border-slate-300 bg-white px-3 py-2 text-sm"
          >
            {STATUSES.map((s) => (
              <option key={s} value={s}>
                {label(s)}
              </option>
            ))}
          </select>
          {statusSaving && <p className="mt-1 text-sm text-slate-500">Saving...</p>}
          {statusError && <p className="mt-1 text-sm text-red-600">Error: {statusError}</p>}
        </label>
      </div>

      <div className="bg-white border rounded-lg p-4 space-y-3">
        <h2 className="font-semibold">Follow-up email</h2>
        <div className="flex flex-wrap items-center gap-3">
          <label className="text-sm">
            Tone{" "}
            <select
              value={tone}
              onChange={(e) => setTone(e.target.value)}
              className="ml-1 rounded border border-slate-300 bg-white px-2 py-1 text-sm"
            >
              <option value="formal">Formal</option>
              <option value="friendly">Friendly</option>
            </select>
          </label>
          <button
            onClick={draftFollowUp}
            disabled={drafting}
            className="rounded bg-indigo-600 px-4 py-1.5 text-sm text-white hover:bg-indigo-700 disabled:opacity-50"
          >
            {drafting ? "Drafting..." : "Draft follow-up"}
          </button>
        </div>

        {draftError && <p className="text-sm text-red-600">Error: {draftError}</p>}

        {draft && (
          <div>
            <p className="text-xs text-slate-500 mb-1">
              Source:{" "}
              <span className="font-medium">
                {draft.source === "llm" ? "AI (llm)" : "Template (template)"}
              </span>
            </p>
            <pre className="whitespace-pre-wrap rounded bg-slate-50 border p-3 text-sm font-sans">
              {draft.draft}
            </pre>
          </div>
        )}
      </div>
    </div>
  )
}
