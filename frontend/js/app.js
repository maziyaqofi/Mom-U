const searchForm = document.getElementById("unified-search-form");
const searchInput = document.getElementById("unified-query");
const searchButton = document.getElementById("search-button");
const searchHint = document.getElementById("search-hint");
const resultsSection = document.getElementById("search-results");
const resultsContainer = document.getElementById("results-container");
const modeButtons = Array.from(document.querySelectorAll(".mode-button"));
const serviceCards = Array.from(document.querySelectorAll("[data-select-mode]"));
const clearResultsButton = document.getElementById("clear-results");
const mobileMenuButton = document.getElementById("mobile-menu-button");
const mainNav = document.getElementById("main-nav");

let activeMode = "medication";
let activeVerificationToken = null;

function createElement(tag, className, text) {
    const element = document.createElement(tag);
    if (className) element.className = className;
    if (text !== undefined && text !== null) element.textContent = text;
    return element;
}

function setMode(mode, focusInput = false) {
    activeMode = mode;
    activeVerificationToken = null;

    modeButtons.forEach((button) => {
        const selected = button.dataset.mode === mode;
        button.classList.toggle("active", selected);
        button.setAttribute("aria-pressed", String(selected));
    });

    if (mode === "medication") {
        searchInput.placeholder = "Search a medication name...";
        searchHint.textContent = "Try: Paracetamol, Ibuprofen, or Loratadine";
        searchButton.innerHTML = 'Search <span aria-hidden="true">→</span>';
    } else {
        searchInput.placeholder = "Search pregnancy topics, e.g. nutrition or trimester...";
        searchHint.textContent = "Try: pregnancy nutrition, first trimester, or morning sickness";
        searchButton.innerHTML = 'Explore <span aria-hidden="true">→</span>';
    }

    if (focusInput) {
        document.querySelector(".search-area").scrollIntoView({ behavior: "smooth", block: "center" });
        searchInput.focus({ preventScroll: true });
    }
}

function showMessage(message, type = "info") {
    resultsContainer.replaceChildren();
    resultsContainer.appendChild(createElement("div", `result-message ${type}`, message));
    resultsSection.hidden = false;
}

function setLoading(isLoading, label = "Searching") {
    searchButton.disabled = isLoading;
    searchButton.innerHTML = isLoading
        ? `${label}<span class="loading-dot" aria-hidden="true">…</span>`
        : (activeMode === "medication" ? 'Search <span aria-hidden="true">→</span>' : 'Explore <span aria-hidden="true">→</span>');
}

function makeResultsHeading(title, description) {
    const heading = createElement("h2", "results-heading", title);
    const copy = createElement("p", "results-description", description);
    resultsContainer.append(heading, copy);
}

function renderCandidates(data) {
    resultsContainer.replaceChildren();
    makeResultsHeading(
        "Review medication matches",
        "Choose the document record you want to retrieve. Please check the medication name before continuing."
    );

    const candidates = data.verification?.candidates || [];
    if (!candidates.length) {
        showMessage("No matching medication candidates were found. Check the medication name and try again.", "warning");
        return;
    }

    const form = createElement("form", "candidate-form");
    form.id = "candidate-selection-form";

    candidates.forEach((candidate, index) => {
        const card = createElement("article", "candidate-card");
        card.append(
            createElement("h3", "candidate-name", candidate.name || "Unnamed medication"),
            createElement("p", "candidate-match", `Match type: ${candidate.match_type || "Not specified"}${candidate.similarity !== undefined ? ` · Similarity: ${candidate.similarity}%` : ""}`)
        );

        (candidate.document_ids || []).forEach((documentId) => {
            const label = createElement("label", "candidate-option");
            const checkbox = createElement("input");
            checkbox.type = "checkbox";
            checkbox.name = "selected-document";
            checkbox.value = documentId;
            checkbox.dataset.candidateIndex = index;
            label.append(checkbox, createElement("span", "", `Document ID: ${documentId}`));
            card.appendChild(label);
        });

        form.appendChild(card);
    });

    const confirm = createElement("button", "confirm-button", "Confirm selected records");
    confirm.type = "submit";
    form.appendChild(confirm);
    form.addEventListener("submit", handleConfirmation);
    resultsContainer.appendChild(form);
    resultsSection.hidden = false;
}

async function handleMedicationSearch(query) {
    activeVerificationToken = null;
    setLoading(true, "Verifying");
    showMessage("Checking medication matches…", "info");

    try {
        const data = await MedicationAPI.verify(query);
        activeVerificationToken = data.verification_token || null;

        if (!activeVerificationToken) {
            showMessage("A verification session could not be created. Please try again.", "warning");
            return;
        }
        renderCandidates(data);
    } catch (error) {
        showMessage(error.message, "error");
    } finally {
        setLoading(false);
    }
}

async function handlePregnancySearch(query) {
    setLoading(true, "Searching");
    showMessage("Searching pregnancy information…", "info");

    try {
        const data = await PregnancyAPI.search(query, "hybrid", 5);
        renderPregnancyResults(data);
    } catch (error) {
        showMessage(error.message, "error");
    } finally {
        setLoading(false);
    }
}

async function handleSearch(event) {
    event.preventDefault();
    const query = searchInput.value.trim();

    if (!query) {
        showMessage(activeMode === "medication" ? "Enter a medication name to search." : "Enter a pregnancy topic to explore.", "warning");
        searchInput.focus();
        return;
    }

    if (activeMode === "medication") {
        await handleMedicationSearch(query);
    } else {
        await handlePregnancySearch(query);
    }
}

async function handleConfirmation(event) {
    event.preventDefault();

    if (!activeVerificationToken) {
        showMessage("Your verification session is unavailable. Please search again.", "error");
        return;
    }

    const selectedIds = Array.from(
        event.currentTarget.querySelectorAll('input[name="selected-document"]:checked')
    ).map((checkbox) => checkbox.value);

    if (!selectedIds.length) {
        showMessage("Select at least one medication document before confirming.", "warning");
        return;
    }

    const button = event.currentTarget.querySelector('button[type="submit"]');
    button.disabled = true;
    button.textContent = "Retrieving information…";

    try {
        const data = await MedicationAPI.confirm(activeVerificationToken, selectedIds);
        activeVerificationToken = null;
        renderMedicationRecords(data.records || []);
    } catch (error) {
        button.disabled = false;
        button.textContent = "Confirm selected records";
        showMessage(error.message, "error");
    }
}

function renderMedicationRecords(records) {
    resultsContainer.replaceChildren();

    if (!records.length) {
        showMessage("No medication information was returned for the selected documents.", "warning");
        return;
    }

    makeResultsHeading("Medication information", `${records.length} record(s) retrieved. Review the source and details below.`);

    records.forEach((record) => {
        const card = createElement("article", "medication-card");
        const top = createElement("div", "medication-card-top");
        top.append(
            createElement("div", "record-label", "MEDICATION RECORD"),
            createElement("span", "record-id", record.document_id || "ID unavailable")
        );

        const name = createElement("h3", "medication-name", record.medication_name || "Unknown medication");
        const category = createElement("div", "medication-category");
        category.append(
            createElement("span", "field-label", "Pregnancy category"),
            createElement("strong", "category-value", record.pregnancy_category || "Not specified")
        );

        const safety = createElement("section", "detail-block");
        safety.appendChild(createElement("h4", "", "Safety statement"));
        safety.appendChild(createElement(
            "p",
            record.safety_statement_available && record.safety_statement ? "safety-statement" : "safety-unavailable",
            record.safety_statement_available && record.safety_statement
                ? record.safety_statement
                : "No safety statement is available in this record. This does not mean the medication is safe during pregnancy."
        ));

        const classification = [
            record.classification_1,
            record.classification_2,
            record.classification_3,
        ].filter(Boolean);

        const classBlock = createElement("section", "detail-block");
        classBlock.append(
            createElement("h4", "", "Medication classification"),
            createElement("p", "classification-value", classification.length ? classification.join(" / ") : "Not specified")
        );

        card.append(top, name, category, safety, classBlock,
            createElement("p", "medication-source", `Source: ${record.source || "Not specified"}`));
        resultsContainer.appendChild(card);
    });

    resultsContainer.appendChild(createElement(
        "p",
        "medical-disclaimer",
        "MOM-U provides retrieved information for educational purposes. This is not a diagnosis, prescription, or individualized medical recommendation. Pregnancy category and available safety statements should not be interpreted as a guarantee of safety. Always consult a qualified healthcare professional."
    ));
    resultsSection.hidden = false;
}

function renderPregnancyResults(data) {
    resultsContainer.replaceChildren();
    const results = data.results || [];
    makeResultsHeading(
        "Pregnancy information",
        `${data.total ?? results.length} result(s) for “${data.query || ""}”. Select a result to read its available content.`
    );

    if (!results.length) {
        showMessage("No pregnancy information was found. Try a broader keyword such as nutrition, trimester, or pregnancy care.", "warning");
        return;
    }

    const list = createElement("div", "pregnancy-results-list");
    results.forEach((item) => {
        const card = createElement("article", "pregnancy-result-card");
        const meta = createElement("div", "pregnancy-result-meta");
        meta.append(
            createElement("span", "result-category", item.category || "Pregnancy"),
            createElement("span", "result-source", item.source || "Source not specified")
        );
        const title = createElement("h3", "pregnancy-result-title", item.title || "Untitled document");
        const summary = createElement("p", "pregnancy-result-summary", item.snippet || item.content_preview || "Open this document to view the available information.");
        const action = createElement("button", "result-open-button", "Read information →");
        action.type = "button";
        action.addEventListener("click", () => loadPregnancyDocument(item.document_id, action));
        card.append(meta, title, summary, action);
        list.appendChild(card);
    });
    resultsContainer.appendChild(list);
    resultsSection.hidden = false;
}

async function loadPregnancyDocument(documentId, button) {
    if (!documentId) {
        showMessage("This result does not include a document ID.", "warning");
        return;
    }

    button.disabled = true;
    button.textContent = "Loading…";

    try {
        const doc = await PregnancyAPI.getDocument(documentId);
        const detail = createElement("article", "pregnancy-document");
        const back = createElement("button", "text-button back-to-results", "← Back to results");
        back.type = "button";
        back.addEventListener("click", () => {
            // Re-run the last query to restore the result list.
            handlePregnancySearch(searchInput.value.trim());
        });

        detail.append(
            back,
            createElement("p", "record-label", `${doc.category || "PREGNANCY"} · ${doc.source || "SOURCE NOT SPECIFIED"}`),
            createElement("h3", "document-title", doc.title || "Pregnancy information"),
            createElement("a", "document-source-link", "View original source ↗")
        );
        const link = detail.querySelector(".document-source-link");
        if (doc.url) {
            link.href = doc.url;
            link.target = "_blank";
            link.rel = "noopener noreferrer";
        } else {
            link.remove();
        }

        const content = createElement("div", "document-content", doc.content || "No article text is available for this document.");
        detail.append(content);
        resultsContainer.replaceChildren(detail);
        resultsSection.hidden = false;
    } catch (error) {
        button.disabled = false;
        button.textContent = "Read information →";
        showMessage(error.message, "error");
    }
}

modeButtons.forEach((button) => button.addEventListener("click", () => setMode(button.dataset.mode)));
serviceCards.forEach((card) => card.addEventListener("click", () => setMode(card.dataset.selectMode, true)));
searchForm.addEventListener("submit", handleSearch);

clearResultsButton.addEventListener("click", () => {
    resultsContainer.replaceChildren();
    resultsSection.hidden = true;
    searchInput.focus();
});

mobileMenuButton.addEventListener("click", () => {
    const expanded = mobileMenuButton.getAttribute("aria-expanded") === "true";
    mobileMenuButton.setAttribute("aria-expanded", String(!expanded));
    mainNav.classList.toggle("open", !expanded);
});

mainNav.querySelectorAll("a").forEach((link) => {
    link.addEventListener("click", () => {
        mainNav.classList.remove("open");
        mobileMenuButton.setAttribute("aria-expanded", "false");
    });
});
