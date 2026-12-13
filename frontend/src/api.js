const API_BASE = import.meta.env.VITE_API_URL || "http://localhost:8000";

async function handleResponse(response) {
  if (!response.ok) {
    const text = await response.text().catch(() => "");
    throw new Error(`${response.status} ${response.statusText}: ${text}`);
  }
  return response.json();
}

export async function uploadDocument(file) {
  const url = API_BASE + "/upload";

  const formData = new FormData();
  formData.append("file", file);

  const response = await fetch(url, {
    method: "POST",
    body: formData,
  });
  return handleResponse(response);
}

export async function askQuestion(question) {
  const url = `${API_BASE}/ask?question=${encodeURIComponent(question)}`;
  const response = await fetch(url, { method: "POST" });
  return handleResponse(response);
}

export async function getStatus() {
  const response = await fetch(`${API_BASE}/`);
  return handleResponse(response);
}
