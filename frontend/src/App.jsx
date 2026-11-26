import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom'
import { useStore } from './store/useStore'
import Home from './pages/Home'
import Dashboard from './pages/Dashboard'
import LearningPath from './pages/LearningPath'
import PlaylistPage from './pages/PlaylistPage'
import Assessments from './pages/Assessments'
import Profile from './pages/Profile'
import MyLearning from './pages/MyLearning'
import GapAnalysis from './pages/GapAnalysis'
import Settings from './pages/Settings'
import ProtectedLayout from './components/ProtectedLayout'
import ErrorBoundary from './components/ErrorBoundary'

function App() {
  const { isAuthenticated } = useStore()

  const renderProtected = (Component) =>
    isAuthenticated ? (
      <ProtectedLayout>
        <Component />
      </ProtectedLayout>
    ) : (
      <Navigate to="/" replace />
    )

  return (
    <Router>
      <ErrorBoundary>
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/dashboard" element={renderProtected(Dashboard)} />
          <Route path="/learning-path" element={renderProtected(LearningPath)} />
          <Route path="/my-learning" element={renderProtected(MyLearning)} />
          <Route path="/gap-analysis" element={renderProtected(GapAnalysis)} />
          <Route path="/playlist/:skillName" element={renderProtected(PlaylistPage)} />
          <Route path="/assessments" element={renderProtected(Assessments)} />
          <Route path="/profile" element={renderProtected(Profile)} />
          <Route path="/settings" element={renderProtected(Settings)} />
        </Routes>
      </ErrorBoundary>
    </Router>
  )
}

export default App
