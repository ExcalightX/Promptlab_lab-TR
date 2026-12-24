import { expect, test } from "@playwright/test";
import { createUser, installMockApi } from "./helpers";

test.describe("Prompt kütüphanesi ve moderasyon (E2E)", () => {
  test("misafir kütüphanede arama yapar, detayı açar ve promptu kopyalar", async ({ page }) => {
    await installMockApi(page);
    await page.goto("/kutuphane");

    await expect(page.getByRole("heading", { level: 1, name: "Prompt kütüphanesi" })).toBeVisible();
    await expect(page.getByRole("link", { name: "Su tasarrufu duyurusu" })).toBeVisible();

    await page.getByLabel("Prompt ara").fill("tasarruf");
    await page.getByRole("button", { name: "Ara" }).click();
    await expect(page.getByRole("link", { name: "Su tasarrufu duyurusu" })).toBeVisible();

    await page.getByRole("link", { name: "Su tasarrufu duyurusu" }).click();
    await expect(
      page.getByRole("heading", { level: 1, name: "Su tasarrufu duyurusu" }),
    ).toBeVisible();
    await expect(page.getByRole("button", { name: "Promptu kopyala" })).toBeVisible();
    await expect(page.getByText("Ortalama 4,5/5 (2 oy)")).toBeVisible();
  });

  test("oturumlu kullanıcı prompt paylaşır ve yönetici moderasyonda onaylar", async ({ page }) => {
    const state = await installMockApi(page, { user: createUser("Öğrenci") });
    await page.goto("/kutuphane/paylas");

    await page.getByLabel("Başlık").fill("Yeni kurgusal özetleme promptu");
    await page.getByLabel("Prompt").fill("Metni üç kısa maddeyle sade Türkçe özetle.");
    await page.getByLabel("Kategori").selectOption("2");
    await page.getByRole("button", { name: "İncelemeye gönder" }).click();

    await expect(page.getByText("Promptunuz inceleme sırasına alındı.")).toBeVisible();

    // Yönetici rolüyle moderasyon kuyruğunu aç ve onayla
    state.user = createUser("Yönetici");
    await page.goto("/kutuphane/moderasyon");
    await expect(page.getByText("Yeni kurgusal özetleme promptu")).toBeVisible();

    const saveButtons = page.getByRole("button", { name: "Kararı kaydet" });
    await expect(saveButtons.first()).toBeVisible();
    await saveButtons.first().click();
    await expect(page.getByText("Moderasyon kararı kaydedildi.")).toBeVisible();
  });
});
