// Pobiera stronę z przepisem i zwraca opis przepisu (schema.org/Recipe z JSON-LD).
// Nie zwraca surowej strony, tylko wyciągnięte pola. Wymaga zalogowanego użytkownika (sprawdzane w kodzie przez /auth/v1/user).
const CORS = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Headers": "authorization, x-client-info, apikey, content-type",
  "Access-Control-Allow-Methods": "POST, OPTIONS",
};
const j = (o: unknown, s = 200) =>
  new Response(JSON.stringify(o), { status: s, headers: { ...CORS, "Content-Type": "application/json" } });

function badHost(h: string) {
  h = h.toLowerCase();
  if (h === "localhost" || h.endsWith(".local") || h.endsWith(".internal")) return true;
  if (/^\d+\.\d+\.\d+\.\d+$/.test(h) || h.includes(":")) return true; // bez gołych IP
  return false;
}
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
  .replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&nbsp;/g, " ").replace(/&#(\d+);/g, (_, d) => String.fromCharCode(+d))
  .replace(/<[^>]+>/g, "").replace(/\s+/g, " ").trim();

// --- zapas, gdy strona nie ma JSON-LD: mikrodane albo lista pod „Składniki” ---
function liAfter(html: string, start: number, stopRe: RegExp): string[] {
  const chunk = html.slice(start, start + 40000);
  const stop = chunk.search(stopRe);
  const part = stop > 0 ? chunk.slice(0, stop) : chunk;
  const out: string[] = [];
  for (const m of part.matchAll(/<li[^>]*>([\s\S]*?)<\/li>/gi)) {
    const t = dec(m[1]);
    if (t.length > 1 && t.length < 200) out.push(t);
    if (out.length >= 60) break;
  }
  return out;
}
function fallback(html: string) {
  const micro = [...html.matchAll(/<[^>]+itemprop=["'](?:recipeIngredient|ingredients)["'][^>]*>([\s\S]*?)<\/(?:li|span|p|div)>/gi)].map((m) => dec(m[1])).filter(Boolean);
  let ingredients = micro;
  const stopIng = /(class|id)=["'][^"']*(przygotowanie|instruction|preparation|direction|method|steps?\b|kroki)[^"']*["']|>\s*(przygotowanie|spos[oó]b przygotowania|wykonanie|instrukcje)\s*</i;
  if (!ingredients.length) {
    // kandydaci: listy po klasie „skladnik/ingredient” i pod nagłówkiem „Składniki”; wygrywa ta, która najbardziej wygląda na składniki
    const cands: string[][] = [];
    const re = /(class|id)=["'][^"']*(skladnik|ingredient)[^"']*["']/gi;
    let m; let k = 0;
    while ((m = re.exec(html)) && k++ < 30) cands.push(liAfter(html, m.index, stopIng));
    for (const h of html.matchAll(/>\s*sk[łl]adniki\s*:?\s*</gi)) cands.push(liAfter(html, h.index!, stopIng));
    const score = (l: string[]) => l.length < 2 ? 0 : l.filter((t) => /^(\d|[½¼¾]|szczypt|s[oó]l|pieprz|p[oó][łl]|garś|pęcz)/i.test(t)).length / l.length * 10 + Math.min(l.length, 25) / 5;
    let best: string[] = [], bs = 0;
    for (const c of cands) { const sc = score(c); if (sc > bs) { bs = sc; best = c; } }
    if (bs >= 5) ingredients = best;
  }
  let steps: string[] = [];
  const sm = html.search(/(class|id)=["'][^"']*(przygotowanie|instruction|preparation)[^"']*["']|>\s*(przygotowanie|spos[oó]b przygotowania)\s*</i);
  if (sm >= 0) {
    const chunk = html.slice(sm, sm + 30000);
    const li = [...chunk.matchAll(/<li[^>]*>([\s\S]*?)<\/li>/gi)].map((x) => dec(x[1])).filter((t) => t.length > 15);
    const ps = [...chunk.matchAll(/<p[^>]*>([\s\S]*?)<\/p>/gi)].map((x) => dec(x[1])).filter((t) => t.length > 25);
    steps = (li.length >= 2 ? li : ps).slice(0, 20);
  }
  const plain = dec(html.slice(0, 600000).replace(/<script[\s\S]*?<\/script>|<style[\s\S]*?<\/style>/gi, " "));
  const y = (plain.match(/(\d+)\s*(porcj|osob|os[oó]b|servings)/i) || [])[1] || "";
  return { ingredients, steps, yield: y };
}

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: CORS });
  if (req.method !== "POST") return j({ error: "Tylko POST" }, 405);
  // tylko zalogowani użytkownicy Planera
  const auth = req.headers.get("Authorization") || "";
  if (!/^Bearer .{20,}/.test(auth)) return j({ error: "Zaloguj się" }, 401);
  try {
    const u = await fetch(Deno.env.get("SUPABASE_URL") + "/auth/v1/user", { headers: { Authorization: auth, apikey: Deno.env.get("SUPABASE_ANON_KEY") || "" } });
    if (!u.ok) return j({ error: "Zaloguj się" }, 401);
  } catch { return j({ error: "Błąd logowania" }, 500); }
  let url: URL;
  try { url = new URL(String((await req.json()).url || "").trim()); } catch { return j({ error: "Nieprawidłowy link" }, 400); }
  if (!/^https?:$/.test(url.protocol) || badHost(url.hostname)) return j({ error: "Nieobsługiwany link" }, 400);
  let html = "";
  try {
    const ctl = new AbortController(); const t = setTimeout(() => ctl.abort(), 12000);
    const r = await fetch(url, { signal: ctl.signal, redirect: "follow", headers: { "User-Agent": "Mozilla/5.0 (PlanerZakupow recipe import)", "Accept": "text/html", "Accept-Language": "pl,en;q=0.8" } });
    clearTimeout(t);
    if (!r.ok) return j({ error: "Strona odpowiedziała błędem " + r.status }, 502);
    const reader = r.body!.getReader(); const chunks: Uint8Array[] = []; let n = 0;
    while (true) { const { done, value } = await reader.read(); if (done) break; chunks.push(value); n += value.length; if (n > 3_000_000) break; }
    html = new TextDecoder().decode(chunks.length === 1 ? chunks[0] : new Uint8Array(chunks.reduce((a, c) => { const m = new Uint8Array(a.length + c.length); m.set(a); m.set(c, a.length); return m; }, new Uint8Array())));
  } catch { return j({ error: "Nie udało się pobrać strony" }, 502); }
  let rec: Record<string, unknown> | null = null;
  for (const m of html.matchAll(/<script[^>]*type=["']application\/ld\+json["'][^>]*>([\s\S]*?)<\/script>/gi)) {
    try { rec = findRecipe(JSON.parse(m[1].trim())); } catch { /* zły JSON */ }
    if (rec) break;
  }
  if (!rec) {
    const og = (p: string) => (html.match(new RegExp('<meta[^>]+property=["\']og:' + p + '["\'][^>]+content=["\']([^"\']*)', "i")) || [])[1] || "";
    const fb = fallback(html);
    const title = dec(og("title")) || dec((html.match(/<h1[^>]*>([\s\S]*?)<\/h1>/i) || [])[1] || "");
    return j({ found: fb.ingredients.length > 0, title, image: og("image"), url: url.href, yield: fb.yield, ingredients: fb.ingredients, steps: fb.steps, via: "html" });
  }
  const steps = txt(rec.recipeInstructions).split("\n").map(dec).filter(Boolean);
  return j({
    found: true,
    url: url.href,
    title: dec(txt(rec.name)),
    image: img(rec.image),
    yield: dec(txt(rec.recipeYield)).slice(0, 60),
    ingredients: (Array.isArray(rec.recipeIngredient) ? rec.recipeIngredient : txt(rec.recipeIngredient).split("\n")).map((x) => dec(String(x))).filter(Boolean).slice(0, 60),
    steps: steps.slice(0, 30),
  });
});
