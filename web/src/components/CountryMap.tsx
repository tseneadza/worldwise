import { useEffect, useRef } from 'react'
import L from 'leaflet'
import 'leaflet/dist/leaflet.css'
import type { Country } from '../types/country'

interface CountryMapProps {
  country: Country
  className?: string
}

export function CountryMap({ country, className = 'h-64' }: CountryMapProps) {
  const mapRef = useRef<HTMLDivElement>(null)
  const mapInstanceRef = useRef<L.Map | null>(null)

  useEffect(() => {
    if (!mapRef.current) return

    // Clean up previous map instance
    if (mapInstanceRef.current) {
      mapInstanceRef.current.remove()
    }

    const map = L.map(mapRef.current).setView(
      [country.latitude, country.longitude],
      5
    )

    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
      attribution: '&copy; OpenStreetMap contributors',
    }).addTo(map)

    L.marker([country.latitude, country.longitude])
      .addTo(map)
      .bindPopup(`<b>${country.name}</b><br>${country.capital}`)
      .openPopup()

    mapInstanceRef.current = map

    return () => {
      map.remove()
    }
  }, [country])

  return <div ref={mapRef} className={className} />
}
