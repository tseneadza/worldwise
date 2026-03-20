from sqlalchemy.orm import Session

from worldwise_core.models.database import DishDB


class DishRepository:
    def __init__(self, session: Session):
        self.session = session

    def get_dishes_for_country(self, iso_code: str) -> list[DishDB]:
        return (
            self.session.query(DishDB)
            .filter(DishDB.iso_code == iso_code.upper())
            .order_by(DishDB.dish_role.asc(), DishDB.dish_name.asc())
            .all()
        )

    def has_dishes_for_country(self, iso_code: str) -> bool:
        return (
            self.session.query(DishDB)
            .filter(DishDB.iso_code == iso_code.upper())
            .first()
            is not None
        )

    def upsert_dishes_for_country(self, iso_code: str, dishes: list[dict]) -> list[DishDB]:
        normalized_iso = iso_code.upper()

        # Simple and deterministic upsert strategy: replace all rows for the country.
        self.session.query(DishDB).filter(DishDB.iso_code == normalized_iso).delete()

        rows: list[DishDB] = []
        for dish in dishes:
            row = DishDB(
                iso_code=normalized_iso,
                dish_name=dish["dish_name"],
                dish_role=dish["dish_role"],
                recipe=dish.get("recipe"),
            )
            self.session.add(row)
            rows.append(row)

        self.session.commit()

        return self.get_dishes_for_country(normalized_iso)
