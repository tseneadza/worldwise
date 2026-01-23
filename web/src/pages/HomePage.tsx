import { useState } from 'react'
import { useCountries } from '../hooks/useCountries'
import { CountryCard } from '../components/CountryCard'
import { SearchBar } from '../components/SearchBar'

type FilterState = {
  region?: string
  nato?: boolean
  eu?: boolean
  territory_type?: string
}

export function HomePage() {
  const [filter, setFilter] = useState<FilterState>({})
  const { data: countries, isLoading } = useCountries(filter)

  const regions = ['All', 'Africa', 'Americas', 'Asia', 'Europe', 'Oceania']
  
  const territoryOptions = [
    { value: '', label: 'All Places' },
    { value: 'sovereign_state', label: '🏛️ Countries Only' },
    { value: 'territories', label: '🗺️ Territories Only' },
    { value: 'disputed_territory', label: '⚔️ Disputed' },
    { value: 'autonomous_region', label: '🔷 Autonomous' },
    { value: 'dependent_territory', label: '🔗 Dependent' },
  ]

  const handleTerritoryFilter = (value: string) => {
    setFilter(prev => ({ 
      ...prev, 
      territory_type: value || undefined,
      nato: undefined,
      eu: undefined,
    }))
  }

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-3xl font-bold mb-4">Explore Countries & Territories</h1>
        <div className="flex flex-col gap-4">
          <SearchBar />
          
          {/* Territory Type Filter */}
          <div className="flex gap-2 flex-wrap items-center">
            <span className="text-sm font-medium text-gray-600">Type:</span>
            {territoryOptions.map((opt) => (
              <button
                key={opt.value}
                onClick={() => handleTerritoryFilter(opt.value)}
                className={`px-3 py-1 rounded-full text-sm transition-colors ${
                  (opt.value === '' && !filter.territory_type) || filter.territory_type === opt.value
                    ? 'bg-emerald-600 text-white'
                    : 'bg-gray-200 hover:bg-gray-300'
                }`}
              >
                {opt.label}
              </button>
            ))}
          </div>

          {/* Region Filter */}
          <div className="flex gap-2 flex-wrap items-center">
            <span className="text-sm font-medium text-gray-600">Region:</span>
            {regions.map((region) => (
              <button
                key={region}
                onClick={() => setFilter(prev => ({ 
                  ...prev, 
                  region: region === 'All' ? undefined : region,
                  nato: undefined,
                  eu: undefined,
                }))}
                className={`px-3 py-1 rounded-full text-sm transition-colors ${
                  (region === 'All' && !filter.region) || filter.region === region
                    ? 'bg-primary-600 text-white'
                    : 'bg-gray-200 hover:bg-gray-300'
                }`}
              >
                {region}
              </button>
            ))}
          </div>

          {/* Alliance Filter */}
          <div className="flex gap-2 flex-wrap items-center">
            <span className="text-sm font-medium text-gray-600">Alliance:</span>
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
        <div className="text-center py-8">Loading...</div>
      ) : (
        <>
          <div className="mb-4 text-sm text-gray-600">
            Showing {countries?.length || 0} {filter.territory_type === 'territories' ? 'territories' : filter.territory_type === 'sovereign_state' ? 'countries' : 'places'}
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
            {countries?.map((country) => (
              <CountryCard key={country.iso_code} country={country} />
            ))}
          </div>
        </>
      )}
    </div>
  )
}
