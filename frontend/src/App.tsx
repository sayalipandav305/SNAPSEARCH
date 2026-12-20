import { lazy, Suspense } from 'react'
import {
  BrowserRouter,
  Navigate,
  Route,
  Routes,
} from 'react-router-dom'

import DashboardShell from './components/layout/DashboardShell'
import { useAuth } from './context/useAuth'

const LoginPage = lazy(() => import('./pages/auth/LoginPage'))
const RegisterPage = lazy(() => import('./pages/auth/RegisterPage'))
const DashboardPage = lazy(() => import('./pages/dashboard/DashboardPage'))
const AlbumsPage = lazy(() => import('./pages/albums/AlbumsPage'))
const AlbumDetailPage = lazy(() => import('./pages/albums/AlbumDetailPage'))
const MyPhotosPage = lazy(() => import('./pages/photos/MyPhotosPage'))
const UploadPhotosPage = lazy(() => import('./pages/photos/UploadPhotosPage'))
const FaceProfilePage = lazy(() => import('./pages/face-profile/FaceProfilePage'))
const MatchingPage = lazy(() => import('./pages/face-profile/MatchingPage'))
const SettingsPage = lazy(() => import('./pages/settings/SettingsPage'))

function PageLoader() {
  return (
    <div className="flex min-h-[60vh] items-center justify-center">
      <div
        role="status"
        aria-label="Loading page"
        className="h-8 w-8 animate-spin rounded-full border-2 border-[#2F4BFF] border-t-transparent"
      />
    </div>
  )
}

function ProtectedLayout() {
  const { isAuthenticated, isLoading, logout } = useAuth()

  if (isLoading) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-[#ECEDEF]">
        <PageLoader />
      </div>
    )
  }

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />
  }

  return <DashboardShell onLogout={logout} />
}

export default function App() {
  return (
    <BrowserRouter>
      <Suspense fallback={<PageLoader />}>
        <Routes>
          <Route path="/" element={<Navigate to="/login" replace />} />
          <Route path="/login" element={<LoginPage />} />
          <Route path="/register" element={<RegisterPage />} />

          <Route element={<ProtectedLayout />}>
            <Route path="/dashboard" element={<DashboardPage />} />
            <Route path="/albums" element={<AlbumsPage />} />
            <Route path="/albums/:albumId" element={<AlbumDetailPage />} />
            <Route path="/albums/:albumId/upload" element={<UploadPhotosPage />} />
            <Route path="/my-photos" element={<MyPhotosPage />} />
            <Route path="/face-profile" element={<FaceProfilePage />} />
            <Route path="/matching" element={<MatchingPage />} />
            <Route path="/settings" element={<SettingsPage />} />
          </Route>

          <Route path="*" element={<Navigate to="/dashboard" replace />} />
        </Routes>
      </Suspense>
    </BrowserRouter>
  )
}
