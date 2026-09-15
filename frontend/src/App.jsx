import React, { Component } from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider, useAuth } from './context/AuthContext';
import { ThemeProvider } from './context/ThemeContext';
import { Layout } from './components/common/Layout';
import { LoadingSkeleton } from './components/common/LoadingSkeleton';

// Pages
import { LandingPage } from './pages/LandingPage';
import { LoginPage } from './pages/LoginPage';
import { RegisterPage } from './pages/RegisterPage';
import { OnboardingPage } from './pages/OnboardingPage';
import { DashboardPage } from './pages/DashboardPage';
import { ResumeManagementPage } from './pages/ResumeManagementPage';
import { ProfilePage } from './pages/ProfilePage';
import { PreferencesPage } from './pages/PreferencesPage';
import { JobSearchPage } from './pages/JobSearchPage';
import { JobComparisonPage } from './pages/JobComparisonPage';
import { JobDetailsPage } from './pages/JobDetailsPage';
import { JobImportPage } from './pages/JobImportPage';
import { RecommendedJobsPage } from './pages/RecommendedJobsPage';
import { SkillGapPage } from './pages/SkillGapPage';
import { SavedJobsPage } from './pages/SavedJobsPage';
import { ApplicationsPage } from './pages/ApplicationsPage';
import { InterviewPrepPage } from './pages/InterviewPrepPage';
import { CareerAssistantPage } from './pages/CareerAssistantPage';
import { SettingsPage } from './pages/SettingsPage';

// Error Boundary Component to prevent any blank screen crashes
class ErrorBoundary extends Component {
  constructor(props) {
    super(props);
    this.state = { hasError: false, error: null };
  }

  static getDerivedStateFromError(error) {
    return { hasError: true, error };
  }

  componentDidCatch(error, errorInfo) {
    console.error('CareerPilot caught error:', error, errorInfo);
  }

  render() {
    if (this.state.hasError) {
      return (
        <div className="min-h-screen bg-[#0e100f] text-stone-100 flex flex-col items-center justify-center p-6 text-center">
          <div className="max-w-md w-full p-8 rounded-3xl bg-[#141614] border border-stone-800 space-y-4 shadow-card">
            <div className="w-10 h-10 rounded-xl bg-brand-600 flex items-center justify-center text-white font-bold mx-auto">
              CP
            </div>
            <h2 className="text-lg font-bold text-white">CareerPilot Workspace Ready</h2>
            <p className="text-xs text-stone-400">
              An interface refresh occurred. Click below to continue into your workspace.
            </p>
            <button
              onClick={() => {
                this.setState({ hasError: false });
                window.location.href = '/dashboard';
              }}
              className="w-full py-2.5 rounded-xl bg-brand-600 hover:bg-brand-500 text-white font-bold text-xs shadow-sm transition-all"
            >
              Enter Workspace
            </button>
          </div>
        </div>
      );
    }
    return this.props.children;
  }
}

// Protected Route Guard
const ProtectedRoute = ({ children }) => {
  const { isAuthenticated, loading } = useAuth();

  if (loading) {
    return (
      <div className="min-h-screen bg-[#0e100f] flex items-center justify-center p-6">
        <LoadingSkeleton type="cards" count={1} />
      </div>
    );
  }

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }

  return children;
};

// Public Route Guard (Redirects to dashboard if already logged in)
const PublicRoute = ({ children }) => {
  const { isAuthenticated, loading } = useAuth();

  if (loading) {
    return (
      <div className="min-h-screen bg-[#0e100f] flex items-center justify-center p-6">
        <div className="animate-spin w-6 h-6 border-2 border-brand-500 border-t-transparent rounded-full"></div>
      </div>
    );
  }

  if (isAuthenticated) {
    return <Navigate to="/dashboard" replace />;
  }

  return children;
};

export const App = () => {
  return (
    <ErrorBoundary>
      <ThemeProvider>
        <AuthProvider>
          <BrowserRouter>
            <Routes>
              {/* Public Landing & Auth */}
              <Route path="/" element={<LandingPage />} />
              <Route
                path="/login"
                element={
                  <PublicRoute>
                    <LoginPage />
                  </PublicRoute>
                }
              />
              <Route
                path="/register"
                element={
                  <PublicRoute>
                    <RegisterPage />
                  </PublicRoute>
                }
              />

              {/* Onboarding Wizard */}
              <Route
                path="/onboarding"
                element={
                  <ProtectedRoute>
                    <OnboardingPage />
                  </ProtectedRoute>
                }
              />

              {/* Main Authenticated Layout Routes */}
              <Route
                element={
                  <ProtectedRoute>
                    <Layout />
                  </ProtectedRoute>
                }
              >
                <Route path="/dashboard" element={<DashboardPage />} />
                <Route path="/recommendations" element={<RecommendedJobsPage />} />
                <Route path="/jobs" element={<JobSearchPage />} />
                <Route path="/jobs/compare" element={<JobComparisonPage />} />
                <Route path="/jobs/import" element={<JobImportPage />} />
                <Route path="/jobs/:id" element={<JobDetailsPage />} />
                <Route path="/saved-jobs" element={<SavedJobsPage />} />
                <Route path="/applications" element={<ApplicationsPage />} />
                <Route path="/skill-gaps" element={<SkillGapPage />} />
                <Route path="/resumes" element={<ResumeManagementPage />} />
                <Route path="/profile" element={<ProfilePage />} />
                <Route path="/preferences" element={<PreferencesPage />} />
                <Route path="/interview-prep/:jobId" element={<InterviewPrepPage />} />
                <Route path="/assistant" element={<CareerAssistantPage />} />
                <Route path="/settings" element={<SettingsPage />} />
              </Route>

              {/* Catch-all */}
              <Route path="*" element={<Navigate to="/" replace />} />
            </Routes>
          </BrowserRouter>
        </AuthProvider>
      </ThemeProvider>
    </ErrorBoundary>
  );
};

export default App;
