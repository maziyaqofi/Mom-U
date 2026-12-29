document.addEventListener("DOMContentLoaded", () => {
    const pageContent = document.getElementById("page-content");

    if (!pageContent) {
        console.error("Element #page-content not found.");
        return;
    }

    pageContent.innerHTML = `
        <div class="page-heading">
            <div>
                <h1>Nutrition & Food</h1>
                <p>Explore food information and nutritional composition.</p>
            </div>
        </div>

            <form id="nutrition-search-form"
                  style="display:flex;gap:10px;flex-wrap:wrap;margin:22px 0;">

                <input
                    type="search"
                    id="food-search-input"
                    placeholder="Search foods, e.g. banana, milk, egg..."
                    aria-label="Search foods"
                    style="
                        flex:1;
                        min-width:220px;
                        padding:12px 15px;
                        border:1px solid var(--line);
                        border-radius:12px;
                        font:inherit;
                    "
                >

                <button type="submit" class="btn" id="food-search-button">
                    Search Food
                </button>
            </form>

            <div id="food-search-status"
                 class="muted"
                 role="status"
                 aria-live="polite"></div>

            <div id="food-search-results"
                style="margin-top:18px;">
            </div>

            <div id="food-detail-container"
                style="margin-top:24px;">
            </div>
    `;

    const searchForm = document.getElementById("nutrition-search-form");
    const searchInput = document.getElementById("food-search-input");
    const searchButton = document.getElementById("food-search-button");
    const statusElement = document.getElementById("food-search-status");
    const resultsElement = document.getElementById("food-search-results");

    searchForm.addEventListener("submit", async (event) => {
        event.preventDefault();

        const query = searchInput.value.trim();

        if (!query) {
            statusElement.textContent = "Please enter a food name.";
            resultsElement.replaceChildren();
            return;
        }

        searchButton.disabled = true;
        searchButton.textContent = "Searching...";
        statusElement.textContent = "Searching food database...";
        resultsElement.replaceChildren();

        try {
            const data = await NutritionAPI.searchFoods(query, 20, 0);

            statusElement.textContent =
                `${data.total} food results found for "${data.query}".`;

            renderFoodResults(data.results);

        } catch (error) {
            statusElement.textContent = error.message;
            resultsElement.replaceChildren();

        } finally {
            searchButton.disabled = false;
            searchButton.textContent = "Search Food";
        }
    });

    function renderFoodResults(foods) {
        resultsElement.replaceChildren();

        if (!foods || foods.length === 0) {
            statusElement.textContent = "No matching foods found.";
            return;
        }

        foods.forEach((food) => {
            const card = document.createElement("article");

            card.className = "card";
            card.style.marginBottom = "12px";
            card.style.boxShadow = "none";

            const title = document.createElement("h3");
            title.textContent = food.description;

            const category = document.createElement("p");
            category.className = "muted";
            category.textContent = food.category || "Category unavailable";

            const source = document.createElement("p");
            source.className = "muted";
            source.style.fontSize = "12px";
            source.textContent = `FDC ID: ${food.fdc_id}`;

            const details = document.createElement("button");
            details.type = "button";
            details.className = "btn";
            details.textContent = "View Details";

            details.addEventListener("click", () => {
                showFoodDetails(food.fdc_id);
            });

            card.append(title, category, source, details);
            resultsElement.appendChild(card);
        });
    }

    
    async function showFoodDetails(fdcId) {
        const detailContainer = document.getElementById(
            "food-detail-container"
        );

        detailContainer.innerHTML = `
            <section class="card">
                <p class="muted">Loading food information...</p>
            </section>
        `;

        try {
            // Request data from three Nutrition API endpoints
            const [food, nutrientData, portionData] = await Promise.all([
                NutritionAPI.getFood(fdcId),
                NutritionAPI.getNutrients(fdcId),
                NutritionAPI.getPortions(fdcId)
            ]);

            // Select important nutrients for the overview
            const priorityNutrients = [
                1008, // Energy kcal
                1003, // Protein
                1004, // Total fat
                1005, // Carbohydrate
                1079, // Fiber
                1087, // Calcium
                1089, // Iron
                1092  // Potassium
            ];

            const selectedNutrients = nutrientData.nutrients.filter(
                nutrient => priorityNutrients.includes(nutrient.nutrient_id)
            );

            const nutrientCards = selectedNutrients.map(nutrient => `
                <article class="card" style="box-shadow:none;">
                    <p class="muted">${escapeHTML(nutrient.nutrient)}</p>
                    <h3>
                        ${nutrient.amount}
                        <small>${escapeHTML(nutrient.unit_name)}</small>
                    </h3>
                </article>
            `).join("");

            const portionOptions = portionData.portions.map(portion => `
                <option value="${portion.gram_weight}">
                    ${escapeHTML(portion.modifier || "Serving")}
                    (${portion.gram_weight} g)
                </option>
            `).join("");

            detailContainer.innerHTML = `
                <section class="card">
                    <div style="display:flex;justify-content:space-between;
                                align-items:center;gap:12px;flex-wrap:wrap;">

                        <div>
                            <div class="eyebrow">FOOD DETAILS</div>
                            <h2>${escapeHTML(food.description)}</h2>
                            <p class="muted">
                                ${escapeHTML(food.category || "Category unavailable")}
                            </p>
                        </div>

                        <button class="btn" id="close-food-detail">
                            Close
                        </button>
                    </div>

                    <hr style="border:0;border-top:1px solid var(--line);
                            margin:20px 0;">

                    <h3>Food Classification</h3>

                    <p class="muted">
                        Food context: ${escapeHTML(food.food_context || "Unknown")}
                    </p>

                    <p class="muted">
                        Food form: ${escapeHTML(food.food_form || "Unknown")}
                    </p>

                    <p class="muted">
                        Processing level:
                        ${escapeHTML(food.processing_level || "Unknown")}
                    </p>

                    <h3 style="margin-top:24px;">
                        Nutritional Information
                    </h3>

                    <p class="muted">
                        Nutritional values per 100 grams.
                    </p>

                    <div class="grid"
                        style="grid-template-columns:repeat(auto-fit,
                                minmax(150px,1fr));gap:12px;">
                        ${nutrientCards}
                    </div>

                    <h3 style="margin-top:24px;">
                        Serving Size
                    </h3>

                    <label for="food-portion-select">
                        Select serving size
                    </label>

                    <select id="food-portion-select"
                            style="width:100%;padding:12px;
                                border:1px solid var(--line);
                                border-radius:12px;margin-top:8px;">

                        ${portionOptions}
                    </select>

                    <p id="portion-weight-display"
                    class="muted"
                    style="margin-top:12px;">
                        Selected weight: ${portionData.portions[0]?.gram_weight || 0} g
                    </p>
                </section>
            `;

            document.getElementById("close-food-detail")
                .addEventListener("click", () => {
                    detailContainer.replaceChildren();
                });

            const portionSelect = document.getElementById(
                "food-portion-select"
            );

            portionSelect.addEventListener("change", () => {
                document.getElementById(
                    "portion-weight-display"
                ).textContent = `Selected weight: ${portionSelect.value} g`;
            });

            detailContainer.scrollIntoView({
                behavior: "smooth",
                block: "start"
            });

        } catch (error) {
            detailContainer.innerHTML = `
                <section class="card">
                    <p style="color:red;">
                        Unable to load food details:
                        ${escapeHTML(error.message)}
                    </p>
                </section>
            `;
        }
    }

    function escapeHTML(value) {
        return String(value).replace(/[&<>"']/g, character => ({
            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#039;"
        })[character]);
    }

});
