// Wyciąganie przepisu z kodu strony: najpierw schema.org/Recipe (JSON-LD), potem treść strony.
function txt(v: unknown): string {
  if (v == null) return "";
  if (typeof v === "string") return v;
  if (Array.isArray(v)) return v.map(txt).filter(Boolean).join("\n");
  if (typeof v === "object") {
    const o = v as Record<string, unknown>;
    if (o.itemListElement) return txt(o.itemListElement);
    return txt(o.text ?? o.name ?? "");
  }
  return String(v);
}
function img(v: unknown): string {
  if (!v) return "";
  if (typeof v === "string") return v;
  if (Array.isArray(v)) return img(v[0]);
  const o = v as Record<string, unknown>;
  return String(o.url ?? o["@id"] ?? "");
}
function imgs(v: unknown): string[] {
  return (Array.isArray(v) ? v.map(img) : [img(v)]).filter(Boolean).slice(0, 4);
}
// Zdjęcia z treści, gdy meta podaje miniaturę albo nic: linki i obrazki za tytułem, bez logo i ikon.
function bodyImgs(html: string): string[] {
  const at = Math.max(0, html.search(/<h1[\s>]/i)), out: string[] = [];
  for (const m of html.slice(at, at + 120000).matchAll(/(?:href|src|data-src)=["']([^"']+\.(?:jpe?g|png|webp)(?:\?[^"']*)?)["']/gi)) {
    const u = m[1].replace(/&amp;/g, "&");
    if (/logo|icon|flag|sprite|avatar|banner|placeholder|pixel|grafika\/|default/i.test(u) || out.includes(u)) continue;
    out.push(u);
    if (out.length >= 3) break;
  }
  return out;
}
const abs = (l: string[], base: URL) => [...new Set(l.filter(Boolean).map((u) => { try { return new URL(dec(u), base).href.replace(/^http:/, "https:"); } catch { return ""; } }).filter(Boolean))].slice(0, 6);
function findRecipe(n: unknown): Record<string, unknown> | null {
  if (!n || typeof n !== "object") return null;
  if (Array.isArray(n)) { for (const x of n) { const r = findRecipe(x); if (r) return r; } return null; }
  const o = n as Record<string, unknown>;
  const t = o["@type"];
  if (t === "Recipe" || (Array.isArray(t) && t.includes("Recipe"))) return o;
  for (const k of ["@graph", "mainEntity", "itemListElement"]) { const r = findRecipe(o[k]); if (r) return r; }
  return null;
}
const dec = (s: string) => s.replace(/&quot;/g, '"').replace(/&#039;|&#39;|&apos;/g, "'").replace(/&amp;/g, "&")
  .replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&nbsp;/g, " ").replace(/&ndash;|&#8211;/g, "–").replace(/&frac12;/g, "½").replace(/&frac14;/g, "¼").replace(/&frac34;/g, "¾").replace(/&oacute;/g, "ó").replace(/&Oacute;/g, "Ó").replace(/&hellip;/g, "…").replace(/&[rl]dquo;|&bdquo;/g, '"').replace(/&#(?:x([0-9a-f]{1,6})|(\d{1,7}));/gi, (_, x, d) => { try { return String.fromCodePoint(x ? parseInt(x, 16) : +d); } catch { return " "; } })
  .replace(/<[^>]+>/g, "").replace(/\s+/g, " ").trim();

// --- zapas, gdy strona nie ma JSON-LD ---
// Strona jako lista wierszy: jeden wiersz na punkt listy, akapit, wiersz tabeli albo <br>. h = nagłówek.
type Row = { t: string; h: boolean };
export function rows(html: string): Row[] {
  const clean = html.replace(/<!--[\s\S]*?-->/g, " ").replace(/<(script|style|noscript|nav|footer|form|select|svg|iframe|template)\b[\s\S]*?<\/\1>/gi, " ").replace(/\s+/g, " ");
  const marked = clean.replace(/<h([1-6])\b[^>]*>([\s\S]*?)<\/h\1>/gi, (_, _n, x) => "\n\u0001" + String(x).replace(/<br\s*\/?>/gi, " ") + "\n")
    .replace(/<\/(td|th|dt)>/gi, " ").replace(/<(br|hr)\b[^>]*>/gi, "\n")
    .replace(/<\/?(li|p|tr|div|ul|ol|table|tbody|section|article|header|aside|blockquote|figure|figcaption|main|dl|dd|label)\b[^>]*>/gi, "\n");
  return marked.replace(/<[^>]+>/g, "").replace(/\r/g, "").split("\n").map((l) => {
    const h = l.includes("\u0001"); return { t: dec(l.replace(/\u0001/g, "")).replace(/^[\s•▪▢□☐*·–—-]+(?=\S)/u, "").replace(/^[^\p{L}\p{N}½¼¾⅓⅔(]+/u, "").trim(), h };
  }).filter((r) => r.t);
}
const ING_H = /^.{3,80}[–-] sk[łl]adniki\s*:?$|^(lista |potrzebne )?sk[łl]adniki\b(.{0,45}|\s*[:(–-].{0,120})$|^(potrzebne )?produkty\s*:?$|^(co|czego)?\s*(b[ęe]d[ąz]\S* |jest )?potrzeb\S*( (do|na) .{0,30})?\s*:?$|^ingredients\s*:?$/i;
const PREP_H = /^.{3,80}[–-] (przepis|przygotowanie|wykonanie)\s*:?$|^(spos[oó]b )?(przygotowani[ae]|wykonani[ae])\b.{0,40}$|^(instrukcj[ae]|kroki|krok po kroku|(a )?jak (to )?(zrobi[ćc]|przygotowa[ćc])(?=[\s?:]|$)[^.]{0,50}|instructions|directions|method)\s*:?$/i;
const END_H = /^(do tego przepisu|zobacz|podobn|powi[ąa]zan|polecam|sprawd[źz] te|inne przepisy|komentarz|\d+ komentarz|do[łl][ąa]cz|dodaj komentarz|udost[ęe]pnij|tagi|kategori|newsletter|o autor|autor|przeczytaj|mo[żz]e ci|zostaw|oce[ńn]|ciesz si[ęe]|warto[śs][ćc]|wartości od[żz]|[śs]rednia \d|jeste[śs]my na|wesprzyj|dzi[ęe]kujemy za|jak dot[ąa]d brak|opublikowano|warning:|https?:)/i;
const SKIP = /^(kopiuj|email listonic|listonic|dalsza cz[ęe][śs][ćc].*|zobacz wideo.*|wszystkie sk[łl]adniki.*|ukryj zdj\S*|poka[żz] (zdj\S*|wi[ęe]cej)|wydrukuj .*|papier do pieczenia|(tortownic|blach|form)[aęy]\b.*\d+ ?cm.*|reklama|gotowe|ilo[śs][ćc] porcji|liczba porcji|porcje|zapisz|drukuj|wydrukuj|kup|dodaj do|zaznacz|odznacz|\d+\s*(porcj|os[oó]b)\S*|\d+\s*[-–]\s*\d+\s*(porcj|os[oó]b)\S*|kopiuj .*|[\d\s.,:/x×+-]+)\s*:?\s*\d*$/i;
const UN = "(?:kg|kilogram\\S*|dag|dkg|g|gr|gram\\S*|ml|l|litr\\S*|szt\\S*|[łl]y[żz]\\S*|szklan\\S*|szczypt\\S*|z[ąa]b\\S*|opak\\S*|puszk\\S*|p[ęe]cz\\S*|gar[śs]\\S*|kostk\\S*|plast\\S*|cm|s[łl]oi\\S*)";
const Q1 = /^((ew|opcj?|ok)\.?\s*|opcjonalnie:?\s+)?((ma[łl]|du[żz]|spor|solidn|p[łl]ask|czubat)\S+\s+)?(\d|[½¼¾⅓⅔]|p[oó][łl]\b|szczypt|gar[śs]|[łl]y[żz]|szklank|s[oó]l\b|pieprz\b|kilka\b|odrobin)/i, Q2 = new RegExp("[\\s:–(-](ok\\.?\\s*)?(\\d+([.,/]\\d+)?|[½¼¾⅓⅔])\\s*(-\\s*\\d+\\s*)?" + UN + "?\\)?$", "i");
const ZDANIE = (t: string) => t.length > 35 && /\S\s+\S+\s+\S/.test(t) && !/^(mas[łl]o|olej|oliwa|s[oó]l|pieprz|m[ąa]ka|cukier|mleko|ser|sos|natka|zio[łl]a|przyprawy)\b/i.test(t) && /[.!]$/.test(t) && /^\p{Lu}/u.test(t) && !isQ(t); // zdanie opisu, nie składnik
const BARE = new RegExp("^(\\d+([.,/]\\d+)?|[½¼¾⅓⅔])\\s*" + UN + "$", "i");
const isQ = (t: string) => Q1.test(t) || Q2.test(t);
// udział wierszy z ilością; sama lista nazw (np. strona kategorii) to nie przepis
const score = (l: string[]) => { const q = l.filter(isQ).length / (l.length || 1); return l.length < 2 || q < 0.3 ? 0 : q * 10 + Math.min(l.length, 25) / 5; };
function fallback(html: string, title = "") {
  // wiersz powtarzający tytuł to nie składnik ani krok
  const low = (t: string) => t.toLowerCase().trim(), R = rows(html).filter((r) => r.h || !title || r.t.length < 8 || low(r.t) !== low(title))
    .reduce((l: Row[], r) => { const p = l[l.length - 1]; if (p && !r.h && !p.h && BARE.test(r.t) && !isQ(p.t) && p.t.length < 60 && !/:$/.test(p.t)) p.t += " " + r.t; else l.push({ ...r }); return l; }, []); // „pieczarki” i „500 gramów” w osobnych wierszach
  const micro = [...html.matchAll(/<(\w+)[^>]{1,1500}itemprop=["'](?:recipeIngredient|ingredients)["'][^>]{0,1500}>([\s\S]*?)<\/\1>/gi)].map((m) => dec(m[2].replace(/<\/?(span|b|strong|td|div)\b[^>]*>/gi, " "))).filter((t) => t && t.length < 200);
  let ingredients: string[] = score(micro) >= 5 ? micro : [], bs = score(ingredients), from = 0, end = 0, tries = 0;
  R.forEach((r, i) => {
    if (!ING_H.test(r.t) || (isQ(r.t) && !/^sk[łl]adniki/i.test(r.t)) || ++tries > 40) return;
    const out: string[] = [], at: number[] = [];
    // „Składniki: 200 g mąki, 2 jajka, sól” w jednym wierszu
    const one = r.t.match(/^sk[łl]adniki[^:]{0,40}:\s*(.+)$/i), li = one ? one[1].split(/[,;]\s+(?![^(]*\))/) : [];
    if (li.length > 2 && li.filter(isQ).length >= 3) li.forEach((t) => { out.push(t); at.push(i); }); let miss = 0, each = "";
    for (let k = i + 1; k < R.length && out.length < 60; k++) {
      const x = R[k];
      if (PREP_H.test(x.t) || END_H.test(x.t)) break;
      if (out.length > 2 && /^\d+[.)]\s+\p{Lu}/u.test(x.t) && x.t.length > 40) break; // numerowane kroki bez nagłówka
      if (SKIP.test(x.t) || ING_H.test(x.t)) continue;
      if (x.t.length > 140) { if (++miss > 1) break; continue; }
      const po = x.t.match(/^po (\d+ ?(?:g|ml|dag|[łl]y[żz]\S*|sztuk\S*|szklan\S*))\s*:$/i); if (po) { each = po[1] + " "; continue; } // „Po 200 g:” dotyczy kolejnych wierszy
      if (x.h || (/:$/.test(x.t) && !isQ(x.t)) || (/^(na|do) \S+( \S+){0,3}$/i.test(x.t) && !isQ(x.t))) { each = ""; continue; } // „Na sos”, „Sos beszamelowy:”
      if (ZDANIE(x.t)) { if (out.length > 2 && ++miss > 1) break; continue; } // jedna uwaga w liście może być, dwa zdania to już przygotowanie
      if (isQ(x.t)) each = "";
      out.push(each + x.t); at.push(k);
    }
    // ogon bez ilości to zwykle menu albo reklama, ale „natka pietruszki do podania” zostaje
    let last = -1; out.forEach((t, n) => { if (isQ(t)) last = n; });
    const cut = out.slice(0, last < 0 ? 0 : Math.min(out.length, last + 4)).filter((t, n) => n <= last || t.length <= 60), sc = score(cut);
    if (sc > bs + 0.5) { bs = sc; ingredients = cut; from = i; end = at[cut.length - 1]; }
  });
  // brak nagłówka „Składniki”: najdłuższy ciąg krótkich wierszy z ilościami
  if (bs < 5) for (let i = 0; i < R.length; i++) {
    let k = i, l: string[] = [];
    // śródtytuły („Marynata”) i drobnica w środku listy nie przerywają ciągu
    for (; k < R.length; k++) if (PREP_H.test(R[k].t) || END_H.test(R[k].t)) break; else if (l.length && (R[k].h || SKIP.test(R[k].t) || /^[^\d]{3,40}:$/.test(R[k].t))) continue; else if (l.length && R[k].t.length <= 70 && !isQ(R[k].t) && !ZDANIE(R[k].t) && [1, 2, 3].some((n) => R[k + n] && !R[k + n].h && isQ(R[k + n].t))) l.push(R[k].t); // „mała cebula” między ilościami
      else if (!R[k].h && !SKIP.test(R[k].t) && R[k].t.length <= 140 && isQ(R[k].t) && !/^\d+[.)]\s/.test(R[k].t) && !/^\d+ (komentarz|min|os|wy[śs]w|stycz|lut|mar|kwie|maj|czerw|lip|sierp|wrze|pa[źz]|list|grud)/i.test(R[k].t)) l.push(R[k].t); else break;
    for (let n = 0; l.length >= 4 && n < 3 && R[k] && !R[k].h && R[k].t.length <= 30 && !/[.!?:]$/.test(R[k].t) && !SKIP.test(R[k].t) && !PREP_H.test(R[k].t) && !END_H.test(R[k].t); n++) l.push(R[k++].t); // „parmezan do tarcia” na końcu
    if (l.length >= 4 && l.filter((t) => new RegExp("(\\d|[½¼¾⅓⅔])\\s*" + UN + "(\\s|$)", "i").test(t)).length >= 3 && l.length > ingredients.length) { ingredients = l.filter((t) => !SKIP.test(t)); from = Math.max(0, i - 1); end = k - 1; bs = 5; }
    if (k > i) i = k;
  }
  if (bs < 5) ingredients = [];
  const steps: string[] = [], frag = /^(g|kg|ml|l|[łl]y[żz]\S*|szklan\S*)\s/i, bit = (t: string) => t.length < 60 && !/[.!]$/.test(t) && (isQ(t) || frag.test(t));
  // „Krok 1: …” na stronie jest pewniejszy niż nagłówek „Przygotowanie”
  const kr = R.map((x, i) => /^krok\s*\d+/i.test(x.t) ? i : -1).filter((i) => i >= 0);
  if (kr.length > 1) for (let k = kr[0]; k < R.length && steps.length < 30; k++) {
    const t = R[k].t.replace(/^krok\s*\d+\s*[:.–-]?\s*/i, "");
    if (END_H.test(t) || (k > kr[kr.length - 1] && R[k].h)) break;
    if (!R[k].h && t.length >= 20 && !SKIP.test(t)) steps.push(t);
  }
  let sm = R.findIndex((r, i) => i > from && PREP_H.test(r.t));
  if (sm < 0) sm = R.findIndex((r) => PREP_H.test(r.t));
  if (!steps.length && sm >= 0) for (let k = sm + 1; k < R.length && steps.length < 30; k++) {
    const x = R[k];
    if (END_H.test(x.t) || (ING_H.test(x.t) && x.h)) break;
    if (x.h || SKIP.test(x.t) || x.t.length < 20 || PREP_H.test(x.t) || bit(x.t) || (/\p{Ll}\p{Lu}|^\p{Ll}/u.test(x.t) && !/[.!?:,;]/.test(x.t))) { if (x.h && steps.length > 2 && !/krok|etap|sos|ciasto|farsz|podani/i.test(x.t)) break; continue; }
    steps.push(x.t.replace(/^\d+[.)]?\s+(gotowe\s+)?/i, ""));
  }
  // strona bez nagłówka „Przygotowanie”: dłuższe akapity zaraz za składnikami
  if (!steps.length && end) for (let k = end + 1; k < Math.min(R.length, end + 40) && steps.length < 20; k++) {
    if (END_H.test(R[k].t) || (R[k].h && steps.length)) break;
    if (/^(rady|porady|wskaz[óo]wki|uwagi)\b.{0,20}$/i.test(R[k].t) && steps.length) break;
    if ((R[k].t.length > 60 || ZDANIE(R[k].t)) && (!isQ(R[k].t) || /^\d+[.)]\s/.test(R[k].t)) && (/[.!?:,;]/.test(R[k].t) || /^\p{Lu}/u.test(R[k].t))) steps.push(R[k].t.replace(/^\d+[.)]\s+/, ""));
  }
  // liczba porcji: w jednym wierszu, najpierw przy składnikach, potem gdziekolwiek; „200 g” z następnego wiersza się nie liczy
  const por = (t: string) => { const m = t.match(/(\d+)\s*(?:[-–]\s*\d+\s*)?(?:du[żz]\S+ |ma[łl]\S+ )?(?:porcj|os[oó]b|os\.|servings)/i) || t.match(/(?:porcj[ei]|os[oó]b|servings)\s*:?\s*(\d+)(?!\s*(?:g|ml|kg)\b)/i); return m && +m[1] > 0 && +m[1] <= 40 ? m[1] : ""; };
  const near = R.slice(Math.max(0, from - 12), (end || from) + 6), y = [70, 160].flatMap((n) => [...near, ...R].map((r) => r.t.length < n ? por(r.t) : "")).find(Boolean) || "";
  return { ingredients, steps, yield: y };
}

// Wynik dla apki z samego kodu strony. Bez sieci, żeby dało się testować.
export function extract(html: string, url: URL) {
  let rec: Record<string, unknown> | null = null;
  for (const m of html.matchAll(/<script[^>]{0,1500}type=["']application\/ld\+json["'][^>]*>([\s\S]*?)<\/script>/gi)) {
    try { rec = findRecipe(JSON.parse(m[1].trim())); } catch { /* zły JSON */ }
    if (rec) break;
  }
  if (!rec) {
    const og = (p: string) => (html.match(new RegExp('<meta[^>]{1,1500}property=["\']og:' + p + '["\'][^>]+content=["\']([^"\']*)', "i")) || html.match(new RegExp('<meta[^>]{1,1500}content=["\']([^"\']*)["\'][^>]+property=["\']og:' + p + '["\']', "i")) || [])[1] || "";
    // tytuł bez dopisku z nazwą strony („… | Przepis | Blendman.pl”), jeśli pokrywa się z nagłówkiem
    const h1 = dec((html.match(/<h1[^>]*>([\s\S]*?)<\/h1>/i) || [])[1] || ""), ot = dec(og("title"));
    const title = (h1 && ot.toLowerCase().startsWith(h1.toLowerCase()) ? h1 : ot.replace(/\s+[|»–-]\s+[^|»–-]{2,40}$/, "")) || h1;
    const t2 = title.replace(/^przepis( na)?\s*[-–:]\s*(.+?)(\s+przepis)?$/i, "$2"), fb = fallback(html, t2);
    return { found: fb.ingredients.length > 0, title: t2, image: abs([og("image")], url)[0] || "", images: abs([og("image"), ...bodyImgs(html)], url), url: url.href, yield: fb.yield, ingredients: fb.ingredients, steps: fb.steps, via: "html" };
  }
  let ing = (Array.isArray(rec.recipeIngredient) ? rec.recipeIngredient : txt(rec.recipeIngredient).split("\n")).map((x) => dec(String(x)).replace(/^([\d.,\/½¼¾]+ \S+(?: \S+)?) of (?=\S)/, "$1 ")).filter(Boolean).slice(0, 60);
  // dane dla wyszukiwarek bywają bez ilości albo bez składników, choć na stronie są
  if (!score(ing)) { const f = fallback(html).ingredients; if (f.length >= Math.max(3, ing.length * 0.7)) ing = f; }
  // „Spód do tarty250 g mąki”: śródtytuł sklejony z ilością
  ing = ing.map((t) => t.replace(new RegExp("^\\p{Lu}[^\\d]{2,40}\\p{Ll}(?=\\d+([.,/]\\d+)?\\s*" + UN + "\\s)", "u"), ""));
  let steps = txt(rec.recipeInstructions).split("\n").map(dec).filter(Boolean);
  if (!steps.length) steps = fallback(html).steps;
  return {
    found: ing.length > 0,
    url: url.href,
    title: dec(txt(rec.name)),
    image: abs([img(rec.image)], url)[0] || "",
    images: abs(imgs(rec.image), url),
    yield: dec(txt(rec.recipeYield)).slice(0, 60),
    ingredients: ing,
    steps: steps.slice(0, 30),
  };
}
