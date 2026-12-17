// First-party feedback endpoint (Vercel serverless function, Node runtime).
// Copyright (c) 2026 Social Impact Enterprises LLC. MIT License.
//
// POST /api/feedback with the fields of the feedback form (JSON or form-encoded).
// Spam protection without a third-party captcha: a honeypot field, a minimum fill time, length limits and a
// same-origin check. Accepted submissions are forwarded as JSON to the URL in the FEEDBACK_WEBHOOK_URL environment
// variable (for example an email-forwarding or ticketing webhook the owner controls). Nothing is stored here.
//
// Until FEEDBACK_WEBHOOK_URL is set, the endpoint answers 503 {configured: false}, and the page falls back to the
// previous FormSubmit delivery, so feedback keeps working.

const LIMITS = { type: 80, case_reference: 400, case_reference_other: 200, details: 5000, name: 120, email: 200 };
const ALLOWED_ORIGINS = ["https://agentwatch.sie.life"];
const MIN_FILL_MS = 3000;

function clean(v, max) {
  return typeof v === "string" ? v.replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f]/g, "").trim().slice(0, max) : "";
}

module.exports = async function handler(req, res) {
  res.setHeader("Cache-Control", "no-store");
  if (req.method !== "POST") {
    res.setHeader("Allow", "POST");
    return res.status(405).json({ ok: false, error: "method_not_allowed" });
  }
  const origin = req.headers.origin || "";
  const preview = /^https:\/\/[a-z0-9-]+\.vercel\.app$/.test(origin);
  if (origin && !ALLOWED_ORIGINS.includes(origin) && !preview) {
    return res.status(403).json({ ok: false, error: "origin" });
  }
  const target = process.env.FEEDBACK_WEBHOOK_URL;
  if (!target) return res.status(503).json({ ok: false, configured: false });

  const b = typeof req.body === "object" && req.body ? req.body : {};
  // Honeypot: real people leave it empty. Answer as if accepted so bots learn nothing.
  if (clean(b._honey, 200)) return res.status(200).json({ ok: true });
  const elapsed = Number(b._elapsed_ms);
  if (!Number.isFinite(elapsed) || elapsed < MIN_FILL_MS) return res.status(400).json({ ok: false, error: "too_fast" });

  const msg = {};
  for (const k of Object.keys(LIMITS)) msg[k] = clean(b[k], LIMITS[k]);
  if (!msg.details) return res.status(400).json({ ok: false, error: "details_required" });
  if (msg.email && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(msg.email)) return res.status(400).json({ ok: false, error: "email" });
  msg.received_at = new Date().toISOString();
  msg.source = "agentwatch feedback form";

  try {
    const r = await fetch(target, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(msg) });
    if (!r.ok) return res.status(502).json({ ok: false, error: "forward_failed" });
  } catch (e) {
    return res.status(502).json({ ok: false, error: "forward_failed" });
  }
  return res.status(200).json({ ok: true });
};
