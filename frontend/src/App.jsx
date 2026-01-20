import { useAuth } from './context/useAuth'
import Navbar from './components/Navbar'
import { Navigate, Route, BrowserRouter as Router, Routes } from 'react-router-dom'
import Login from './pages/Login'
import Register from './pages/Register'
import ProtectedRoute from './components/ProtectedRoute'
import Feed from './pages/Feed'
import { AuthProvider } from './context/AuthContext'
import Profile from './pages/Profile'

function AppRoutes() {
  const {user} = useAuth()

  return (
    <>
      <Navbar />
      <Routes>
        {/* Public Routes */}
        <Route 
          path="/login"  
          element={user ? <Navigate to="/" replace/> : <Login/>}
        />
        <Route
          path="/register"
          element={user ? <Navigate to="/" replace/> : <Register/>}
        />

        {/* Protected Routes */}
        <Route
          path="/"
          element={
            <ProtectedRoute>
              <Feed />
            </ProtectedRoute>
          }
        />
        <Route
          path="/profile"
          element={
            <ProtectedRoute>
              <Profile />
            </ProtectedRoute>
          }
        />

        {/* 404 Route */}
        <Route
          path="*"
          element={<Navigate to="/" replace />}
        />
      </Routes>
    </>
  )
}

function App(){
  return (
    <Router>
      <AuthProvider>
        <div className="min-h-screen bg-gray-50">
          <AppRoutes />
        </div>
      </AuthProvider>
    </Router>
  )
}

export default App
