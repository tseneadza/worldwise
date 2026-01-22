import { Link } from 'react-router-dom'
import type { ReactNode } from 'react'

interface LayoutProps {
  children: ReactNode
}

export function Layout({ children }: LayoutProps) {
  return (
    <div className="min-h-screen flex flex-col">
      <header className="bg-primary-600 text-white shadow-md">
        <nav className="container mx-auto px-4 py-4 flex items-center justify-between">
          <Link to="/" className="text-2xl font-bold">
            WorldWise
          </Link>
          <div className="flex gap-6">
            <Link to="/" className="hover:text-primary-50 transition-colors">
              Explore
            </Link>
            <Link to="/ask" className="hover:text-primary-50 transition-colors">
              Ask AI
            </Link>
          </div>
        </nav>
      </header>
      <main className="flex-1 container mx-auto px-4 py-8">
        {children}
      </main>
      <footer className="bg-gray-100 border-t">
        <div className="container mx-auto px-4 py-4 text-center text-gray-600">
          WorldWise - Learn about countries of the world
        </div>
      </footer>
    </div>
  )
}
