import { Routes, Route } from 'react-router-dom'
import { Layout } from './components/Layout'
import { HomePage } from './pages/HomePage'
import { CountryPage } from './pages/CountryPage'
import { AskPage } from './pages/AskPage'
import { CountryDishesPage } from './pages/CountryDishesPage'

function App() {
  return (
    <Layout>
      <Routes>
        <Route path="/" element={<HomePage />} />
        <Route path="/country/:code" element={<CountryPage />} />
        <Route path="/country/:code/dishes" element={<CountryDishesPage />} />
        <Route path="/ask" element={<AskPage />} />
      </Routes>
    </Layout>
  )
}

export default App
