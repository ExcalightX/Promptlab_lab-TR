import { expect, test } from "@playwright/test";
import { createUser, installMockApi } from "./helpers";

test.describe("Kimlik doğrulama ve KVKK kayıt akışı (E2E)", () => {
  test("kayıt formunda 18 yaş altı veli onayı açılır ve kayıt sonrası giriş ekranına geçilir", async ({
    page,
  }) => {
    await installMockApi(page);
    await page.goto("/kayit");

    await expect(page.getByRole("heading", { level: 1, name: "Kayıt" })).toBeVisible();
    await page.getByLabel("Ad soyad").fill("Sahte Yeni Öğrenci");
    await page.getByLabel("E-posta").fill("sahte.yeni@example.test");
    await page.getByLabel("Şifre").fill("GucluTestParola2026!");

    // 18 yaş altı doğum yılı girildiğinde veli onayı kutusu görünür olmalı
    const under18Year = String(new Date().getFullYear() - 15);
    await page.getByLabel("Doğum yılı").fill(under18Year);
    const guardianCheckbox = page.getByLabel("Veli veya vasimin onayını aldığımı beyan ederim.");
    await expect(guardianCheckbox).toBeVisible();
    await guardianCheckbox.check();

    // KVKK açık rıza kutusu başlangıçta işaretli olmamalı
    const kvkkCheckbox = page.getByLabel("Yukarıdaki açık rıza metnini okudum ve kabul ediyorum.");
    await expect(kvkkCheckbox).not.toBeChecked();
    await kvkkCheckbox.check();

    await page.getByRole("button", { name: "Kayıt ol" }).click();

    await expect(page).toHaveURL(/\/giris$/);
    await expect(page.getByText("Kayıt tamamlandı. Şimdi giriş yapabilirsiniz.")).toBeVisible();
  });

  test("hatalı girişte genel hata mesajı gösterilir; başarılı girişte profile yönlendirilir", async ({
    page,
  }) => {
    const state = await installMockApi(page, { forceInvalidLogin: true });
    await page.goto("/giris");

    await page.getByLabel("E-posta").fill("sahte.101@example.test");
    await page.getByLabel("Şifre").fill("YanlisParola123!");
    await page.getByRole("button", { name: "Giriş yap" }).click();

    await expect(page.getByRole("alert")).toContainText("E-posta veya şifre hatalı");

    state.forceInvalidLogin = false;
    state.user = createUser("Öğrenci");
    await page.getByLabel("Şifre").fill("DogruParola123!");
    await page.getByRole("button", { name: "Giriş yap" }).click();

    await expect(page).toHaveURL(/\/me$/);
    await expect(page.getByRole("heading", { level: 1, name: "Profilim" })).toBeVisible();
    await expect(page.getByText("Sahte Öğrenci")).toBeVisible();

    // Çıkış yapınca korumalı rota /giris sayfasına yönlendirmeli
    await page.getByRole("button", { name: "Çıkış" }).click();
    await page.goto("/moduller");
    await expect(page).toHaveURL(/\/giris$/);
  });

  test("şifre sıfırlama istek ve onay akışları erişilebilir biçimde tamamlanır", async ({
    page,
  }) => {
    await installMockApi(page);
    await page.goto("/sifre-sifirlama-istek");

    await expect(page.getByRole("heading", { level: 1, name: "Şifre sıfırlama" })).toBeVisible();
    await page.getByLabel("E-posta").fill("sahte.101@example.test");
    await page.getByRole("button", { name: "Sıfırlama bağlantısı iste" }).click();
    await expect(
      page.getByText("Eğer bu e-posta kayıtlıysa sıfırlama bağlantısı gönderildi."),
    ).toBeVisible();

    await page.goto("/sifre-sifirlama?jeton=sahte-tek-kullanimlik-jeton");
    await expect(page.getByRole("heading", { level: 1, name: "Yeni şifre belirle" })).toBeVisible();
    await page.getByLabel("Yeni şifre").fill("YeniGucluParola2026!");
    await page.getByRole("button", { name: "Şifreyi güncelle" }).click();
    await expect(page).toHaveURL(/\/giris$/);
  });
});
