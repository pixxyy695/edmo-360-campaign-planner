import { Navigate, Route, Routes } from "react-router-dom";
import Layout from "./components/Layout";
import { RequireAuth, RequireMarketing } from "./auth";
import AssetEditor from "./pages/AssetEditor";
import Audit from "./pages/Audit";
import Brief from "./pages/Brief";
import Dashboard from "./pages/Dashboard";
import Drafts from "./pages/Drafts";
import Launch from "./pages/Launch";
import Login from "./pages/Login";
import Recommendations from "./pages/Recommendations";
import Results from "./pages/Results";
import Review from "./pages/Review";
import Unavailable from "./pages/Unavailable";

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route element={<RequireAuth />}>
        <Route path="/unavailable" element={<Unavailable />} />
        <Route element={<RequireMarketing />}>
          <Route element={<Layout />}>
            <Route path="/" element={<Dashboard />} />
            <Route path="/brief" element={<Brief />} />
            <Route path="/audit" element={<Audit />} />
            <Route path="/campaigns/:id/recommendations" element={<Recommendations />} />
            <Route path="/campaigns/:id/drafts" element={<Drafts />} />
            <Route path="/campaigns/:id/assets/:assetId" element={<AssetEditor />} />
            <Route path="/campaigns/:id/review" element={<Review />} />
            <Route path="/campaigns/:id/launch" element={<Launch />} />
            <Route path="/campaigns/:id/results" element={<Results />} />
          </Route>
        </Route>
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
