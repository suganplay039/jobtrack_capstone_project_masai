import { useEffect, useState } from "react"
import { useNavigate } from "react-router-dom"
import { apiFetch, fieldErrors, label, STATUSES } from "../api"

const inputClass = "mt-1 block w-full rounded border border-slate-300 bg-white px-3 py-2 text-sm"

export default function AddApplication() {
  const navigate = useNavigate()

  const [companies, setCompanies] = useState([])
  const [loading, setLoading] = useState(true)
  const [loadError, setLoadError] = useState("")

  const [form, setForm] = useState({
    company_id: "",
    role: "",
    status: "applied",
    applied_on: "",
    salary_lpa: "",
    notes: "",
  })
  const [errors, setErrors] = useState({})
  const [formError, setFormError] = useState("")
  const [submitting, setSubmitting] = useState(false)

  useEffect(() => {
    apiFetch("/companies")
      .then(setCompanies)
      .catch((err) => setLoadError(err.message))
      .finally(() => setLoading(false))
  }, [])

  const handleChange = (e) => {
    const { name, value } = e.target
    setForm((prev) => ({ ...prev, [name]: value }))
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setErrors({})
    setFormError("")
    setSubmitting(true)

    const body = {
      company_id: form.company_id === "" ? null : Number(form.company_id),
      role: form.role,
      status: form.status,
      applied_on: form.applied_on || null,
      salary_lpa: form.salary_lpa === "" ? null : Number(form.salary_lpa),
      notes: form.notes,
    }

    try {
      await apiFetch("/applications", { method: "POST", body: JSON.stringify(body) })
      navigate("/applications")
    } catch (err) {
      if (err.status === 422) {
        setErrors(fieldErrors(err.detail))
        setFormError("Please fix the highlighted fields.")
      } else {
        setFormError(err.message)
      }
    } finally {
      setSubmitting(false)
    }
  }

  if (loading) return <p>Loading companies...</p>
  if (loadError) return <p className="text-red-600">Error: {loadError}</p>

  const FieldError = ({ name }) =>
    errors[name] ? <p className="mt-1 text-sm text-red-600">{errors[name]}</p> : null

  return (
    <div className="max-w-xl">
      <h1 className="text-2xl font-bold mb-4">Add application</h1>

      {formError && (
        <div className="mb-4 rounded border-l-4 border-red-500 bg-red-50 p-3 text-sm text-red-700">
          {formError}
        </div>
      )}

      <form onSubmit={handleSubmit} className="space-y-4 bg-white border rounded-lg p-4" noValidate>
        <label className="block">
          <span className="text-sm font-medium">Company</span>
          <select name="company_id" value={form.company_id} onChange={handleChange} className={inputClass}>
            <option value="">Select a company</option>
            {companies.map((c) => (
              <option key={c.id} value={c.id}>
                {c.name} ({c.city})
              </option>
            ))}
          </select>
          <FieldError name="company_id" />
        </label>

        <label className="block">
          <span className="text-sm font-medium">Role</span>
          <input
            name="role"
            value={form.role}
            onChange={handleChange}
            className={inputClass}
            placeholder="e.g. Frontend Developer"
          />
          <FieldError name="role" />
        </label>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <label className="block">
            <span className="text-sm font-medium">Status</span>
            <select name="status" value={form.status} onChange={handleChange} className={inputClass}>
              {STATUSES.map((s) => (
                <option key={s} value={s}>
                  {label(s)}
                </option>
              ))}
            </select>
            <FieldError name="status" />
          </label>

          <label className="block">
            <span className="text-sm font-medium">Applied on</span>
            <input
              type="date"
              name="applied_on"
              value={form.applied_on}
              onChange={handleChange}
              className={inputClass}
            />
            <FieldError name="applied_on" />
          </label>
        </div>

        <label className="block">
          <span className="text-sm font-medium">Salary (LPA, optional)</span>
          <input
            type="number"
            step="0.1"
            name="salary_lpa"
            value={form.salary_lpa}
            onChange={handleChange}
            className={inputClass}
            placeholder="e.g. 12.5"
          />
          <FieldError name="salary_lpa" />
        </label>

        <label className="block">
          <span className="text-sm font-medium">Notes</span>
          <textarea
            name="notes"
            rows={3}
            value={form.notes}
            onChange={handleChange}
            className={inputClass}
            placeholder="Referral, interview rounds, deadlines..."
          />
          <FieldError name="notes" />
        </label>

        <button
          type="submit"
          disabled={submitting}
          className="w-full rounded bg-blue-600 py-2 text-white font-medium hover:bg-blue-700 disabled:opacity-50"
        >
          {submitting ? "Saving..." : "Save application"}
        </button>
      </form>
    </div>
  )
}
