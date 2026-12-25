// Loaded by tools/picture.py inside Pi: Pi keeps the key, this only asks its server for a picture.
import { readFileSync, writeFileSync } from "node:fs";
import { basename } from "node:path";
export default function (pi: any) {
  pi.on("session_start", async (_e: any, ctx: any) => {
    const job = JSON.parse(readFileSync(process.env.PICTURE_JOB!, "utf8"));
    const end = (o: any, code = 0) => { writeFileSync(job.result, JSON.stringify(o)); process.exit(code); };
    try {
      const r = ctx.modelRegistry, chat = r.find("cliproxyapi", "gpt-6.3-astra") ?? r.getAvailable().find((m: any) => m.provider === "cliproxyapi");
      if (!chat) end({ error: "provider cliproxyapi not found in Pi" }, 1);
      const a = await r.getApiKeyAndHeaders(chat);
      const h: any = { ...(a.headers || {}), ...(a.apiKey ? { Authorization: "Bearer " + a.apiKey } : {}) };
      const ask: any = { model: job.model, prompt: job.prompt, size: job.size, quality: job.quality, ...(job.cut ? { background: "transparent" } : {}) };
      let body: any;
      if (job.from.length) {
        body = new FormData();
        for (const [k, v] of Object.entries(ask)) body.append(k, String(v));
        for (const f of job.from) body.append(job.from.length > 1 ? "image[]" : "image", new Blob([readFileSync(f)], { type: /\.jpe?g$/i.test(f) ? "image/jpeg" : /\.webp$/i.test(f) ? "image/webp" : "image/png" }), basename(f));
      } else { body = JSON.stringify(ask); h["Content-Type"] = "application/json"; }
      const x = await fetch(chat.baseUrl + (job.from.length ? "/images/edits" : "/images/generations"), { method: "POST", headers: h, body, signal: AbortSignal.timeout(280000) });
      const t = await x.text();
      if (!x.ok) end({ error: x.status + " " + t.slice(0, 500) }, 1);
      const d = JSON.parse(t), b = d.data?.[0]?.b64_json;
      if (!b) end({ error: "no picture in the answer: " + t.slice(0, 300) }, 1);
      writeFileSync(job.out, Buffer.from(b, "base64"));
      end({ ok: true, usage: d.usage ?? null });
    } catch (e: any) { end({ error: String(e?.message ?? e) + (e?.cause ? " (" + (e.cause.code ?? e.cause.message) + ")" : "") }, 1); }
  });
}
