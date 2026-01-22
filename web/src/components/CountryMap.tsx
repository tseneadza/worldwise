import { useEffect, useRef, useId } from 'react'
import L from 'leaflet'
import 'leaflet/dist/leaflet.css'
import type { Country } from '../types/country'

interface CountryMapProps {
  country: Country
  className?: string
}

export function CountryMap({ country, className = 'h-64' }: CountryMapProps) {
  const mapId = useId()
  const mapInstanceRef = useRef<L.Map | null>(null)

  useEffect(() => {
    const container = document.getElementById(mapId)
    if (!container) return

    // Clean up previous map instance if it exists
    if (mapInstanceRef.current) {
      mapInstanceRef.current.remove()
      mapInstanceRef.current = null
    }

    // Also check if Leaflet already initialized on this container
    if ((container as any)._leaflet_id) {
      delete (container as any)._leaflet_id
    }

    const map = L.map(container).setView(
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
      if (mapInstanceRef.current) {
        mapInstanceRef.current.remove()
        mapInstanceRef.current = null
      }
    }
  }, [country, mapId])

  return <div id={mapId} className={className} />
}
