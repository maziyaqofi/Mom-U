from app.database.connection import get_connection


SOURCE_CODE = "USDA_SR_LEGACY"


class NutritionService:

    def search_foods(
        self,
        query: str = "",
        limit: int = 20,
        offset: int = 0,
    ):
        clean_query = (query or "").strip()

        with get_connection() as connection:
            rows = connection.execute("""
                SELECT
                    f.source_food_id AS fdc_id,
                    f.description,
                    f.data_type,
                    fc.description AS category,
                    cl.food_context,
                    cl.food_form,
                    cl.processing_level,
                    cl.classification_confidence,
                    cl.review_status
                FROM foods f

                JOIN nutrition_sources ns
                    ON f.source_id = ns.id

                LEFT JOIN food_categories fc
                    ON f.category_id = fc.id

                LEFT JOIN food_classifications cl
                    ON f.id = cl.food_id

                WHERE ns.source_code = ?
                  AND LOWER(f.description) LIKE LOWER(?)

                ORDER BY f.description
                LIMIT ? OFFSET ?
            """, (
                SOURCE_CODE,
                f"%{clean_query}%",
                limit,
                offset,
            )).fetchall()

            total = connection.execute("""
                SELECT COUNT(*)
                FROM foods f
                JOIN nutrition_sources ns
                    ON f.source_id = ns.id
                WHERE ns.source_code = ?
                  AND LOWER(f.description) LIKE LOWER(?)
            """, (
                SOURCE_CODE,
                f"%{clean_query}%",
            )).fetchone()[0]

        return {
            "query": clean_query,
            "total": total,
            "limit": limit,
            "offset": offset,
            "results": [dict(row) for row in rows],
        }

    def get_food_by_id(self, fdc_id: int):
        with get_connection() as connection:
            row = connection.execute("""
                SELECT
                    f.source_food_id AS fdc_id,
                    f.description,
                    f.data_type,
                    f.publication_date,
                    fc.description AS category,
                    cl.food_context,
                    cl.food_form,
                    cl.processing_level,
                    cl.classification_confidence,
                    cl.review_status
                FROM foods f

                JOIN nutrition_sources ns
                    ON f.source_id = ns.id

                LEFT JOIN food_categories fc
                    ON f.category_id = fc.id

                LEFT JOIN food_classifications cl
                    ON f.id = cl.food_id

                WHERE ns.source_code = ?
                  AND f.source_food_id = ?
            """, (
                SOURCE_CODE,
                fdc_id,
            )).fetchone()

        return dict(row) if row else None

    def get_food_nutrients(self, fdc_id: int):
        with get_connection() as connection:
            food = connection.execute("""
                SELECT id, description
                FROM foods
                WHERE source_food_id = ?
                  AND source_id = (
                      SELECT id
                      FROM nutrition_sources
                      WHERE source_code = ?
                  )
            """, (
                fdc_id,
                SOURCE_CODE,
            )).fetchone()

            if not food:
                return None

            rows = connection.execute("""
                SELECT
                    n.source_nutrient_id AS nutrient_id,
                    n.name AS nutrient,
                    fn.amount,
                    n.unit_name,
                    fn.data_points
                FROM food_nutrients fn

                JOIN nutrients n
                    ON fn.nutrient_id = n.id

                WHERE fn.food_id = ?
                ORDER BY n.nutrient_rank
            """, (food["id"],)).fetchall()

        return {
            "fdc_id": fdc_id,
            "food": food["description"],
            "basis": "per 100 g",
            "total": len(rows),
            "nutrients": [dict(row) for row in rows],
        }

    def get_food_portions(self, fdc_id: int):
        with get_connection() as connection:
            food = connection.execute("""
                SELECT id, description
                FROM foods
                WHERE source_food_id = ?
                  AND source_id = (
                      SELECT id
                      FROM nutrition_sources
                      WHERE source_code = ?
                  )
            """, (
                fdc_id,
                SOURCE_CODE,
            )).fetchone()

            if not food:
                return None

            rows = connection.execute("""
                SELECT
                    fp.source_portion_id AS portion_id,
                    fp.sequence_number,
                    fp.amount,
                    mu.unit_name,
                    fp.portion_description,
                    fp.modifier,
                    fp.gram_weight
                FROM food_portions fp

                LEFT JOIN measure_units mu
                    ON fp.measure_unit_id = mu.id

                WHERE fp.food_id = ?
                ORDER BY fp.sequence_number
            """, (food["id"],)).fetchall()

        return {
            "fdc_id": fdc_id,
            "food": food["description"],
            "total": len(rows),
            "portions": [dict(row) for row in rows],
        }


nutrition_service = NutritionService()