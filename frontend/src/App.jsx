import { Link, Route, Routes } from "react-router-dom"
import Navbar from "./components/Navbar"
import Dashboard from "./pages/Dashboard"
import Applications from "./pages/Applications"
import AddApplication from "./pages/AddApplication"
import ApplicationDetail from "./pages/ApplicationDetail"

function NotFound() {
  return (
    <div className="text-center py-16">
      <h2 className="text-xl font-semibold mb-2">Page not found</h2>
      <Link to="/" className="text-blue-600 hover:underline">
        Back to the dashboard
      </Link>
    </div>
  )
}

export default function App() {
  return (
    <>
      <Navbar />
      <main className="max-w-5xl mx-auto px-4 py-6">
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/applications" element={<Applications />} />
          <Route path="/applications/new" element={<AddApplication />} />
          <Route path="/applications/:id" element={<ApplicationDetail />} />
          <Route path="*" element={<NotFound />} />
        </Routes>
      </main>
    </>
  )
}
