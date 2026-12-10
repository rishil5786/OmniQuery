import type { SourceSnippet } from "../types";

async function requestJson<T>(url: string, options: RequestInit): Promise<T> {
  const response = await fetch(url, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });

  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(data.detail || `Request failed (${response.status})`);
  }
  return data as T;
}

export function validateKey(apiKey: string): Promise<{ valid: boolean }> {
  return requestJson("/api/validate-key", {
    method: "POST",
    body: JSON.stringify({ api_key: apiKey }),
  });
}

export function ingestUrl(
  url: string,
  apiKey: string,
  sessionId: string | null,
): Promise<{
  session_id: string;
  url: string;
  title: string;
  chunks_added: number;
  total_chunks: number;
}> {
  return requestJson("/api/ingest", {
    method: "POST",
    body: JSON.stringify({
      url,
      api_key: apiKey,
      session_id: sessionId,
    }),
  });
}

export async function uploadDocument(
  file: File,
  apiKey: string,
  sessionId: string | null,
): Promise<{
  session_id: string;
  url: string;
  title: string;
  chunks_added: number;
  total_chunks: number;
}> {
  const form = new FormData();
  form.append("file", file);
  form.append("api_key", apiKey);
  if (sessionId) {
    form.append("session_id", sessionId);
  }

  const response = await fetch("/api/upload", {
    method: "POST",
    body: form,
  });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(data.detail || `Upload failed (${response.status})`);
  }
  return data;
}

export function askQuestion(
  sessionId: string,
  question: string,
  apiKey: string,
): Promise<{ answer: string; sources: SourceSnippet[] }> {
  return requestJson("/api/ask", {
    method: "POST",
    body: JSON.stringify({
      session_id: sessionId,
      question,
      api_key: apiKey,
    }),
  });
}

export function clearSession(sessionId: string): Promise<{ cleared: boolean }> {
  return requestJson(`/api/clear?session_id=${encodeURIComponent(sessionId)}`, {
    method: "DELETE",
  });
}
