import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { useCountrySearch } from '../hooks/useCountries'

export function SearchBar() {
  const [query, setQuery] = useState('')
  const [isOpen, setIsOpen] = useState(false)
  const navigate = useNavigate()
  const { data: results } = useCountrySearch(query)

  useEffect(() => {
    setIsOpen(query.length >= 2 && (results?.length ?? 0) > 0)
  }, [query, results])

  return (
    <div className="relative w-full max-w-md">
      <input
        type="text"
        placeholder="Search countries..."
        value={query}
        onChange={(e) => setQuery(e.target.value)}
        className="w-full px-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
      />
      {isOpen && results && (
        <div className="absolute z-10 w-full mt-1 bg-white border rounded-lg shadow-lg max-h-60 overflow-y-auto">
          {results.map((country) => (
            <button
              key={country.iso_code}
              onClick={() => {
                navigate(`/country/${country.iso_code}`)
                setQuery('')
                setIsOpen(false)
              }}
              className="w-full px-4 py-2 text-left hover:bg-gray-100 flex items-center gap-2"
            >
              <span>{country.flag_emoji}</span>
              <span>{country.name}</span>
              <span className="text-gray-500 text-sm ml-auto">{country.capital}</span>
            </button>
          ))}
        </div>
      )}
    </div>
  )
}
