import { expect, test } from "@playwright/test";
import { createUser, installMockApi } from "./helpers";

test.describe("Öğrenme akışı ve yapay zekâ değerlendirmesi (E2E)", () => {
  test("öğrenci modül filtreler, dersi açar, prompt gönderir ve itiraz eder", async ({ page }) => {
    await installMockApi(page, { user: createUser("Öğrenci") });
    await page.goto("/moduller");

    await expect(page.getByRole("heading", { level: 1, name: "Modüller" })).toBeVisible();
    await expect(page.getByRole("link", { name: "Prompt Mühendisliğine Giriş" })).toBeVisible();
    await expect(page.getByRole("link", { name: "Eleştirel Çıktı Değerlendirme" })).toBeVisible();

    // Seviye filtresi
    await page.getByLabel("Seviye").selectOption("baslangic");
    await expect(page.getByRole("link", { name: "Prompt Mühendisliğine Giriş" })).toBeVisible();
    await expect(page.getByRole("link", { name: "Eleştirel Çıktı Değerlendirme" })).toHaveCount(0);

    // Modül -> Ders
    await page.getByRole("link", { name: "Prompt Mühendisliğine Giriş" }).click();
    await expect(
      page.getByRole("heading", { level: 1, name: "Prompt Mühendisliğine Giriş" }),
    ).toBeVisible();

    await page.getByRole("link", { name: "Promptun Dört Parçası" }).click();
    await expect(
      page.getByRole("heading", { level: 1, name: "Promptun Dört Parçası" }),
    ).toBeVisible();

    // ER-05: Bilgi taşıyan görselde alternatif metin bulunmalı
    const diagram = page.getByRole("img", { name: /Promptun dört parçası diyagramı/i });
    await expect(diagram).toBeVisible();

    // Ders -> Alıştırma
    await page
      .getByRole("link", { name: /su tasarrufu duyurusu yazdıran prompt/i })
      .click();
    await expect(page.getByRole("heading", { level: 1, name: "Alıştırma" })).toBeVisible();
    await expect(page.getByText(/Kalan günlük hak: 5/)).toBeVisible();

    await page
      .getByLabel("Promptunuz")
      .fill("Ortaokul öğrencileri için su tasarrufu konusunda 3 maddelik duyuru yaz.");
    await page.getByRole("button", { name: "Gönder ve değerlendir" }).click();

    await expect(page.getByRole("heading", { level: 3, name: "Değerlendirme sonucu" })).toBeVisible();
    await expect(
      page.getByText("Puan 85/100. YZ tarafından üretildi ve hata içerebilir."),
    ).toBeVisible();
    await expect(page.getByText("Görev açık ve doğrudan ifade edilmiş.")).toBeVisible();
    await expect(page.getByText(/Kalan günlük hak: 4/)).toBeVisible();

    // İtiraz akışı
    await page.getByRole("button", { name: "İtiraz et" }).click();
    await expect(page.getByText("İtirazınız kaydedildi.")).toBeVisible();
  });

  test("hız sınırı (429) durumunda kullanıcıya Türkçe uyarı gösterilir", async ({ page }) => {
    await installMockApi(page, { user: createUser("Öğrenci"), forceRateLimit: true });
    await page.goto("/alistirmalar/1");

    await page.getByLabel("Promptunuz").fill("Test prompt metni.");
    await page.getByRole("button", { name: "Gönder ve değerlendir" }).click();

    await expect(
      page.getByRole("alert").filter({ hasText: "Deneme sınırına ulaştınız" }),
    ).toBeVisible();
  });
});
