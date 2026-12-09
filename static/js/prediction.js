const $ = id => document.getElementById(id);

function setOptions(selectId, values, defaultText = "Select") {
    const select = $(selectId);

    select.innerHTML = "";

    const defaultOption = document.createElement("option");
    defaultOption.value = "";
    defaultOption.textContent = defaultText;
    select.appendChild(defaultOption);

    values.forEach(value => {
        const option = document.createElement("option");
        option.value = value;
        option.textContent = value;
        select.appendChild(option);
    });
}


// -------------------------------------------------
// Category → Subcategory
// -------------------------------------------------

$("category").addEventListener("change", async () => {

    const category = $("category").value;

    setOptions("subcategory", [], "Select category first");
    setOptions("material", [], "Select");
    setOptions("color", [], "Select");
    setOptions("size", [], "Select");
    setOptions("season", [], "Select");
    setOptions("style", [], "Select");

    if (!category) {
        return;
    }

    $("subcategory").innerHTML =
        '<option value="">Loading...</option>';

    try {

        const response = await fetch(
            "/options?category=" + encodeURIComponent(category)
        );

        const data = await response.json();

        setOptions(
            "subcategory",
            data.subcategory,
            "Select"
        );

    } catch (error) {

        console.error(error);

        $("subcategory").innerHTML =
            '<option value="">Error loading</option>';
    }
});


// -------------------------------------------------
// Subcategory → Material / Color / Size / Season / Style
// -------------------------------------------------

$("subcategory").addEventListener("change", async () => {

    const category = $("category").value;
    const subcategory = $("subcategory").value;

    setOptions("material", [], "Select");
    setOptions("color", [], "Select");
    setOptions("size", [], "Select");
    setOptions("season", [], "Select");
    setOptions("style", [], "Select");

    if (!category || !subcategory) {
        return;
    }

    try {

        const response = await fetch(
            "/options?category=" +
            encodeURIComponent(category) +
            "&subcategory=" +
            encodeURIComponent(subcategory)
        );

        const data = await response.json();

        setOptions("material", data.material);
        setOptions("color", data.color);
        setOptions("size", data.size);
        setOptions("season", data.season);
        setOptions("style", data.style);

    } catch (error) {

        console.error(error);
    }
});


// -------------------------------------------------
// Material → Color
// -------------------------------------------------

$("material").addEventListener("change", async () => {

    const category = $("category").value;
    const subcategory = $("subcategory").value;
    const material = $("material").value;

    setOptions("color", [], "Select");

    if (!category || !subcategory || !material) {
        return;
    }

    try {

        const response = await fetch(
            "/options?category=" +
            encodeURIComponent(category) +
            "&subcategory=" +
            encodeURIComponent(subcategory) +
            "&material=" +
            encodeURIComponent(material)
        );

        const data = await response.json();

        setOptions("color", data.color);

    } catch (error) {

        console.error(error);
    }
});


// -------------------------------------------------
// Prediction
// -------------------------------------------------

$("predictionForm").addEventListener("submit", async e => {

    e.preventDefault();

    $("result").innerHTML =
        '<div class="loading">Running prediction...</div>';

    const ids = [
        "category",
        "subcategory",
        "material",
        "color",
        "size",
        "season",
        "style",
        "price_usd",
        "discount_percent",
        "rating",
        "review_count",
        "stock_quantity",
        "return_rate"
    ];

    const payload = Object.fromEntries(
        ids.map(id => [id, $(id).value])
    );

    try {

        const response = await fetch("/predict", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(payload)
        });

        const data = await response.json();

        $("result").innerHTML = data.success
            ? `
                <div class="result">
                    <small>ESTIMATED UNITS SOLD</small>
                    <strong>${data.prediction}</strong>
                    <span>units</span>
                    <a href="/history">
                        View prediction history →
                    </a>
                </div>
              `
            : `
                <div class="error">
                    ${data.error}
                </div>
              `;

    } catch (error) {

        $("result").innerHTML =
            `<div class="error">${error}</div>`;
    }
});