import { Link, useParams } from 'react-router-dom'
import { useCountry, useCountryDishes } from '../hooks/useCountries'

export function CountryDishesPage() {
  const { code } = useParams<{ code: string }>()
  const { data: country } = useCountry(code!)
  const { data, isLoading, error } = useCountryDishes(code!)

  if (isLoading) {
    return <div className="text-center py-8">Loading dishes...</div>
  }

  if (error || !data) {
    return (
      <div className="text-center py-8">
        <p className="text-red-600">Dish data not available</p>
        <Link to={code ? `/country/${code}` : '/'} className="text-primary-600 hover:underline">
          Back
        </Link>
      </div>
    )
  }

  return (
    <div className="max-w-4xl mx-auto">
      <Link to={code ? `/country/${code}` : '/'} className="text-primary-600 hover:underline mb-4 inline-block">
        &larr; Back to country
      </Link>

      <div className="bg-white rounded-lg shadow-lg p-6 space-y-6">
        <div>
          <h1 className="text-3xl font-bold">{country?.name || data.iso_code} Cuisine</h1>
          <p className="text-gray-600">National dish and popular dishes</p>
        </div>

        {data.national_dish && (
          <section className="p-4 rounded border border-emerald-200 bg-emerald-50">
            <h2 className="text-xl font-semibold mb-2">National Dish</h2>
            <p className="font-medium">{data.national_dish.dish_name}</p>
            {data.national_dish.recipe && (
              <details className="mt-2">
                <summary className="cursor-pointer text-primary-700">View recipe</summary>
                <pre className="whitespace-pre-wrap mt-2 text-sm">{data.national_dish.recipe}</pre>
              </details>
            )}
          </section>
        )}

        <section>
          <h2 className="text-xl font-semibold mb-3">Popular Dishes</h2>
          <div className="space-y-3">
            {data.popular_dishes.map((dish) => (
              <div key={dish.dish_name} className="border rounded p-3">
                <p className="font-medium">{dish.dish_name}</p>
                {dish.recipe ? (
                  <details className="mt-2">
                    <summary className="cursor-pointer text-primary-700">View recipe</summary>
                    <pre className="whitespace-pre-wrap mt-2 text-sm">{dish.recipe}</pre>
                  </details>
                ) : (
                  <p className="text-sm text-gray-500 mt-1">Recipe not available.</p>
                )}
              </div>
            ))}
          </div>
        </section>
      </div>
    </div>
  )
}
