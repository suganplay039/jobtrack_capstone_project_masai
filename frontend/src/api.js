// Base URL of the FastAPI back end, set per environment with VITE_API_URL.
export const API_URL = (import.meta.env.VITE_API_URL || "http://localhost:8000").replace(/\/$/, "")

export class ApiError extends Error {
  constructor(message, status, detail) {
    super(message)
    this.status = status
    this.detail = detail
  }
}

// fetch wrapper: returns parsed JSON (or null for 204) and throws ApiError with a readable message.
export async function apiFetch(path, options = {}) {
  let res
  try {
    res = await fetch(API_URL + path, {
      ...options,
      headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    })
  } catch {
    throw new ApiError("Could not reach the server. Is the API running?", 0, null)
  }

  if (res.status === 204) return null
  const data = await res.json().catch(() => null)

  if (!res.ok) {
    const detail = data?.detail
    const message =
      typeof detail === "string" ? detail : `Request failed (${res.status})`
    throw new ApiError(message, res.status, detail)
  }
  return data
}

// Turn FastAPI's 422 detail list into { field: "message" }.
export function fieldErrors(detail) {
  const errors = {}
  if (!Array.isArray(detail)) return errors
  for (const item of detail) {
    const field = item.loc?.[item.loc.length - 1] ?? "form"
    errors[field] = item.msg.replace(/^Value error, /, "")
  }
  return errors
}

export const STATUSES = ["applied", "interviewing", "offer", "rejected"]

export const label = (s) => s.charAt(0).toUpperCase() + s.slice(1)

// "2026-11-10" -> "10 Nov 2026" (no timezone shift)
export function formatDate(iso) {
  const [y, m, d] = iso.split("-").map(Number)
  const months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
  return `${String(d).padStart(2, "0")} ${months[m - 1]} ${y}`
}
