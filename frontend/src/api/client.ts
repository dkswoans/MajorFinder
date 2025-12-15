import type { MajorDetail, MajorSummary } from "../types/major";

const BASE_URL = "http://localhost:8000";

export async function searchMajors(params: {
  region?: string;
  field?: string;
  keyword?: string;
}): Promise<MajorSummary[]> {
  const cleanParams: Record<string, string> = {};
  Object.entries(params).forEach(([k, v]) => {
    if (v) cleanParams[k] = v;
  });
  const q = new URLSearchParams(cleanParams).toString();
  const res = await fetch(`${BASE_URL}/api/majors/search?${q}`);
  if (!res.ok) {
    throw new Error(`search failed: ${res.status}`);
  }
  return res.json();
}

export async function getMajorDetail(id: string): Promise<MajorDetail> {
  const res = await fetch(`${BASE_URL}/api/majors/${id}`);
  if (!res.ok) {
    throw new Error(`detail failed: ${res.status}`);
  }
  return res.json();
}

export interface ChatResponse {
  answer: string;
  suggested_majors: MajorSummary[];
}

export async function chat(question: string): Promise<ChatResponse> {
  const res = await fetch(`${BASE_URL}/api/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question }),
  });
  if (!res.ok) {
    throw new Error(`chat failed: ${res.status}`);
  }
  return res.json();
}
