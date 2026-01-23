import { useState } from 'react'

interface LeaderHoverCardProps {
  name: string
  imageUrl?: string | null
  role: 'Head of State' | 'Head of Government'
  className?: string
}

export function LeaderHoverCard({
  name,
  imageUrl,
  role,
  className = '',
}: LeaderHoverCardProps) {
  const [isHovered, setIsHovered] = useState(false)
  const [imageError, setImageError] = useState(false)

  const handleImageError = () => {
    setImageError(true)
  }

  return (
    <div
      className={`relative inline-block ${className}`}
      onMouseEnter={() => setIsHovered(true)}
      onMouseLeave={() => setIsHovered(false)}
    >
      {/* Trigger text */}
      <span className="cursor-pointer text-primary-600 hover:text-primary-800 hover:underline font-medium transition-colors">
        {name}
      </span>

      {/* Hover card */}
      {isHovered && (
        <div
          className="absolute z-50 bottom-full left-1/2 -translate-x-1/2 mb-2 
                     bg-white rounded-lg shadow-xl border border-gray-200 
                     min-w-[200px] max-w-[280px] overflow-hidden
                     animate-in fade-in slide-in-from-bottom-2 duration-200"
        >
          {/* Image section */}
          {imageUrl && !imageError ? (
            <div className="relative w-full h-48 bg-gray-100">
              <img
                src={imageUrl}
                alt={`Portrait of ${name}`}
                className="w-full h-full object-cover object-top"
                onError={handleImageError}
                referrerPolicy="no-referrer"
              />
              {/* Gradient overlay */}
              <div className="absolute inset-x-0 bottom-0 h-16 bg-gradient-to-t from-black/60 to-transparent" />
            </div>
          ) : (
            <div className="w-full h-32 bg-gradient-to-br from-gray-200 to-gray-300 flex items-center justify-center">
              <svg
                className="w-16 h-16 text-gray-400"
                fill="none"
                stroke="currentColor"
                viewBox="0 0 24 24"
              >
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={1.5}
                  d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z"
                />
              </svg>
            </div>
          )}

          {/* Info section */}
          <div className="p-3">
            <h4 className="font-semibold text-gray-900 text-sm leading-tight">
              {name}
            </h4>
            <p className="text-xs text-gray-500 mt-0.5">{role}</p>
          </div>

          {/* Arrow pointer */}
          <div className="absolute left-1/2 -translate-x-1/2 -bottom-2 w-4 h-4 bg-white border-r border-b border-gray-200 rotate-45" />
        </div>
      )}
    </div>
  )
}
