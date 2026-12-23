import { NavLink } from "react-router-dom"

const linkClass = ({ isActive }) =>
  "px-3 py-1.5 rounded text-sm font-medium " +
  (isActive ? "bg-blue-600 text-white" : "text-slate-700 hover:bg-slate-200")

export default function Navbar() {
  return (
    <nav className="bg-white border-b border-slate-200">
      <div className="max-w-5xl mx-auto px-4 py-3 flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
        <span className="text-lg font-semibold">JobTrack</span>
        <div className="flex flex-wrap gap-1">
          <NavLink to="/" end className={linkClass}>
            Dashboard
          </NavLink>
          <NavLink to="/applications" end className={linkClass}>
            Applications
          </NavLink>
          <NavLink to="/applications/new" className={linkClass}>
            Add application
          </NavLink>
        </div>
      </div>
    </nav>
  )
}
