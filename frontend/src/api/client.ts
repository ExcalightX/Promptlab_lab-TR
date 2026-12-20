import { ApiError, GENERIC_ERROR, NETWORK_ERROR, messageForStatus } from "./errors";
import { clearAccessToken, getAccessToken, setAccessToken } from "./tokenStore";
import type { TokenResponse } from "./types";

type RequestOptions = {
  method?: string;
  body?: unknown;
  auth?: boolean;
  skipRefresh?: boolean;
  fallbackError?: string;
};

function apiBaseUrl(): string {
  const base = import.meta.env.VITE_API_URL;
  if (!base) {
    throw new ApiError(0, GENERIC_ERROR);
  }
  return base.replace(/\/$/, "");
}

async function readBody(response: Response): Promise<unknown> {
  const text = await response.text();
  if (!text) {
    return null;
  }
  try {
    return JSON.parse(text) as unknown;
  } catch {
    return null;
  }
}

let refreshInFlight: Promise<boolean> | null = null;

async function performRefresh(): Promise<boolean> {
  try {
    const response = await fetch(`${apiBaseUrl()}/auth/refresh`, {
      method: "POST",
      credentials: "include",
    });
    if (!response.ok) {
      clearAccessToken();
      return false;
    }
    const body = (await readBody(response)) as TokenResponse | null;
    if (!body || typeof body.access_token !== "string" || !body.access_token) {
      clearAccessToken();
      return false;
    }
    setAccessToken(body.access_token);
    return true;
  } catch {
    clearAccessToken();
    return false;
  }
}

export function refreshSession(): Promise<boolean> {
  if (!refreshInFlight) {
    refreshInFlight = performRefresh().finally(() => {
      refreshInFlight = null;
    });
  }
  return refreshInFlight;
}

export async function apiRequest<T>(path: string, options: RequestOptions = {}): Promise<T> {
  const {
    method = "GET",
    body,
    auth = false,
    skipRefresh = false,
    fallbackError = GENERIC_ERROR,
  } = options;

  const headers = new Headers();
  if (body !== undefined) {
    headers.set("Content-Type", "application/json");
  }
  const token = getAccessToken();
  if (auth && token) {
    headers.set("Authorization", `Bearer ${token}`);
  }

  let response: Response;
  try {
    response = await fetch(`${apiBaseUrl()}${path}`, {
      method,
      headers,
      credentials: "include",
      body: body === undefined ? undefined : JSON.stringify(body),
    });
  } catch {
    throw new ApiError(0, NETWORK_ERROR);
  }

  if (response.status === 401 && auth && !skipRefresh) {
    const refreshed = await refreshSession();
    if (refreshed) {
      return apiRequest<T>(path, { ...options, skipRefresh: true });
    }
    throw new ApiError(401, fallbackError);
  }

  if (response.status === 204) {
    return undefined as T;
  }

  const payload = await readBody(response);
  if (!response.ok) {
    throw new ApiError(response.status, messageForStatus(response.status, fallbackError));
  }

  return payload as T;
}
