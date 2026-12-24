import { expect, test } from "@playwright/test";
import { createUser, installMockApi } from "./helpers";

test.describe("Panolar ve KVKK hesap hakları (E2E)", () => {
  test("öğrenci panosu puan, ilerleme, rozet ve deneme geçmişini gösterir", async ({ page }) => {
    await installMockApi(page, { user: createUser("Öğrenci") });
    await page.goto("/panom");

    await expect(page.getByRole("heading", { level: 1, name: "Öğrenci panosu" })).toBeVisible();
    await expect(page.getByText("Toplam puan 85")).toBeVisible();
    await expect(page.getByText("İlk Adım")).toBeVisible();
    await expect(page.getByText(/85\/100/)).toBeVisible();
  });

  test("eğitmen panosu yalnızca anonim toplu istatistik gösterir", async ({ page }) => {
    await installMockApi(page, { user: createUser("Eğitmen") });
    await page.goto("/panom");

    await expect(page.getByRole("heading", { level: 1, name: "Eğitmen panosu" })).toBeVisible();
    await expect(page.getByText(/en az beş öğrencinin bulunduğu/i)).toBeVisible();
    await expect(page.getByText("81,5/100")).toBeVisible();
    await expect(page.getByText("12")).toBeVisible();
  });

  test("yönetici panosu günlük kullanım ve hesap yönetimini gösterir", async ({ page }) => {
    await installMockApi(page, { user: createUser("Yönetici") });
    await page.goto("/panom");

    await expect(page.getByRole("heading", { level: 1, name: "Yönetici panosu" })).toBeVisible();
    await expect(page.getByText("Sahte Öğrenci")).toBeVisible();
  });

  test("KVKK hakları: veri indirme, bilgi güncelleme ve 30 günlük hesap silme talebi", async ({
    page,
  }) => {
    await installMockApi(page, { user: createUser("Öğrenci") });
    await page.goto("/me/veriler");

    await expect(page.getByRole("heading", { level: 1, name: "Verilerim ve hesabım" })).toBeVisible();

    // JSON veri indirme
    await page.getByRole("button", { name: "JSON dosyasını indir" }).click();
    await expect(page.getByText("Veri indirme başlatıldı.")).toBeVisible();

    // Hesap bilgilerini düzelt
    await page.getByLabel("Ad soyad").fill("Sahte Güncel Öğrenci");
    await page.locator("#duzelt-sifre").fill("MevcutParola2026!");
    await page.getByRole("button", { name: "Bilgileri kaydet" }).click();
    await expect(page.getByText("Hesap bilgileriniz güncellendi.")).toBeVisible();

    // Hesap silme talebi (30 gün zamanlamalı)
    await page.locator("#sil-sifre").fill("MevcutParola2026!");
    await page.getByLabel("Hesabımın ve verilerimin silinmesini istiyorum.").check();
    await page.getByRole("button", { name: "Silme talebi gönder" }).click();

    await expect(page).toHaveURL(/\/$/);
    await expect(page.getByText(/Hesap silme talebiniz kaydedildi/)).toBeVisible();
  });
});
