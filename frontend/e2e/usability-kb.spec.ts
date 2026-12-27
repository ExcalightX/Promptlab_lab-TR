import { expect, test } from "@playwright/test";
import { createUser, expectNoWcagViolations, installMockApi } from "./helpers";

test.describe("Kullanılabilirlik gereksinimleri (KB-02, KB-05, KB-06)", () => {
  test("KB-02: yeni kullanıcı kayıttan ilk alıştırma gönderimine kadar akışı hızla tamamlar", async ({
    page,
  }) => {
    const state = await installMockApi(page);
    const startMs = Date.now();

    await page.goto("/");
    await page.getByRole("link", { name: "Kayıt ol" }).click();
    await expect(page).toHaveURL(/\/kayit$/);

    await page.getByLabel("Ad soyad").fill("Pilot Katılımcı");
    await page.getByLabel("E-posta").fill("pilot.k01@example.test");
    await page.getByLabel("Şifre").fill("PilotTestParola2026!");
    await page.getByLabel("Doğum yılı").fill("2003");
    await page.getByLabel("Yukarıdaki açık rıza metnini okudum ve kabul ediyorum.").check();
    await page.getByRole("button", { name: "Kayıt ol" }).click();

    await expect(page).toHaveURL(/\/giris$/);
    state.user = createUser("Öğrenci");
    await page.getByLabel("E-posta").fill("pilot.k01@example.test");
    await page.getByLabel("Şifre").fill("PilotTestParola2026!");
    await page.getByRole("button", { name: "Giriş yap" }).click();
    await expect(page).toHaveURL(/\/me$/);

    await page.getByRole("link", { name: "Modüller" }).click();
    await page.getByRole("link", { name: "Prompt Mühendisliğine Giriş" }).click();
    await page.getByRole("link", { name: "Promptun Dört Parçası" }).click();
    await page.getByRole("link", { name: /su tasarrufu duyurusu yazdıran prompt/i }).click();

    await page
      .getByLabel("Promptunuz")
      .fill("Ortaokul öğrencileri için su tasarrufu konusunda 3 maddelik duyuru yaz.");
    await page.getByRole("button", { name: "Gönder ve değerlendir" }).click();

    await expect(page.getByText(/Puan 85\/100/)).toBeVisible();
    const elapsedMs = Date.now() - startMs;
    expect(elapsedMs).toBeLessThan(30_000);
  });

  test("KB-05: bilinmeyen sayfa (404) ve geçersiz sıfırlama bağlantısı çözüm yolu sunar", async ({
    page,
  }) => {
    await installMockApi(page);

    await page.goto("/olmayan-sayfa");
    await expect(page.getByRole("heading", { level: 1, name: "Sayfa bulunamadı" })).toBeVisible();
    await expectNoWcagViolations(page, "Sayfa bulunamadı (404)");
    await page.getByRole("link", { name: "Ana sayfaya dön" }).click();
    await expect(page).toHaveURL(/\/$/);

    // Eksik jetonlu şifre sıfırlama sayfasında yeni bağlantı isteme seçeneği bulunmalı
    await page.goto("/sifre-sifirlama");
    await expect(
      page.getByRole("alert").filter({ hasText: "Sıfırlama bağlantısı geçersiz veya süresi dolmuş." }),
    ).toBeVisible();
    await page.getByRole("link", { name: "Yeni sıfırlama bağlantısı iste" }).click();
    await expect(page).toHaveURL(/\/sifre-sifirlama-istek$/);
  });

  test("KB-06: temel sayfalara ana menüden en fazla 2–3 tıklamayla ulaşılır", async ({ page }) => {
    await installMockApi(page, { user: createUser("Öğrenci") });
    await page.goto("/");

    // 1 tıklama: Kütüphane -> 2. tıklama: Prompt paylaş
    await page.getByRole("navigation", { name: "Ana menü" }).getByRole("link", { name: "Kütüphane" }).click();
    await expect(page).toHaveURL(/\/kutuphane$/);
    await page.getByRole("link", { name: "Prompt paylaş" }).click();
    await expect(page).toHaveURL(/\/kutuphane\/paylas$/);

    // 1 tıklama: Profilim -> 2. tıklama: Verilerim ve hesabım
    await page.getByRole("navigation", { name: "Ana menü" }).getByRole("link", { name: "Profilim" }).click();
    await expect(page).toHaveURL(/\/me$/);
    await page.getByRole("link", { name: "Verilerim ve hesabım" }).click();
    await expect(page).toHaveURL(/\/me\/veriler$/);

    // 1 tıklama: Panom -> 2. tıklama: doğrudan derse erişim
    await page.getByRole("navigation", { name: "Ana menü" }).getByRole("link", { name: "Panom" }).click();
    await expect(page).toHaveURL(/\/panom$/);
    await page.getByRole("link", { name: "Promptun Dört Parçası" }).click();
    await expect(page).toHaveURL(/\/dersler\/1$/);
  });
});
