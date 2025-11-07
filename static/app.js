document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("agent-form");
  const markdown = document.getElementById("markdown");
  const jsonOutput = document.getElementById("json");
  const errorBox = document.getElementById("error");

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    errorBox.textContent = "";
    markdown.textContent = "Generating...";
    jsonOutput.textContent = "";

    const payload = {
      draft: form.draft.value,
      tags: form.tags.value
        .split(",")
        .map((tag) => tag.trim())
        .filter(Boolean),
      difficulty: form.difficulty.value || undefined,
      notes: form.notes.value || undefined,
      tone: form.tone.value,
      model: form.model.value || undefined,
      apiBase: form.apiBase.value || undefined,
      apiKey: form.apiKey.value || undefined,
      useMock: document.getElementById("useMock").checked,
    };

    try {
      const response = await fetch("/api/generate", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(payload),
      });

      if (!response.ok) {
        const body = await response.json();
        throw new Error(body.error || "Failed to generate problem package.");
      }

      const body = await response.json();
      markdown.textContent = body.markdown;
      jsonOutput.textContent = JSON.stringify(body.json, null, 2);
    } catch (err) {
      markdown.textContent = "";
      jsonOutput.textContent = "";
      errorBox.textContent = err.message;
    }
  });
});
