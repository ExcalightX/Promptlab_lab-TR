import { apiRequest, refreshSession } from "./client";
import { clearAccessToken, getAccessToken, setAccessToken } from "./tokenStore";
import { jsonResponse } from "../test-utils";

describe("API istemcisi", () => {
  beforeEach(() => {
    vi.stubGlobal("fetch", vi.fn());
    clearAccessToken();
    localStorage.clear();
    sessionStorage.clear();
  });

  afterEach(() => {
    vi.unstubAllGlobals();
    vi.restoreAllMocks();
    clearAccessToken();
  });

  it("isteklerde credentials include kullanır ve belirteci depoya yazmaz", async () => {
    setAccessToken("bellek-jetonu");
    vi.mocked(fetch).mockResolvedValue(jsonResponse({ kullanici_id: 1 }));

    await apiRequest("/me", { auth: true });

    expect(fetch).toHaveBeenCalledWith(
      "http://localhost:8000/api/v1/me",
      expect.objectContaining({ credentials: "include" }),
    );
    expect(localStorage.length).toBe(0);
    expect(sessionStorage.length).toBe(0);
    expect(getAccessToken()).toBe("bellek-jetonu");
  });

  it("401 alınca yenilemeyi bir kez dener", async () => {
    setAccessToken("eski-jeton");
    vi.mocked(fetch)
      .mockResolvedValueOnce(jsonResponse({ detail: "Oturum gerekli." }, 401))
      .mockResolvedValueOnce(jsonResponse({ access_token: "yeni-jeton", token_type: "bearer" }))
      .mockResolvedValueOnce(jsonResponse({ kullanici_id: 1, ad_soyad: "Sahte Öğrenci" }));

    const body = await apiRequest<{ kullanici_id: number }>("/me", { auth: true });

    expect(body.kullanici_id).toBe(1);
    expect(getAccessToken()).toBe("yeni-jeton");
    expect(fetch).toHaveBeenCalledTimes(3);
    expect(String(vi.mocked(fetch).mock.calls[1]?.[0])).toContain("/auth/refresh");
  });

  it("yenileme başarısızsa ikinci kez denemez", async () => {
    setAccessToken("eski-jeton");
    vi.mocked(fetch)
      .mockResolvedValueOnce(jsonResponse({ detail: "Oturum gerekli." }, 401))
      .mockResolvedValueOnce(jsonResponse({ detail: "Oturum yenilenemedi." }, 401));

    await expect(apiRequest("/me", { auth: true })).rejects.toMatchObject({ status: 401 });
    expect(fetch).toHaveBeenCalledTimes(2);
    expect(getAccessToken()).toBeNull();
  });

  it("yenileme isteğini credentials include ile gönderir", async () => {
    vi.mocked(fetch).mockResolvedValue(
      jsonResponse({ access_token: "yeni-jeton", token_type: "bearer" }),
    );

    await refreshSession();

    expect(fetch).toHaveBeenCalledWith(
      "http://localhost:8000/api/v1/auth/refresh",
      expect.objectContaining({ method: "POST", credentials: "include" }),
    );
  });
});
