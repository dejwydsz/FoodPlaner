import { extract } from "./parse.ts";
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
    const ctl = new AbortController(); const t = setTimeout(() => ctl.abort(), 14000);
    const get = () => fetch(url, { signal: ctl.signal, redirect: "follow", headers: { "User-Agent": "Mozilla/5.0 (PlanerZakupow recipe import)", "Accept": "text/html", "Accept-Language": "pl,en;q=0.8" } });
    // 429/503 = „za dużo zapytań, zaraz wróć” (np. blogi na Bloggerze): czekam, ile każe strona, i pytam jeszcze najwyżej 2 razy
    let r = await get();
    for (let i = 1; i < 3 && (r.status === 429 || r.status === 503); i++) {
      const w = +(r.headers.get("retry-after") || 0) || i * 2; if (w > 5) break;
      await r.body?.cancel(); await new Promise((ok) => setTimeout(ok, w * 1000)); r = await get();
    }
    clearTimeout(t);
    if (r.status === 429 || r.status === 503) return j({ error: "Strona chwilowo odmawia. Spróbuj za minutę albo wklej tekst przepisu." }, 503);
    if (!r.ok) return j({ error: "Strona odpowiedziała błędem " + r.status }, 502);
    const reader = r.body!.getReader(); const chunks: Uint8Array[] = []; let n = 0;
    while (true) { const { done, value } = await reader.read(); if (done) break; chunks.push(value); n += value.length; if (n > 3_000_000) break; }
    html = new TextDecoder().decode(chunks.length === 1 ? chunks[0] : new Uint8Array(chunks.reduce((a, c) => { const m = new Uint8Array(a.length + c.length); m.set(a); m.set(c, a.length); return m; }, new Uint8Array())));
  } catch { return j({ error: "Nie udało się pobrać strony" }, 502); }
  return j(extract(html, url));
});
