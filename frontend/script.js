document.getElementById("insuranceForm").addEventListener("submit", async function (e) {
    e.preventDefault();

    const formData = new FormData();
    formData.append("age", document.getElementById("age").value);
    formData.append("location", document.getElementById("location").value);
    formData.append("gender", document.getElementById("gender").value);
    formData.append("query", document.getElementById("query").value);
    formData.append("pdf", document.getElementById("pdf").files[0]);

    const results = document.getElementById("results");
    results.innerHTML = "⏳ Checking insurance coverage...";

    try {
        const res = await fetch("http://127.0.0.1:8000/check-insurance", {
            method: "POST",
            body: formData
        });

        const data = await res.json();
        console.log("Backend response:", data);

        if (data.error) {
            results.innerHTML = `<p class="result-no">❌ ${data.error}</p>`;
        } else {
            const formatted = data.answer
                .replace(/\*\*(.*?)\*\*/g, "<strong>$1</strong>")
                .replace(/\n/g, "<br>");

            results.innerHTML = `<div class="results-section">${formatted}</div>`;
        }
    } catch (err) {
        results.innerHTML = `<p class="result-no">❌ Request failed</p>`;
    }
});
