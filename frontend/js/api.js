const API_BASE_URL = "";

async function requestJson(url, options = {}) {
    let response;

    try {
        response = await fetch(`${API_BASE_URL}${url}`, options);
    } catch (error) {
        throw new Error("Unable to connect to the MOM-U server. Please check that the server is running.");
    }

    const data = await response.json().catch(() => null);

    if (!response.ok) {
        const message = typeof data?.detail === "string"
            ? data.detail
            : `Request failed with status ${response.status}.`;
        throw new Error(message);
    }

    return data;
}

function postJson(endpoint, payload) {
    return requestJson(endpoint, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
    });
}

const MedicationAPI = {
    resolve(query) {
        return postJson("/api/medications/resolve", { query });
    },
    verify(query) {
        return postJson("/api/medications/verify", { query });
    },
    confirm(verificationToken, selectedDocumentIds) {
        return postJson("/api/medications/confirm", {
            verification_token: verificationToken,
            selected_document_ids: selectedDocumentIds,
        });
    },
};

const PregnancyAPI = {
    search(query, mode = "hybrid", topK = 5) {
        const params = new URLSearchParams({
            q: query,
            mode,
            top_k: String(topK),
        });
        return requestJson(`/api/pregnancy/search?${params.toString()}`);
    },
    getDocument(documentId) {
        return requestJson(`/api/pregnancy/documents/${encodeURIComponent(documentId)}`);
    },
};

window.MedicationAPI = MedicationAPI;
window.PregnancyAPI = PregnancyAPI;

window.ConsultationAPI = {
    list() {
        return requestJson("/api/consultations");
    },

    search(query, topK = 5, section = "") {
        const params = new URLSearchParams({
            q: query,
            top_k: String(topK),
        });

        if (section) {
            params.set("section", section);
        }

        return requestJson(`/api/consultations/search?${params.toString()}`);
    },

    getDetail(transcriptId) {
        return requestJson(
            `/api/consultations/${encodeURIComponent(transcriptId)}`
        );
    },

    parseSOAP(rawTranscript) {
        return postJson("/api/consultations/parse-soap", {
            raw_transcript: rawTranscript,
        });
    },
};

const ProfileAPI = {
    get() {
        return requestJson("/api/profile");
    },

    save(profile) {
        return requestJson("/api/profile", {
            method: "PUT",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify(profile),
        });
    },
};

window.ProfileAPI = ProfileAPI;


const NutritionAPI = {
    searchFoods(query = "", limit = 20, offset = 0) {
        const params = new URLSearchParams({
            q: query,
            limit: String(limit),
            offset: String(offset),
        });

        return requestJson(`/api/nutrition/foods?${params.toString()}`);
    },

    getFood(fdcId) {
        return requestJson(
            `/api/nutrition/foods/${encodeURIComponent(fdcId)}`
        );
    },

    getNutrients(fdcId) {
        return requestJson(
            `/api/nutrition/foods/${encodeURIComponent(fdcId)}/nutrients`
        );
    },

    getPortions(fdcId) {
        return requestJson(
            `/api/nutrition/foods/${encodeURIComponent(fdcId)}/portions`
        );
    },
};

window.NutritionAPI = NutritionAPI;