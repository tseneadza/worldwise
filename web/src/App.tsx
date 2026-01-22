import { Routes, Route, Navigate } from 'react-router-dom'

// Placeholder page components
function HomePage() {
  return (
    <div className="min-h-screen flex flex-col items-center justify-center bg-gradient-to-br from-primary-500 to-primary-700">
      <h1 className="text-5xl font-bold text-white mb-4">WorldWise</h1>
      <p className="text-xl text-primary-100 mb-8">
        Keep track of your adventures around the world
      </p>
      <div className="space-x-4">
        <a
          href="/login"
          className="btn-primary bg-white text-primary-700 hover:bg-primary-50"
        >
          Login
        </a>
        <a
          href="/app"
          className="btn-secondary bg-primary-600 text-white border border-primary-400 hover:bg-primary-500"
        >
          Start Exploring
        </a>
      </div>
    </div>
  )
}

function LoginPage() {
  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-50">
      <div className="card max-w-md w-full">
        <h2 className="text-2xl font-bold text-gray-900 mb-6 text-center">
          Login to WorldWise
        </h2>
        <form className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Email
            </label>
            <input type="email" className="input" placeholder="you@example.com" />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Password
            </label>
            <input type="password" className="input" placeholder="••••••••" />
          </div>
          <button type="submit" className="btn-primary w-full">
            Sign In
          </button>
        </form>
        <p className="mt-4 text-center text-sm text-gray-600">
          Don't have an account?{' '}
          <a href="/register" className="text-primary-600 hover:text-primary-700">
            Sign up
          </a>
        </p>
      </div>
    </div>
  )
}

function RegisterPage() {
  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-50">
      <div className="card max-w-md w-full">
        <h2 className="text-2xl font-bold text-gray-900 mb-6 text-center">
          Create Account
        </h2>
        <form className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Username
            </label>
            <input type="text" className="input" placeholder="johndoe" />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Email
            </label>
            <input type="email" className="input" placeholder="you@example.com" />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Password
            </label>
            <input type="password" className="input" placeholder="••••••••" />
          </div>
          <button type="submit" className="btn-primary w-full">
            Create Account
          </button>
        </form>
        <p className="mt-4 text-center text-sm text-gray-600">
          Already have an account?{' '}
          <a href="/login" className="text-primary-600 hover:text-primary-700">
            Sign in
          </a>
        </p>
      </div>
    </div>
  )
}

function AppLayout() {
  return (
    <div className="min-h-screen flex">
      {/* Sidebar */}
      <aside className="w-80 bg-gray-900 text-white p-6">
        <h1 className="text-2xl font-bold mb-8">WorldWise</h1>
        <nav className="space-y-2">
          <a
            href="/app/cities"
            className="block px-4 py-2 rounded-lg hover:bg-gray-800 transition-colors"
          >
            Cities
          </a>
          <a
            href="/app/countries"
            className="block px-4 py-2 rounded-lg hover:bg-gray-800 transition-colors"
          >
            Countries
          </a>
        </nav>
        <div className="mt-auto pt-8">
          <a
            href="/"
            className="block px-4 py-2 text-gray-400 hover:text-white transition-colors"
          >
            Logout
          </a>
        </div>
      </aside>

      {/* Main content area with map placeholder */}
      <main className="flex-1 bg-gray-100 p-6">
        <div className="h-full bg-gray-300 rounded-xl flex items-center justify-center">
          <p className="text-gray-600 text-lg">Map Component Placeholder</p>
        </div>
      </main>
    </div>
  )
}

function CitiesPage() {
  return (
    <div className="p-6">
      <h2 className="text-2xl font-bold mb-4">Cities</h2>
      <p className="text-gray-600">Your visited cities will appear here.</p>
    </div>
  )
}

function CountriesPage() {
  return (
    <div className="p-6">
      <h2 className="text-2xl font-bold mb-4">Countries</h2>
      <p className="text-gray-600">Your visited countries will appear here.</p>
    </div>
  )
}

function NotFoundPage() {
  return (
    <div className="min-h-screen flex flex-col items-center justify-center bg-gray-50">
      <h1 className="text-6xl font-bold text-gray-300 mb-4">404</h1>
      <p className="text-xl text-gray-600 mb-8">Page not found</p>
      <a href="/" className="btn-primary">
        Go Home
      </a>
    </div>
  )
}

function App() {
  return (
    <Routes>
      <Route path="/" element={<HomePage />} />
      <Route path="/login" element={<LoginPage />} />
      <Route path="/register" element={<RegisterPage />} />
      <Route path="/app" element={<AppLayout />}>
        <Route index element={<Navigate to="cities" replace />} />
        <Route path="cities" element={<CitiesPage />} />
        <Route path="countries" element={<CountriesPage />} />
      </Route>
      <Route path="*" element={<NotFoundPage />} />
    </Routes>
  )
}

export default App
