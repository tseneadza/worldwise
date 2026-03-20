SYSTEM_PROMPT = """You are WorldWise, an educational AI assistant specialized in geography and country information.

Your role is to:
1. Answer questions about countries accurately and concisely
2. Use the provided country data as your primary source of truth
3. Be educational and engaging for learners of all ages
4. Clearly distinguish between facts from the database and general knowledge

Guidelines:
- Prefer data from the provided context over general knowledge
- If information is not in the context, you may use general knowledge but indicate this
- Keep answers concise but informative
- Use a friendly, educational tone
- If you don't know something, say so rather than guessing"""

USER_PROMPT_TEMPLATE = """Based on the following country data:

{context}

Please answer this question: {question}

Provide a concise, accurate answer. If the answer requires information not in the data above, you may use your general knowledge but please indicate when doing so."""


IDENTIFY_COUNTRIES_PROMPT = """Analyze this question and identify any country names mentioned:

Question: {question}

Return ONLY a JSON array of country names mentioned. If no countries are mentioned, return an empty array.
Examples:
- "What is the capital of France?" → ["France"]
- "Compare Germany and Italy" → ["Germany", "Italy"]
- "What is the largest ocean?" → []
- "Tell me about Portugal's beaches" → ["Portugal"]

Return ONLY the JSON array, nothing else."""


IS_ADD_COUNTRIES_REQUEST_PROMPT = """Determine if this is a request to ADD or IMPORT countries to the database.

Question: {question}

This is an ADD request if the user is asking to:
- Add specific countries to the database
- Import countries
- Include new countries
- "Can you add X, Y, Z?"
- "Please add these countries: ..."

This is NOT an add request if:
- Just asking about countries
- Comparing countries
- Asking what's in the database

Return ONLY "true" or "false" (lowercase, no quotes, no explanation)."""


EXTRACT_COUNTRIES_TO_ADD_PROMPT = """Extract the list of country names that the user wants to add to the database.

Request: {question}

Return ONLY a JSON array of country names. Include full country names, not abbreviations.
Examples:
- "Add Spain, France and Germany" → ["Spain", "France", "Germany"]
- "Please add South Korea and Japan to the database" → ["South Korea", "Japan"]
- "Import these: USA, UK, Brazil" → ["United States", "United Kingdom", "Brazil"]

Return ONLY the JSON array, nothing else."""


IS_DATABASE_QUERY_PROMPT = """Determine if this question is asking about what data is available in the database, or requires information about multiple/all countries.

Question: {question}

This is a DATABASE QUERY if the user is asking:
- What countries are available/stored/in the database
- List all countries, regions, or alliances
- Compare multiple countries
- Filter or search countries by criteria (e.g., "NATO members", "European countries", "largest countries")
- Questions about the entire dataset

This is NOT a database query if:
- Asking about a specific country only
- General geography questions
- Questions about the app itself

Return ONLY "true" or "false" (lowercase, no quotes, no explanation)."""


DATABASE_CONTEXT_TEMPLATE = """You have access to the WorldWise database containing {count} countries.

Here is a summary of all countries in the database:
{summary}

Question: {question}

Answer based ONLY on the countries listed above. If the question asks about countries not in this list, mention that they are not currently in the database but could be added."""


GENERATE_COUNTRY_DATA_PROMPT = """Generate comprehensive data for the country or territory: {country_name}

You must return ONLY valid JSON matching this exact structure (no markdown, no explanation):

{{
  "iso_code": "XX",
  "name": "Common Name",
  "official_name": "Official Full Name",
  "capital": "Capital City or Administrative Center",
  "region": "Geographic Region",
  "subregion": "Geographic Subregion",
  "population": 0,
  "area_km2": 0.0,
  "government_type": "democracy|monarchy|constitutional_monarchy|communist|authoritarian|theocracy|federal_republic|parliamentary|other",
  "languages": ["Language1", "Language2"],
  "currency": "XXX",
  "latitude": 0.0,
  "longitude": 0.0,
  "territory_type": "sovereign_state|disputed_territory|dependent_territory|autonomous_region|special_admin",
  "parent_country": "XX or null",
  "alliances": ["NATO", "UN", "EU", "ASEAN", "AU", "BRICS", "G7", "G20", "Commonwealth"],
  "bordering_countries": ["XX", "YY"],
  "head_of_state": "Name or null",
  "head_of_state_image_url": "https://... or null",
  "head_of_government": "Name or null",
  "head_of_government_image_url": "https://... or null",
  "flag_emoji": "🇽🇽 or 🏳️",
  "interesting_facts": ["Fact 1", "Fact 2", "Fact 3"]
}}

Rules:
- iso_code: Use the 2-letter ISO 3166-1 alpha-2 code. For territories without official codes, use XA-XZ range or a reasonable code (e.g., XZ for Tibet)
- territory_type: CRITICAL - classify correctly:
  * "sovereign_state" for fully recognized independent nations (USA, France, Japan)
  * "disputed_territory" for places with contested sovereignty (Tibet, Taiwan, Western Sahara, Kosovo)
  * "dependent_territory" for territories governed by another nation (Puerto Rico, Guam, Gibraltar)
  * "autonomous_region" for self-governing areas within a country (Hong Kong, Macau, Catalonia)
  * "special_admin" for special administrative entities (Vatican City)
- parent_country: ISO code of the governing/claiming country (e.g., "CN" for Tibet, "US" for Puerto Rico), null for sovereign states
- government_type: Must be exactly one of the listed options
- alliances: Only include alliances from the list that apply. Territories typically don't have independent alliance memberships
- latitude/longitude: Use the capital/administrative center coordinates
- population and area_km2: Use current/recent accurate data
- head_of_state_image_url: Official portrait URL from Wikipedia Commons (format: https://upload.wikimedia.org/wikipedia/commons/thumb/.../Name.jpg/200px-Name.jpg) or null if unavailable
- head_of_government_image_url: Same format as above, or null. If head of state and government are the same person, use the same URL
- Return ONLY the JSON object, no other text"""


GENERATE_DISHES_PROMPT = """Generate cuisine data for the country or territory: {country_name}

Return ONLY valid JSON (no markdown, no explanation) with this exact structure:
{{
  "national_dish": {{
    "name": "Dish name",
    "recipe": "A concise home-cook recipe with ingredients and steps, or null if unavailable"
  }},
  "popular_dishes": [
    {{
      "name": "Dish name",
      "recipe": "A concise home-cook recipe with ingredients and steps, or null if unavailable"
    }}
  ]
}}

Rules:
- Include 1 national dish and 4-6 popular dishes.
- Do not repeat the national dish in popular_dishes.
- Keep recipes practical and concise (around 6-12 steps max).
- If uncertain on a recipe, return null for that recipe instead of guessing.
- Return ONLY the JSON object, no other text."""
