import type { ApiResponse, CreateReportRequest, Report } from '@/types';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let response: Response;
  try {
    response = await fetch(`${API_URL}/api/v1${path}`, init);
  } catch {
    throw new Error('Cannot reach the server. Check your connection and try again.');
  }
  const body = await response.json().catch(() => null);
  if (!response.ok) {
    // FastAPI sends a string in `detail`, or a list of field errors for a 422
    const detail = body?.detail;
    throw new Error(
      typeof detail === 'string' ? detail : detail?.[0]?.msg ?? 'Something went wrong. Please try again.'
    );
  }
  return (body as ApiResponse<T>).data;
}

export function createReport(data: CreateReportRequest) {
  return request<{ report_id: string; status: string }>('/report/create', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  });
}

export function uploadPhotos(photos: File[]) {
  const form = new FormData();
  photos.forEach((photo) => form.append('files', photo));
  return request<{ photo_urls: string[] }>('/upload/photos', { method: 'POST', body: form });
}

/** The read-only copy behind a share link. It never includes the buyer's message to the seller. */
export function getSharedReport(token: string) {
  return request<Report>(`/report/share/${encodeURIComponent(token)}`);
}

export function getReport(reportId: string) {
  return request<Report>(`/report/${encodeURIComponent(reportId)}`);
}
