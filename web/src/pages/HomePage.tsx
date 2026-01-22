import { useState } from 'react'
import { useCountries } from '../hooks/useCountries'
import { CountryCard } from '../components/CountryCard'
import { SearchBar } from '../components/SearchBar'

export function HomePage() {
  const [filter, setFilter] = useState<{ region?: string; nato?: boolean; eu?: boolean }>({})
  const { data: countries, isLoading } = useCountries(filter)

  const regions = ['All', 'Africa', 'Americas', 'Asia', 'Europe', 'Oceania']

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-3xl font-bold mb-4">Explore Countries</h1>
        <div className="flex flex-col md:flex-row gap-4 items-start md:items-center">
          <SearchBar />
          <div className="flex gap-2 flex-wrap">
            {regions.map((region) => (
              <button
                key={region}
                onClick={() => setFilter(region === 'All' ? {} : { region })}
                className={`px-3 py-1 rounded-full text-sm transition-colors ${
                  (region === 'All' && !filter.region) || filter.region === region
                    ? 'bg-primary-600 text-white'
                    : 'bg-gray-200 hover:bg-gray-300'
                }`}
              >
                {region}
              </button>
            ))}
            <button
              onClick={() => setFilter({ nato: true })}
              className={`px-3 py-1 rounded-full text-sm transition-colors ${
                filter.nato ? 'bg-blue-600 text-white' : 'bg-gray-200 hover:bg-gray-300'
              }`}
            >
              NATO
            </button>
            <button
              onClick={() => setFilter({ eu: true })}
              className={`px-3 py-1 rounded-full text-sm transition-colors ${
                filter.eu ? 'bg-yellow-600 text-white' : 'bg-gray-200 hover:bg-gray-300'
              }`}
            >
              EU
            </button>
          </div>
        </div>
      </div>

      {isLoading ? (
        <div className="text-center py-8">Loading countries...</div>
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
          {countries?.map((country) => (
            <CountryCard key={country.iso_code} country={country} />
          ))}
        </div>
      )}
    </div>
  )
}
