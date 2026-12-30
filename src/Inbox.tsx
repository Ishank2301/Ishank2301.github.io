import React from "react";

export default function Inbox() {
  const [status, setStatus] = React.useState("");
  const [pending, setPending] = React.useState(false);
  const [receipt, setReceipt] = React.useState("");
  const api = window.location.hostname === "ishank2301.github.io" ? "https://ishank-dev-portfolio.vercel.app" : "";
  const submit = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (pending) return;
    const form = event.currentTarget;
    const payload = receipt ? { receipt } : Object.fromEntries(new FormData(form));
    setPending(true);
    setStatus("");
    try {
      const response = await fetch(api + (receipt ? "/api/withdraw" : "/api/contact"), {
        method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload)
      });
      if (response.status === 429) {
        setStatus("Inbox limit reached. Try again in an hour.");
        return;
      }
      if (!response.ok) throw new Error();
      const result = await response.json();
      if (receipt ? !result.removed : !result.receipt) throw new Error();
      setStatus(receipt ? "Message withdrawn." : "Message delivered. You can withdraw it before leaving this page.");
      setReceipt(result.receipt || "");
      form.reset();
    } catch {
      setStatus("Could not confirm the request. Please try again or use the email link.");
    } finally {
      setPending(false);
    }
  };

  const field = { display: "block", width: "100%", padding: "10px 12px", border: "1px solid currentColor", borderRadius: 8, background: "transparent", color: "inherit", marginTop: 4 };
  return (
    <form className="contact-form" onSubmit={submit} style={{ display: "grid", gap: 14, width: "100%", maxWidth: 600, margin: "20px auto", textAlign: "left" }}>
      {!receipt && <>
        <label>Name<input name="name" autoComplete="name" required maxLength={90} style={field} /></label>
        <label>Email<input type="email" name="email" autoComplete="email" required maxLength={254} style={field} /></label>
        <label>Message<textarea name="message" rows={4} required maxLength={3000} style={field} /></label>
        <small>Send your name, email and message to Ishank’s private inbox for a reply. Messages older than 30 days are cleared on the next submission or health check.</small>
      </>}
      <button type="submit" disabled={pending} style={{ background: "#86e3dc", color: "#0c2529", padding: 14, borderRadius: 12, fontWeight: 700, cursor: "pointer" }}>
        {pending ? "Working…" : receipt ? "Withdraw message" : "Send message"}
      </button>
      <p role="status" aria-live="polite">{status}</p>
    </form>
  );
}
