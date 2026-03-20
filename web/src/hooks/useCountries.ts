import { useQuery, useMutation } from '@tanstack/react-query'
import { getCountries, getCountry, getCountryDishes, searchCountries, askQuestion, type ConversationMessage } from '../lib/api'

export function useCountries(params?: { 
  region?: string
  nato?: boolean
  eu?: boolean
  territory_type?: string
}) {
  return useQuery({
    queryKey: ['countries', params],
    queryFn: () => getCountries(params),
  })
}

export function useCountry(code: string) {
  return useQuery({
    queryKey: ['country', code],
    queryFn: () => getCountry(code),
    enabled: !!code,
  })
}

export function useCountryDishes(code: string) {
  return useQuery({
    queryKey: ['country', code, 'dishes'],
    queryFn: () => getCountryDishes(code),
    enabled: !!code,
  })
}

export function useCountrySearch(query: string) {
  return useQuery({
    queryKey: ['countries', 'search', query],
    queryFn: () => searchCountries(query),
    enabled: query.length >= 2,
  })
}

export function useAskQuestion() {
  return useMutation({
    mutationFn: ({ 
      question, 
      countryCode,
      conversationHistory,
    }: { 
      question: string
      countryCode?: string
      conversationHistory?: ConversationMessage[]
    }) => askQuestion(question, { countryCode, conversationHistory }),
  })
}
