import { Link } from 'react-router-dom'
import type { Country } from '../types/country'

interface CountryCardProps {
  country: Country
}

export function CountryCard({ country }: CountryCardProps) {
  return (
    <Link
      to={`/country/${country.iso_code}`}
      className="block bg-white rounded-lg shadow-md hover:shadow-lg transition-shadow p-4"
    >
      <div className="flex items-start gap-3">
        <span className="text-4xl">{country.flag_emoji}</span>
        <div className="flex-1 min-w-0">
          <h3 className="font-semibold text-lg truncate">{country.name}</h3>
          <p className="text-gray-600 text-sm">{country.capital}</p>
          <div className="flex flex-wrap gap-1 mt-2">
            <span className="px-2 py-0.5 bg-blue-100 text-blue-800 text-xs rounded">
              {country.region}
            </span>
            <span className="px-2 py-0.5 bg-green-100 text-green-800 text-xs rounded">
              {country.government_type.replace(/_/g, ' ')}
            </span>
          </div>
        </div>
      </div>
      <div className="mt-3 text-sm text-gray-500">
        Population: {country.population.toLocaleString()}
      </div>
    </Link>
  )
}
