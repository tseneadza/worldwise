import pytest
from worldwise_core.models.country import Country, GovernmentType, Alliance


def test_country_model_basic_fields():
    country = Country(
        iso_code="US",
        name="United States",
        official_name="United States of America",
        capital="Washington, D.C.",
        region="Americas",
        subregion="Northern America",
        population=331000000,
        area_km2=9833520,
        government_type=GovernmentType.DEMOCRACY,
        languages=["English"],
        currency="USD",
        latitude=38.8951,
        longitude=-77.0364,
    )
    assert country.iso_code == "US"
    assert country.name == "United States"
    assert country.government_type == GovernmentType.DEMOCRACY


def test_country_alliances():
    country = Country(
        iso_code="US",
        name="United States",
        official_name="United States of America",
        capital="Washington, D.C.",
        region="Americas",
        subregion="Northern America",
        population=331000000,
        area_km2=9833520,
        government_type=GovernmentType.DEMOCRACY,
        languages=["English"],
        currency="USD",
        latitude=38.8951,
        longitude=-77.0364,
        alliances=[Alliance.NATO, Alliance.UN],
    )
    assert Alliance.NATO in country.alliances
    assert country.is_nato_member


def test_government_types_exist():
    assert GovernmentType.DEMOCRACY
    assert GovernmentType.MONARCHY
    assert GovernmentType.COMMUNIST
    assert GovernmentType.AUTHORITARIAN
    assert GovernmentType.THEOCRACY
