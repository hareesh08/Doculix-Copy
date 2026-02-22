import { Toaster } from "@/components/ui/toaster";
import { Toaster as Sonner } from "@/components/ui/sonner";
import { TooltipProvider } from "@/components/ui/tooltip";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import { ProtectedRoute, AdminRoute } from "@/routes/ProtectedRoute";
import { DashboardLayout } from "@/components/layout/DashboardLayout";
import { useAuthStore } from "@/store";
import { useEffect } from "react";

import LandingPage from "./pages/public/LandingPage";
import PricingPage from "./pages/public/PricingPage";
import PaymentPage from "./pages/public/PaymentPage";
import LoginPage from "./pages/auth/LoginPage";
import RegisterPage from "./pages/auth/RegisterPage";
import TermsPage from "./pages/public/TermsPage";
import PrivacyPage from "./pages/public/PrivacyPage";
import DashboardPage from "./pages/user/DashboardPage";
import WorkspacePage from "./pages/user/WorkspacePage";
import JobsPage from "./pages/user/JobsPage";
import NewJobPage from "./pages/user/NewJobPage";
import JobDetailsPage from "./pages/user/JobDetailsPage";
import CreditsPage from "./pages/user/CreditsPage";
import ProfilePage from "./pages/user/ProfilePage";
import AdminDashboard from "./pages/admin/AdminDashboard";
import UsersPage from "./pages/admin/UsersPage";
import QueuePage from "./pages/admin/QueuePage";
import ResourcesPage from "./pages/admin/ResourcesPage";
import BillingPage from "./pages/admin/BillingPage";
import APIKeysPage from "./pages/admin/APIKeysPage";
import SMTPPage from "./pages/admin/SMTPPage";
import ConfigPage from "./pages/admin/ConfigPage";
import OffersPage from "./pages/admin/OffersPage";
import OCRSettingsPage from "./pages/admin/OCRSettingsPage";
import PricingAdminPage from "./pages/admin/PricingAdminPage";
import NotFound from "./pages/NotFound";

const queryClient = new QueryClient();

const App = () => {
  const loadUser = useAuthStore(state => state.loadUser);

  useEffect(() => {
    // Load user on app start if token exists
    loadUser();
  }, [loadUser]);

  return (
    <QueryClientProvider client={queryClient}>
      <TooltipProvider>
        <Toaster />
        <Sonner />
        <BrowserRouter>
          <Routes>
            <Route path="/" element={<LandingPage />} />
            <Route path="/pricing" element={<PricingPage />} />
            <Route path="/payment" element={<PaymentPage />} />
            <Route path="/login" element={<LoginPage />} />
            <Route path="/register" element={<RegisterPage />} />
            <Route path="/terms" element={<TermsPage />} />
            <Route path="/privacy" element={<PrivacyPage />} />

            {/* User routes */}
            <Route path="/dashboard" element={<ProtectedRoute><DashboardLayout /></ProtectedRoute>}>
              <Route index element={<DashboardPage />} />
              <Route path="workspace" element={<WorkspacePage />} />
              <Route path="jobs" element={<JobsPage />} />
              <Route path="jobs/new" element={<NewJobPage />} />
              <Route path="jobs/:id" element={<JobDetailsPage />} />
              <Route path="credits" element={<CreditsPage />} />
              <Route path="profile" element={<ProfilePage />} />
            </Route>

            {/* Admin routes */}
            <Route path="/admin" element={<ProtectedRoute><AdminRoute><DashboardLayout /></AdminRoute></ProtectedRoute>}>
              <Route index element={<Navigate to="/admin/dashboard" replace />} />
              <Route path="dashboard" element={<AdminDashboard />} />
              <Route path="users" element={<UsersPage />} />
              <Route path="queue" element={<QueuePage />} />
              <Route path="resources" element={<ResourcesPage />} />
              <Route path="billing" element={<BillingPage />} />
              <Route path="api-keys" element={<APIKeysPage />} />
              <Route path="smtp" element={<SMTPPage />} />
              <Route path="config" element={<ConfigPage />} />
              <Route path="offers" element={<OffersPage />} />
              <Route path="ocr-settings" element={<OCRSettingsPage />} />
              <Route path="pricing" element={<PricingAdminPage />} />
            </Route>

            <Route path="*" element={<NotFound />} />
          </Routes>
        </BrowserRouter>
      </TooltipProvider>
    </QueryClientProvider>
  );
};

export default App;
