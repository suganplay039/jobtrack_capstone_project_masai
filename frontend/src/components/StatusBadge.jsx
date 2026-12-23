import { label } from "../api"

const COLORS = {
  applied: "bg-slate-100 text-slate-800",
  interviewing: "bg-blue-100 text-blue-800",
  offer: "bg-green-100 text-green-800",
  rejected: "bg-red-100 text-red-800",
}

export default function StatusBadge({ status }) {
  return (
    <span className={"inline-block px-2 py-0.5 rounded text-xs font-medium " + (COLORS[status] || "")}>
      {label(status)}
    </span>
  )
}
