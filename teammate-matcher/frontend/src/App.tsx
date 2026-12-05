import { Navigate, Route, Routes } from "react-router-dom";
import Navbar from "./components/Navbar";
import AdminRoute from "./components/AdminRoute";
import ProtectedRoute from "./components/ProtectedRoute";
import Admin from "./pages/Admin";
import Browse from "./pages/Browse";
import EditProject from "./pages/EditProject";
import Landing from "./pages/Landing";
import MyProjects from "./pages/MyProjects";
import NewProject from "./pages/NewProject";
import Profile from "./pages/Profile";
import ProjectDetail from "./pages/ProjectDetail";

export default function App() {
  return (
    <div className="flex min-h-screen flex-col">
      <Navbar />
      <main className="flex-1">
        <Routes>
          <Route path="/" element={<Landing />} />
          <Route element={<ProtectedRoute />}>
            <Route path="/projects" element={<Browse />} />
            <Route path="/projects/new" element={<NewProject />} />
            <Route path="/projects/:id" element={<ProjectDetail />} />
            <Route path="/projects/:id/edit" element={<EditProject />} />
            <Route path="/profile" element={<Profile />} />
            <Route path="/my" element={<MyProjects />} />
          </Route>
          <Route element={<AdminRoute />}>
            <Route path="/admin" element={<Admin />} />
          </Route>
          <Route path="*" element={<Navigate to="/projects" replace />} />
        </Routes>
      </main>
      <footer className="border-t border-slate-200 bg-white py-6 text-center text-sm text-slate-500">
        Teammate Matcher · OTC IdeaSprint prototype
      </footer>
    </div>
  );
}
