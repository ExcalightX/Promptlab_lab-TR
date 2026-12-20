import { apiRequest, refreshSession } from "./client";
import {
  ApiError,
  GENERIC_ERROR,
  LOGIN_FAILED,
  REGISTER_FAILED,
  RESET_ACCEPTED,
  RESET_INVALID,
  SERVER_ERROR,
  SESSION_REQUIRED,
} from "./errors";
import { clearAccessToken, setAccessToken } from "./tokenStore";
import type {
  LoginPayload,
  MessageResponse,
  RegisterPayload,
  TokenResponse,
  UserPublic,
} from "./types";

export async function registerUser(payload: RegisterPayload): Promise<UserPublic> {
  return apiRequest<UserPublic>("/auth/register", {
    method: "POST",
    body: payload,
    fallbackError: REGISTER_FAILED,
  });
}

export async function loginUser(payload: LoginPayload): Promise<void> {
  const body = await apiRequest<TokenResponse>("/auth/login", {
    method: "POST",
    body: payload,
    fallbackError: LOGIN_FAILED,
  });
  if (!body?.access_token) {
    throw new ApiError(500, SERVER_ERROR);
  }
  setAccessToken(body.access_token);
}

export async function logoutUser(): Promise<void> {
  try {
    await apiRequest<void>("/auth/logout", {
      method: "POST",
      fallbackError: GENERIC_ERROR,
    });
  } finally {
    clearAccessToken();
  }
}

export async function requestPasswordReset(eposta: string): Promise<string> {
  const body = await apiRequest<MessageResponse>("/auth/sifre-sifirlama/istek", {
    method: "POST",
    body: { eposta },
    fallbackError: GENERIC_ERROR,
  });
  return body?.detail || RESET_ACCEPTED;
}

export async function confirmPasswordReset(jeton: string, yeniSifre: string): Promise<void> {
  await apiRequest<MessageResponse>("/auth/sifre-sifirlama/onay", {
    method: "POST",
    body: { jeton, yeni_sifre: yeniSifre },
    fallbackError: RESET_INVALID,
  });
}

export async function fetchCurrentUser(): Promise<UserPublic> {
  return apiRequest<UserPublic>("/me", {
    auth: true,
    fallbackError: SESSION_REQUIRED,
  });
}

export async function restoreSession(): Promise<UserPublic | null> {
  const refreshed = await refreshSession();
  if (!refreshed) {
    return null;
  }
  try {
    return await fetchCurrentUser();
  } catch {
    clearAccessToken();
    return null;
  }
}
