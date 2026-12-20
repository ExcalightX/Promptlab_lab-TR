# Tasarım sistemi

Kaynak: `docs/faz4-frontend-spec.md`. Belirteçler `frontend/src/design/tokens.ts` ve `frontend/tailwind.config.ts` içindedir. Harici yazı tipi veya CDN kullanılmaz; yazı tipi sistem yığınıdır.

## Belirteçler

### Renk

| Ölçek | Kullanım | Örnek |
|---|---|---|
| `primary` | Marka, bağlantı, birincil düğme, odak | `primary-500` = `#3b2fb5`, düğme `primary-600` |
| `neutral` | Metin, kenarlık, zemin | gövde `neutral-900`, ikincil metin `neutral-700` |
| `success` | Başarı iletisi | `success-800` / `success-50` |
| `warning` | Uyarı iletisi | `warning-900` / `warning-50` |
| `danger` | Hata ve tehlike düğmesi | `danger-700` / `danger-800` |

Metin/arka plan çiftleri en az 4,5:1, büyük metin ve odak halkası en az 3:1 olacak şekilde seçildi. Oranlar `frontend/src/design/contrast.test.ts` ile denetlenir.

### Tipografi, boşluk, yarıçap, gölge

- Yazı tipi: `system-ui, -apple-system, "Segoe UI", Roboto, sans-serif`
- Boyutlar: `sm`, `base`, `lg`, `xl`, `2xl`, `3xl`
- Ek boşluk: `18` (4,5 rem), `22` (5,5 rem)
- Yarıçap: `sm`, `md`, `lg`
- Gölge: `sm`, `md`
- Odak: 3 px `primary-600` halka, 2 px boşluk
- `prefers-reduced-motion: reduce` animasyon ve geçişleri kısaltır

## Bileşenler

Hepsi `frontend/src/components/ui/` altındadır.

### Button

```tsx
<Button type="submit">Kayıt ol</Button>
<Button variant="secondary">Vazgeç</Button>
<Button variant="danger">Sil</Button>
<Button loading disabled>Kaydediliyor…</Button>
```

`variant`: `primary` | `secondary` | `danger`. `loading` düğmeyi kilitler ve `aria-busy` verir.

### Input

```tsx
<Input
  id="eposta"
  label="E-posta"
  hint="Kurumsal adresinizi yazın."
  error={fieldErrors.eposta}
  type="email"
/>
```

Etiket, ipucu ve hata `aria-describedby` / `aria-invalid` ile bağlanır.

### Checkbox

```tsx
<Checkbox
  id="kvkk-onayi"
  label="Yukarıdaki açık rıza metnini okudum ve kabul ediyorum."
  checked={kvkkOnayi}
/>
```

Rıza kutusu önceden işaretli gelmez.

### FormField

Etiket + ipucu + hata sarmalayıcıdır. `Input` bunu kullanır.

```tsx
<FormField id="alan" label="Alan adı" error="Alan zorunludur.">
  <input id="alan" aria-invalid="true" aria-describedby="alan-error" />
</FormField>
```

### Alert

```tsx
<Alert tone="error">E-posta veya şifre hatalı.</Alert>
<Alert tone="success">Kayıt tamamlandı. Şimdi giriş yapabilirsiniz.</Alert>
<Alert tone="info">Oturum kontrol ediliyor…</Alert>
```

Hata `role="alert"`, bilgi ve başarı `role="status"` kullanır.

### Modal

```tsx
<Modal open={open} title="Onay" onClose={() => setOpen(false)}>
  <p>İşleme devam edilsin mi?</p>
</Modal>
```

`role="dialog"`, `aria-modal`, `aria-labelledby`, odak tuzağı, `Esc` ile kapanma, kapanınca odağın tetikleyiciye dönmesi ve arka plan kaydırma kilidi vardır.

## Düzen

`Layout`: “İçeriğe geç”, `header` / `nav` / `main` / `footer`, mobilde `aria-expanded` menü düğmesi. Her sayfa tek `h1` ve `document.title` kullanır. Beklenmeyen hatalar `ErrorBoundary` ile Türkçe sade mesaja çevrilir; ağ ve 5xx mesajları `src/api/errors.ts` içindedir.
