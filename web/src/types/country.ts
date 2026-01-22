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
  alliances: string[]
  bordering_countries: string[]
  head_of_state: string | null
  head_of_government: string | null
  flag_emoji: string | null
  interesting_facts: string[]
}

export interface AIResponse {
  answer: string
  confidence: number
  sources: string[]
}
