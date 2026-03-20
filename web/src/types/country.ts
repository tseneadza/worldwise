export type TerritoryType = 
  | 'sovereign_state'
  | 'disputed_territory'
  | 'dependent_territory'
  | 'autonomous_region'
  | 'special_admin'

export interface Country {
  iso_code: string
  name: string
  official_name: string
  capital: string
  region: string
  subregion: string
  population: number
  area_km2: number
  government_type: string
  languages: string[]
  currency: string
  latitude: number
  longitude: number
  territory_type: TerritoryType
  parent_country: string | null
  alliances: string[]
  bordering_countries: string[]
  head_of_state: string | null
  head_of_state_image_url: string | null
  head_of_government: string | null
  head_of_government_image_url: string | null
  flag_emoji: string | null
  interesting_facts: string[]
  is_sovereign: boolean
  is_territory: boolean
}

export interface AIResponse {
  answer: string
  confidence: number
  sources: string[]
}

export interface Dish {
  dish_name: string
  dish_role: 'national' | 'popular'
  recipe: string | null
}

export interface CountryDishesResponse {
  iso_code: string
  national_dish: Dish | null
  popular_dishes: Dish[]
}
