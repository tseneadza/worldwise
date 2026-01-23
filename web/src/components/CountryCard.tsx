import { Link } from 'react-router-dom'
import type { Country } from '../types/country'

interface CountryCardProps {
  country: Country
}

const territoryLabels: Record<string, { label: string; color: string }> = {
  disputed_territory: { label: '⚔️ Disputed', color: 'bg-red-100 text-red-800' },
  dependent_territory: { label: '🔗 Dependent', color: 'bg-purple-100 text-purple-800' },
  autonomous_region: { label: '🔷 Autonomous', color: 'bg-amber-100 text-amber-800' },
  special_admin: { label: '✨ Special', color: 'bg-pink-100 text-pink-800' },
}

export function CountryCard({ country }: CountryCardProps) {
  const territoryInfo = country.is_territory ? territoryLabels[country.territory_type] : null

  return (
    <Link
      to={`/country/${country.iso_code}`}
      className="block bg-white rounded-lg shadow-md hover:shadow-lg transition-shadow p-4"
    >
      <div className="flex items-start gap-3">
        <span className="text-4xl">{country.flag_emoji || '🏳️'}</span>
        <div className="flex-1 min-w-0">
          <h3 className="font-semibold text-lg truncate">{country.name}</h3>
          <p className="text-gray-600 text-sm">{country.capital}</p>
          <div className="flex flex-wrap gap-1 mt-2">
            {territoryInfo && (
              <span className={`px-2 py-0.5 text-xs rounded ${territoryInfo.color}`}>
                {territoryInfo.label}
              </span>
            )}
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
