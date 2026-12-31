import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { BrowserRouter, Navigate, Route, Routes } from "react-router";
import { AppProvider } from "./hooks/useApp";
import AppLayout from "./layouts/AppLayout";
import AuthPage from "./pages/AuthPage";
import CodingPage from "./pages/CodingPage";
import DashboardPage from "./pages/DashboardPage";
import LeaderboardPage from "./pages/LeaderboardPage";
import ProfilePage from "./pages/ProfilePage";
import PracticePage from "./pages/PracticePage";
import PracticeSolvePage from "./pages/PracticeSolvePage";
import HistoryPage from "./pages/HistoryPage";
import CoachPage from "./pages/CoachPage";
import ComparePage from "./pages/ComparePage";
import LevelsPage from "./pages/LevelsPage";
import ResultPage from "./pages/ResultPage";
import "./index.css";

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <AppProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/login" element={<AuthPage key="login" mode="login" />} />
          <Route path="/register" element={<AuthPage key="register" mode="register" />} />
          <Route element={<AppLayout />}>
            <Route path="/dashboard" element={<DashboardPage />} />
            <Route path="/leaderboard" element={<LeaderboardPage />} />
            <Route path="/profile" element={<ProfilePage />} />
            <Route path="/practice" element={<PracticePage />} />
            <Route path="/practice/:id" element={<PracticeSolvePage />} />
            <Route path="/history" element={<HistoryPage />} />
            <Route path="/coach" element={<CoachPage />} />
            <Route path="/compare" element={<ComparePage />} />
            <Route path="/levels" element={<LevelsPage />} />
            <Route path="/assessment/:level" element={<CodingPage />} />
            <Route path="/results/:id" element={<ResultPage />} />
          </Route>
          <Route path="*" element={<Navigate to="/dashboard" replace />} />
        </Routes>
      </BrowserRouter>
    </AppProvider>
  </StrictMode>,
);
