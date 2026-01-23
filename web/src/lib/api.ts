import axios from 'axios'
import type { Country, AIResponse } from '../types/country'

const api = axios.create({
  baseURL: '/api',
})

export async function getCountries(params?: {
  region?: string
  nato?: boolean
  eu?: boolean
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

export async function askQuestion(question: string, countryCode?: string): Promise<AIResponse> {
  const { data } = await api.post('/ai/ask', {
    question,
    country_codes: countryCode ? [countryCode] : undefined,
  })
  return data
}
