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


GENERATE_COUNTRY_DATA_PROMPT = """Generate comprehensive data for the country: {country_name}

You must return ONLY valid JSON matching this exact structure (no markdown, no explanation):

{{
  "iso_code": "XX",
  "name": "Common Name",
  "official_name": "Official Full Name",
  "capital": "Capital City",
  "region": "Geographic Region",
  "subregion": "Geographic Subregion",
  "population": 0,
  "area_km2": 0.0,
  "government_type": "democracy|monarchy|constitutional_monarchy|communist|authoritarian|theocracy|federal_republic|parliamentary|other",
  "languages": ["Language1", "Language2"],
  "currency": "XXX",
  "latitude": 0.0,
  "longitude": 0.0,
  "alliances": ["NATO", "UN", "EU", "ASEAN", "AU", "BRICS", "G7", "G20", "Commonwealth"],
  "bordering_countries": ["XX", "YY"],
  "head_of_state": "Name or null",
  "head_of_government": "Name or null",
  "flag_emoji": "🇽🇽",
  "interesting_facts": ["Fact 1", "Fact 2", "Fact 3"]
}}

Rules:
- iso_code: Use the 2-letter ISO 3166-1 alpha-2 code
- government_type: Must be exactly one of the listed options
- alliances: Only include alliances from the list that the country is actually a member of
- latitude/longitude: Use the capital city's coordinates
- population and area_km2: Use current/recent accurate data
- Return ONLY the JSON object, no other text"""
