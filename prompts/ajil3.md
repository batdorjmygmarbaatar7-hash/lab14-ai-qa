# Ажил 3 — Self-healing локатор

- AI: ChatGPT (GPT-5, Free), шинэ чат
- Огноо: 2026-12-18

## Prompt

```
Playwright тестэд '#loginBtn' локатор ашиглаж байсан. Хуудас шинэчлэгдээд
доорх DOM болсон тул локатор эвдэрсэн (TimeoutError: locator.click).
Эвдэрсэн #loginBtn локаторын оронд шинэ локатор санал болго, итгэлцлийн
үндэслэлээ тайлбарла (яагаад энэ элемент мөн бэ, хэр найдвартай вэ).

(demo-v2.html-ийн бүтэн DOM-ыг prompt-д хавсаргасан)
```

## AI-ийн хариултын гол хэсэг

```ts
const loginBtn = page.getByRole('button', { name: 'Нэвтрэх' });
await loginBtn.click();
```
Тулгасан элемент: `<button class="btn btn-primary" type="submit">Нэвтрэх</button>`

Эцсийн санал:
```ts
await page.getByRole('button', {
  name: 'Нэвтрэх',
  exact: true
}).click();
```

## Ажиглалт
AI CSS класс (`.btn-primary`) эсвэл бүтэц (`form button`) биш, товчны үүрэг + харагдах
нэрийг сонгосон — өөрөөр хэлбэл "эмчилсэн" локатор нь семантик локатортой ижил болсон
(ялгаа нь зөвхөн `exact: true`).
