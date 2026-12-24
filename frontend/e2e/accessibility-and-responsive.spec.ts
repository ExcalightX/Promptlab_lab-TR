import { expect, test } from "@playwright/test";
import { createUser, expectNoWcagViolations, installMockApi } from "./helpers";

const PUBLIC_ROUTES = [
  { path: "/", name: "Ana sayfa" },
  { path: "/kutuphane", name: "Prompt kütüphanesi" },
  { path: "/kutuphane/promptlar/1", name: "Kütüphane detayı" },
  { path: "/giris", name: "Giriş" },
  { path: "/kayit", name: "Kayıt" },
  { path: "/sifre-sifirlama-istek", name: "Şifre sıfırlama" },
] as const;

const AUTH_ROUTES = [
  { path: "/me", name: "Profilim" },
  { path: "/me/veriler", name: "Verilerim ve hesabım" },
  { path: "/moduller", name: "Modüller" },
  { path: "/moduller/1", name: "Modül detayı" },
  { path: "/dersler/1", name: "Ders detayı" },
  { path: "/alistirmalar/1", name: "Alıştırma" },
  { path: "/panom", name: "Öğrenci panosu" },
] as const;

test.describe("Erişilebilirlik (WCAG 2.1 AA), klavye ve duyarlılık (ER-01…ER-07)", () => {
  for (const route of PUBLIC_ROUTES) {
    test(`ER-01/ER-02: ${route.name} (${route.path}) gerçek tarayıcıda axe ihlali içermez`, async ({
      page,
    }) => {
      await installMockApi(page);
      await page.goto(route.path);
      await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
      await expectNoWcagViolations(page, route.name);
    });
  }

  for (const route of AUTH_ROUTES) {
    test(`ER-01/ER-02: ${route.name} (${route.path}) oturumlu gerçek tarayıcıda axe ihlali içermez`, async ({
      page,
    }) => {
      await installMockApi(page, { user: createUser("Öğrenci") });
      await page.goto(route.path);
      await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
      await expectNoWcagViolations(page, route.name);
    });
  }

  test("ER-03/ER-04: klavye ile 'İçeriğe geç', gezinme, odak görünürlüğü ve ARIA yer işaretleri", async ({
    page,
  }) => {
    await installMockApi(page);
    await page.goto("/");

    // Dil ve temel ARIA yer işaretleri (NVDA uyumu)
    await expect(page.locator("html")).toHaveAttribute("lang", "tr");
    await expect(page.getByRole("banner")).toBeVisible();
    await expect(page.getByRole("navigation", { name: "Ana menü" })).toBeVisible();
    await expect(page.getByRole("main")).toBeVisible();
    await expect(page.getByRole("contentinfo")).toBeVisible();

    // RouteAnnouncer sayfa değişiminde odağı ana h1 başlığına taşır ve canlı bölgede duyurur
    await expect(page.getByRole("heading", { level: 1, name: "promptlab_TR" })).toBeFocused();

    // "İçeriğe geç" bağlantısı odaklandığında görünür alana (y >= 0) gelir
    const skipLink = page.getByRole("link", { name: "İçeriğe geç" });
    await skipLink.focus();
    await expect(skipLink).toBeFocused();
    const box = await skipLink.boundingBox();
    expect(box).not.toBeNull();
    expect((box?.y ?? -1) >= 0).toBe(true);

    // Klavye Tab sırası ile üst menü bağlantılarına ulaşılabilmeli
    await page.keyboard.press("Tab");
    await expect(page.getByRole("link", { name: "Ana sayfa" })).toBeFocused();

    // Giriş formunda klavye odağı ve görünür odak durumu
    await page.goto("/giris");
    await expect(page.getByLabel("E-posta")).toBeVisible();
    await page.getByLabel("E-posta").focus();
    await expect(page.getByLabel("E-posta")).toBeFocused();
  });

  test("ER-06: yazı boyutu %200 büyütüldüğünde yatay taşma ve içerik kaybı olmaz", async ({
    page,
  }) => {
    await installMockApi(page);
    await page.setViewportSize({ width: 1280, height: 800 });

    for (const path of ["/", "/kayit", "/giris", "/kutuphane"]) {
      await page.goto(path);
      await page.evaluate(() => {
        document.documentElement.style.fontSize = "200%";
      });
      await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
      const overflow = await page.evaluate(
        () => document.documentElement.scrollWidth - document.documentElement.clientWidth,
      );
      expect(overflow, `${path} sayfasında %200 metin büyütmede yatay taşma oldu`).toBeLessThanOrEqual(
        2,
      );
    }
  });

  test("ER-07: 360 px mobil ve 1920 px masaüstü genişlikte düzen bozulmaz", async ({ page }) => {
    await installMockApi(page);

    // 360 px mobil görünüm ve mobil menü Escape davranışı
    await page.setViewportSize({ width: 360, height: 800 });
    for (const path of ["/", "/kayit", "/giris", "/kutuphane"]) {
      await page.goto(path);
      await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
      const overflow = await page.evaluate(
        () => document.documentElement.scrollWidth - document.documentElement.clientWidth,
      );
      expect(overflow, `${path} sayfasında 360 px genişlikte yatay taşma oldu`).toBeLessThanOrEqual(
        2,
      );
    }

    await page.goto("/");
    const menuButton = page.getByRole("button", { name: "Menüyü aç" });
    await expect(menuButton).toBeVisible();
    await menuButton.click();
    await expect(page.getByRole("button", { name: "Menüyü kapat" })).toBeVisible();
    await page.keyboard.press("Escape");
    await expect(page.getByRole("button", { name: "Menüyü aç" })).toBeVisible();

    // 1920 px geniş masaüstü görünümü
    await page.setViewportSize({ width: 1920, height: 1080 });
    await page.goto("/kutuphane");
    await expect(page.getByRole("heading", { level: 1, name: "Prompt kütüphanesi" })).toBeVisible();
    const wideOverflow = await page.evaluate(
      () => document.documentElement.scrollWidth - document.documentElement.clientWidth,
    );
    expect(wideOverflow).toBeLessThanOrEqual(2);
  });
});
