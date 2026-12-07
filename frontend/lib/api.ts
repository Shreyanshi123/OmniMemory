const BASE_URL = (process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000/api").replace(/\/$/, "");

async function handleResponse(response: Response) {
  const contentType = response.headers.get("content-type") || "";
  const data = contentType.includes("application/json")
    ? await response.json()
    : { detail: await response.text() };

  if (!response.ok) {
    throw new Error(data.detail || "Something went wrong");
  }

  return data;
}

export async function exportMemories(token: string): Promise<Blob> {
  const response = await fetch(`${BASE_URL}/v1/memory/export`, {
    headers: { Authorization: `Bearer ${token}` },
  });

  if (!response.ok) {
    const contentType = response.headers.get("content-type") || "";
    const error = contentType.includes("application/json")
      ? await response.json()
      : { detail: "Could not export memories" };
    throw new Error(error.detail || "Could not export memories");
  }

  return response.blob();
}

export type CollectionSummary = {
  id: number;
  name: string;
  description: string | null;
  created_at: string | null;
  memory_count: number;
};

export async function getCollections(token: string): Promise<CollectionSummary[]> {
  const response = await fetch(`${BASE_URL}/v1/collections`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  return handleResponse(response);
}

export async function createCollection(
  name: string,
  description: string,
  token: string,
): Promise<CollectionSummary> {
  const response = await fetch(`${BASE_URL}/v1/collections`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${token}`,
    },
    body: JSON.stringify({ name, description: description || null }),
  });
  return handleResponse(response);
}

export async function getCollectionMemories(collectionId: number, token: string) {
  const response = await fetch(`${BASE_URL}/v1/collections/${collectionId}/memories`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  return handleResponse(response);
}

export async function addMemoryToCollection(collectionId: number, memoryId: number, token: string) {
  const response = await fetch(`${BASE_URL}/v1/collections/${collectionId}/memories/${memoryId}`, {
    method: "POST",
    headers: { Authorization: `Bearer ${token}` },
  });
  return handleResponse(response);
}

export async function removeMemoryFromCollection(collectionId: number, memoryId: number, token: string) {
  const response = await fetch(`${BASE_URL}/v1/collections/${collectionId}/memories/${memoryId}`, {
    method: "DELETE",
    headers: { Authorization: `Bearer ${token}` },
  });
  return handleResponse(response);
}

export async function deleteCollection(collectionId: number, token: string) {
  const response = await fetch(`${BASE_URL}/v1/collections/${collectionId}`, {
    method: "DELETE",
    headers: { Authorization: `Bearer ${token}` },
  });
  return handleResponse(response);
}
