import { useParams, Link } from 'react-router-dom'
import { useCountry, useCountryDishes } from '../hooks/useCountries'
import { CountryMap } from '../components/CountryMap'
import { BorderingCountryLink } from '../components/BorderingCountryLink'
import { LeaderHoverCard } from '../components/LeaderHoverCard'

export function CountryPage() {
  const { code } = useParams<{ code: string }>()
  const { data: country, isLoading, error } = useCountry(code!)
  const { data: dishes } = useCountryDishes(code!)

  if (isLoading) {
    return <div className="text-center py-8">Loading...</div>
  }

  if (error || !country) {
    return (
      <div className="text-center py-8">
        <p className="text-red-600">Country not found</p>
        <Link to="/" className="text-primary-600 hover:underline">
          Back to home
        </Link>
      </div>
    )
  }

  return (
    <div className="max-w-4xl mx-auto">
      <Link to="/" className="text-primary-600 hover:underline mb-4 inline-block">
        &larr; Back to countries
      </Link>

      <div className="bg-white rounded-lg shadow-lg overflow-hidden">
        <div className="p-6 border-b">
          <div className="flex items-center gap-4">
            <span className="text-6xl">{country.flag_emoji}</span>
            <div>
              <h1 className="text-3xl font-bold">{country.name}</h1>
              <p className="text-gray-600">{country.official_name}</p>
            </div>
          </div>
        </div>

        <div className="grid md:grid-cols-2 gap-6 p-6">
          <div>
            <h2 className="text-xl font-semibold mb-4">Information</h2>
            <dl className="space-y-2">
              <div className="flex justify-between">
                <dt className="text-gray-600">Capital</dt>
                <dd className="font-medium">{country.capital}</dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-gray-600">Region</dt>
                <dd className="font-medium">{country.region} / {country.subregion}</dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-gray-600">Population</dt>
                <dd className="font-medium">{country.population.toLocaleString()}</dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-gray-600">Area</dt>
                <dd className="font-medium">{country.area_km2.toLocaleString()} km²</dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-gray-600">Government</dt>
                <dd className="font-medium capitalize">{country.government_type.replace(/_/g, ' ')}</dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-gray-600">Languages</dt>
                <dd className="font-medium">{country.languages.join(', ')}</dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-gray-600">Currency</dt>
                <dd className="font-medium">{country.currency}</dd>
              </div>
              {country.head_of_state && (
                <div className="flex justify-between items-center">
                  <dt className="text-gray-600">Head of State</dt>
                  <dd>
                    <LeaderHoverCard
                      name={country.head_of_state}
                      imageUrl={country.head_of_state_image_url}
                      role="Head of State"
                    />
                  </dd>
                </div>
              )}
              {country.head_of_government && country.head_of_government !== country.head_of_state && (
                <div className="flex justify-between items-center">
                  <dt className="text-gray-600">Head of Government</dt>
                  <dd>
                    <LeaderHoverCard
                      name={country.head_of_government}
                      imageUrl={country.head_of_government_image_url}
                      role="Head of Government"
                    />
                  </dd>
                </div>
              )}
            </dl>

            {country.alliances.length > 0 && (
              <div className="mt-4">
                <h3 className="font-semibold mb-2">Alliances</h3>
                <div className="flex flex-wrap gap-2">
                  {country.alliances.map((alliance) => (
                    <span
                      key={alliance}
                      className="px-2 py-1 bg-blue-100 text-blue-800 rounded text-sm"
                    >
                      {alliance}
                    </span>
                  ))}
                </div>
              </div>
            )}
          </div>

          <div>
            <h2 className="text-xl font-semibold mb-4">Location</h2>
            <CountryMap country={country} className="h-64 rounded-lg" />
          </div>
        </div>

        <div className="px-6 pb-2">
          <div className="rounded-lg border border-orange-200 bg-orange-50 p-4">
            <h2 className="text-lg font-semibold mb-1">National Dish</h2>
            <p className="text-gray-700">
              {dishes?.national_dish?.dish_name || 'Cuisine details are being prepared.'}
            </p>
            <Link
              to={`/country/${country.iso_code}/dishes`}
              className="inline-block mt-2 text-primary-700 hover:underline"
            >
              Explore popular dishes and recipes &rarr;
            </Link>
          </div>
        </div>

        {country.bordering_countries.length > 0 && (
          <div className="px-6 pb-6">
            <h3 className="font-semibold mb-2">Bordering Countries</h3>
            <div className="flex flex-wrap gap-2">
              {country.bordering_countries.map((code) => (
                <BorderingCountryLink key={code} isoCode={code} />
              ))}
            </div>
          </div>
        )}

        {country.interesting_facts.length > 0 && (
          <div className="p-6 bg-green-50 border-t">
            <h2 className="text-xl font-semibold mb-4">Interesting Facts</h2>
            <ul className="space-y-2">
              {country.interesting_facts.map((fact, index) => (
                <li key={index} className="flex items-start gap-2">
                  <span className="text-green-600">•</span>
                  <span>{fact}</span>
                </li>
              ))}
            </ul>
          </div>
        )}
      </div>
    </div>
  )
}
