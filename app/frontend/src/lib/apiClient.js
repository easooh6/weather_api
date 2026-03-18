const API_BASE =
  process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000';

export class ApiClientError extends Error {
  constructor(message, status, payload) {
    super(message);
    this.name = 'ApiClientError';
    this.status = status;
    this.payload = payload;
  }
}

function toQuery(params) {
  const qs = new URLSearchParams();
  Object.entries(params).forEach(([key, value]) => {
    if (value !== undefined && value !== null && value !== '') {
      qs.set(key, String(value));
    }
  });
  return qs.toString();
}

export async function fetchWeather(params) {
  const query = toQuery(params);
  const url = `${API_BASE}/api/v1/weather${query ? `?${query}` : ''}`;
  const response = await fetch(url, {
    method: 'GET',
    headers: { 'Content-Type': 'application/json' }
  });

  if (!response.ok) {
    let message = 'Request failed';
    let payload = null;
    try {
      payload = await response.json();
      message = payload.message || payload.detail || message;
    } catch {

    }

    if (!payload?.message) {
      if (response.status === 400) message = 'Invalid request parameters';
      if (response.status === 404) message = 'Location or record not found';
      if (response.status === 409) message = 'Record already exists';
      if (response.status === 502) message = 'Weather provider is unavailable';
      if (response.status === 504) message = 'Weather provider timeout';
      if (response.status >= 500) message = 'Server error, try again later';
    }

    throw new ApiClientError(message, response.status, payload);
  }

  return response.json();
}
