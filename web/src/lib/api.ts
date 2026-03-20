import axios from 'axios'
import type { Country, AIResponse, CountryDishesResponse } from '../types/country'

const api = axios.create({
  baseURL: '/api',
})

export async function getCountries(params?: {
  region?: string
  nato?: boolean
  eu?: boolean
  territory_type?: string  // 'sovereign_state', 'territories', 'disputed_territory', etc.
}): Promise<Country[]> {
  const { data } = await api.get('/countries', { params })
  return data.countries || data
}

export async function getCountry(code: string): Promise<Country> {
  const { data } = await api.get(`/countries/${code}`)
  return data
}

export async function ensureCountry(code: string): Promise<Country> {
  const { data } = await api.get(`/countries/${code}/ensure`)
  return data
}

export async function searchCountries(query: string): Promise<Country[]> {
  const { data } = await api.get('/countries/search', { params: { q: query } })
  return data.countries || data
}

export async function getCountryDishes(code: string): Promise<CountryDishesResponse> {
  const { data } = await api.get(`/countries/${code}/dishes`)
  return data
}

export interface ConversationMessage {
  role: 'user' | 'assistant'
  content: string
}

export async function askQuestion(
  question: string,
  options?: {
    countryCode?: string
    conversationHistory?: ConversationMessage[]
  }
): Promise<AIResponse> {
  const { data } = await api.post('/ai/ask', {
    question,
    country_codes: options?.countryCode ? [options.countryCode] : undefined,
    conversation_history: options?.conversationHistory,
  })
  return data
}
