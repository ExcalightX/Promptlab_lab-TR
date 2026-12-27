import { Route, Routes } from "react-router-dom";
import { Layout } from "./components/Layout";
import { ProtectedRoute } from "./components/ProtectedRoute";
import { AccountRightsPage } from "./pages/AccountRightsPage";
import { DashboardPage, InstructorDashboardPage } from "./pages/DashboardPages";
import { HomePage } from "./pages/HomePage";
import { ExercisePage, LessonPage, ModulePage, ModulesPage } from "./pages/LearningPages";
import {
  LibraryDetailPage, LibraryPage, ModerationPage, OwnedPromptsPage, SharePromptPage,
} from "./pages/LibraryPages";
import { LoginPage } from "./pages/LoginPage";
import { NotFoundPage } from "./pages/NotFoundPage";
import { PasswordResetConfirmPage } from "./pages/PasswordResetConfirmPage";
import { PasswordResetRequestPage } from "./pages/PasswordResetRequestPage";
import { ProfilePage } from "./pages/ProfilePage";
import { RegisterPage } from "./pages/RegisterPage";

export default function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route path="/" element={<HomePage />} />
        <Route path="/kutuphane" element={<LibraryPage />} />
        <Route path="/kutuphane/promptlar/:id" element={<LibraryDetailPage />} />
        <Route path="/kutuphane/paylas" element={<ProtectedRoute><SharePromptPage /></ProtectedRoute>} />
        <Route path="/kutuphane/paylasimlarim" element={<ProtectedRoute><OwnedPromptsPage /></ProtectedRoute>} />
        <Route path="/kutuphane/moderasyon" element={<ProtectedRoute><ModerationPage /></ProtectedRoute>} />
        <Route path="/panom" element={<ProtectedRoute><DashboardPage /></ProtectedRoute>} />
        <Route path="/panom/egitmen" element={<ProtectedRoute><InstructorDashboardPage /></ProtectedRoute>} />
        <Route path="/me/veriler" element={<ProtectedRoute><AccountRightsPage /></ProtectedRoute>} />
        <Route path="/kayit" element={<RegisterPage />} />
        <Route
          path="/moduller"
          element={
            <ProtectedRoute>
              <ModulesPage />
            </ProtectedRoute>
          }
        />
        <Route
          path="/moduller/:id"
          element={
            <ProtectedRoute>
              <ModulePage />
            </ProtectedRoute>
          }
        />
        <Route
          path="/dersler/:id"
          element={
            <ProtectedRoute>
              <LessonPage />
            </ProtectedRoute>
          }
        />
        <Route
          path="/alistirmalar/:id"
          element={
            <ProtectedRoute>
              <ExercisePage />
            </ProtectedRoute>
          }
        />
        <Route path="/giris" element={<LoginPage />} />
        <Route path="/sifre-sifirlama-istek" element={<PasswordResetRequestPage />} />
        <Route path="/sifre-sifirlama" element={<PasswordResetConfirmPage />} />
        <Route
          path="/me"
          element={
            <ProtectedRoute>
              <ProfilePage />
            </ProtectedRoute>
          }
        />
        <Route path="*" element={<NotFoundPage />} />
      </Route>
    </Routes>
  );
}
