// Calls your Flask API and returns { ok, status, data }. It never throws, so one place handles every error.
async function api(method, url, body) {
  const options = { method, headers: {} };
  if (body !== undefined) {
    options.headers["Content-Type"] = "application/json";
    options.body = JSON.stringify(body);
  }
  try {
    const res = await fetch(url, options);
    const data = await res.json().catch(() => null);
    return { ok: res.ok, status: res.status, data };
  } catch (err) {
    return { ok: false, status: 0, data: { error: "Cannot reach the server. Is it running?" } };
  }
}

// Picks a readable message from an error reply such as {"error": "..."} or {"errors": {"name": "..."}}.
function errorText(data) {
  if (data && typeof data.error === "string") return data.error;
  if (data && data.errors && typeof data.errors === "object") return Object.values(data.errors).join(" ");
  return "Something went wrong. Please try again.";
}

// Profile Card Generator page (starter). Complete every TODO.
const form = document.getElementById("profile-form");
const fields = ["name", "bio", "image_url"];
const cardArea = document.getElementById("card-area");
const message = document.getElementById("message");
const bio = document.getElementById("bio");

bio.addEventListener("input", () => {
  document.getElementById("bio-count").textContent = `${bio.value.length} / 280`;
});

function clearErrors() {
  for (const f of fields) document.getElementById(`${f}-error`).textContent = "";
  message.textContent = "";
}

function showErrors(errors) {
  // errors looks like {"name": "Name is required.", "image_url": "..."}; "form" is for the whole form
  for (const [field, text] of Object.entries(errors || {})) {
    const target = document.getElementById(`${field}-error`) || message;
    target.textContent = text;
    target.className = "error";
  }
}

function buildCard(profile) {
  // Build the card with document.createElement and textContent (never innerHTML with user text):
  // <article class="card"> <img> <h2>name</h2> <p>bio</p> </article>
  const card = document.createElement("article");
  card.className = "card";

  const img = document.createElement("img");
  img.alt = profile.name; // text, not HTML
  if (typeof profile.image_url === "string" && profile.image_url.startsWith("https://")) {
    img.src = profile.image_url;
  }
  img.addEventListener("error", () => {
    // Placeholder if the image cannot load: a plain grey circle, no external request.
    img.src =
      "data:image/svg+xml;charset=UTF-8," +
      encodeURIComponent(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120">' +
          '<rect width="120" height="120" fill="#e3e3e6"/>' +
          '<text x="60" y="68" font-size="48" text-anchor="middle" fill="#6b6b70" font-family="system-ui">?</text>' +
          "</svg>"
      );
  });

  const name = document.createElement("h2");
  name.textContent = profile.name; // shown exactly as typed

  const bioEl = document.createElement("p");
  bioEl.textContent = profile.bio; // shown exactly as typed

  card.append(img, name, bioEl);
  return card;
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  clearErrors();
  const submitButton = document.getElementById("create");
  const body = Object.fromEntries(fields.map((f) => [f, document.getElementById(f).value]));

  submitButton.disabled = true;
  const result = await api("POST", "/profile", body);
  submitButton.disabled = false;

  if (result.ok) {
    cardArea.replaceChildren(buildCard(result.data));
    message.textContent = "Card created.";
    message.className = "";
  } else if (result.status === 400 && result.data && result.data.errors) {
    showErrors(result.data.errors);
  } else {
    message.textContent = errorText(result.data);
    message.className = "error";
  }
});
