import { Routes, Route } from 'react-router-dom'
import Layout from './components/Layout'
import Vacancies from './pages/Vacancies'
import Profile from './pages/Profile'
import Resume from './pages/Resume'
import Letter from './pages/Letter'
import Chat from './pages/Chat'

export default function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route index element={<Vacancies />} />
        <Route path="profile" element={<Profile />} />
        <Route path="resume" element={<Resume />} />
        <Route path="letter" element={<Letter />} />
        <Route path="chat" element={<Chat />} />
      </Route>
    </Routes>
  )
}
