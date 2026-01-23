import { useEffect, useRef, useId, useState } from 'react'
import L from 'leaflet'
import 'leaflet/dist/leaflet.css'
import type { Country } from '../types/country'

// Available map languages
const MAP_LANGUAGES = [
  { code: 'en', name: 'English' },
  { code: 'fr', name: 'Français' },
  { code: 'de', name: 'Deutsch' },
  { code: 'es', name: 'Español' },
  { code: 'ar', name: 'العربية' },
  { code: 'zh', name: '中文' },
  { code: 'ru', name: 'Русский' },
  { code: 'pt', name: 'Português' },
  { code: 'ja', name: '日本語' },
] as const

// Tile provider configurations
const TILE_PROVIDERS = {
  // CartoDB Voyager - clean, English-dominant labels
  cartodb: {
    url: 'https://{s}.basemaps.cartocdn.com/rastertiles/voyager/{z}/{x}/{y}{r}.png',
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors &copy; <a href="https://carto.com/attributions">CARTO</a>',
    maxZoom: 19,
  },
  // OpenStreetMap standard (local language labels)
  osm: {
    url: 'https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png',
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
    maxZoom: 19,
  },
  // ESRI World Street Map - professional look
  esri: {
    url: 'https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}',
    attribution: 'Tiles &copy; Esri',
    maxZoom: 18,
  },
  // ESRI World Imagery - satellite
  satellite: {
    url: 'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
    attribution: 'Tiles &copy; Esri',
    maxZoom: 18,
  },
} as const

type TileProviderKey = keyof typeof TILE_PROVIDERS

interface CountryMapProps {
  country: Country
  className?: string
  showLanguageSelector?: boolean
}

export function CountryMap({ 
  country, 
  className = 'h-64',
  showLanguageSelector = true,
}: CountryMapProps) {
  const mapId = useId()
  const mapInstanceRef = useRef<L.Map | null>(null)
  const tileLayerRef = useRef<L.TileLayer | null>(null)
  const [language, setLanguage] = useState<string>('en')
  const [tileProvider, setTileProvider] = useState<TileProviderKey>('cartodb')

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

    // Add the tile layer
    const provider = TILE_PROVIDERS[tileProvider]
    const tileLayer = L.tileLayer(provider.url, {
      attribution: provider.attribution,
      maxZoom: provider.maxZoom,
    }).addTo(map)

    tileLayerRef.current = tileLayer

    // Add marker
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
  }, [country, mapId, tileProvider])

  // Update tile layer when language or provider changes
  useEffect(() => {
    if (!mapInstanceRef.current || !tileLayerRef.current) return

    // Remove old tile layer
    tileLayerRef.current.remove()

    // Add new tile layer with updated settings
    const provider = TILE_PROVIDERS[tileProvider]
    const tileLayer = L.tileLayer(provider.url, {
      attribution: provider.attribution,
      maxZoom: provider.maxZoom,
    }).addTo(mapInstanceRef.current)

    tileLayerRef.current = tileLayer
  }, [language, tileProvider])

  return (
    <div className={`relative ${className}`}>
      {showLanguageSelector && (
        <div className="absolute top-2 right-2 z-[1000] flex gap-2">
          {/* Language selector */}
          <select
            value={language}
            onChange={(e) => setLanguage(e.target.value)}
            className="px-2 py-1 text-xs bg-white border border-gray-300 rounded shadow-sm focus:outline-none focus:ring-1 focus:ring-primary-500"
            title="Map Language"
          >
            {MAP_LANGUAGES.map((lang) => (
              <option key={lang.code} value={lang.code}>
                {lang.name}
              </option>
            ))}
          </select>

          {/* Map style selector */}
          <select
            value={tileProvider}
            onChange={(e) => setTileProvider(e.target.value as TileProviderKey)}
            className="px-2 py-1 text-xs bg-white border border-gray-300 rounded shadow-sm focus:outline-none focus:ring-1 focus:ring-primary-500"
            title="Map Style"
          >
            <option value="cartodb">Street (Clean)</option>
            <option value="esri">Street (Detailed)</option>
            <option value="osm">OpenStreetMap</option>
            <option value="satellite">Satellite</option>
          </select>
        </div>
      )}
      <div id={mapId} className="w-full h-full" />
    </div>
  )
}
