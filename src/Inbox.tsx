import React from "react";

const fieldLabels = { name: "Name", email: "Email", message: "Message" };
type Field = keyof typeof fieldLabels;
const fields = Object.keys(fieldLabels) as Field[];
const hints = {
  name: "Enter your name (up to 90 characters).",
  email: "Enter an email address with a domain, such as name@example.com.",
  message: "Enter a message (up to 3,000 characters).",
};

function createToken() {
  const bytes = crypto.getRandomValues(new Uint8Array(32));
  return btoa(Array.from(bytes, b => String.fromCharCode(b)).join(""))
    .replaceAll("+", "-").replaceAll("/", "_").replaceAll("=", "");
}

export default function Inbox() {
  const [status, setStatus] = React.useState("");
  const [invalid, setInvalid] = React.useState<string[]>([]);
  const [pending, setPending] = React.useState(false);
  const [receipt, setReceipt] = React.useState("");
  const last = React.useRef<{ body: string; token: string } | null>(null);
  const api = window.location.hostname === "ishank2301.github.io" ? "https://ishank-dev-portfolio.vercel.app" : "";

  const submit = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (pending) return;
    const form = event.currentTarget;
    const data = Object.fromEntries(new FormData(form));
    const body = JSON.stringify(data);
    const problem = (keys: string[]) => {
      setInvalid(keys);
      setStatus("Check the highlighted fields and try again.");
      const input = form.elements.namedItem(keys[0]);
      if (input instanceof HTMLElement) input.focus();
    };
    if (!receipt) {
      const bad = fields.filter(k => !String(data[k] || "").trim() ||
        (k === "email" && !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(String(data[k]).trim())));
      if (bad.length) return problem(bad);
      if (last.current?.body !== body) last.current = { body, token: createToken() };
    }
    setPending(true);
    setStatus("");
    setInvalid([]);
    const controller = new AbortController();
    const timer = window.setTimeout(() => controller.abort(), 20000);
    try {
      const response = await fetch(api + (receipt ? "/api/withdraw" : "/api/contact"), {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify(receipt ? {receipt} : {...data, submission_id:last.current?.token}),
        signal: controller.signal,
      });
      if (response.status === 429) {
        const delay = Math.max(1, Math.min(3600, Number(response.headers.get("Retry-After")) || 3600));
        setStatus("Inbox limit reached. Try again in " + Math.ceil(delay / 60) + " min.");
        return;
      }
      if (response.status === 422 && !receipt) {
        const info = await response.json().catch(() => ({}));
        return problem(Array.isArray(info.fields) && info.fields.length ? info.fields : fields);
      }
      if (response.status === 409) {
        setStatus("This attempt conflicts with a previous message. Check the details or use email.");
        return;
      }
      const alreadyGone = receipt && response.status === 404;
      if (!response.ok && !alreadyGone) throw new Error();
      const result = alreadyGone ? {removed:true} : await response.json();
      if (receipt ? !result.removed : !result.receipt) throw new Error();
      setStatus(receipt ? "Message withdrawn." : "Message delivered. You can withdraw it before leaving this page.");
      setReceipt(result.receipt || "");
      last.current = null;
      form.reset();
    } catch {
      setStatus(receipt ? "Could not confirm withdrawal. Please retry." :
        "Inbox unavailable or delivery unconfirmed. Your draft is here. Retry unchanged or use email.");
    } finally {
      clearTimeout(timer);
      setPending(false);
    }
  };
  const style = { display: "block", width: "100%", padding: "10px 12px", border: "1px solid currentColor", borderRadius: 8, background: "transparent", color: "inherit", marginTop: 4 };
  return (
    <form noValidate className="contact-form" onSubmit={submit} style={{ display: "grid", gap: 14, width: "100%", maxWidth: 600, margin: "20px auto", textAlign: "left" }}>
      {!receipt && <>
        {fields.map(key => {
          const bad = invalid.includes(key);
          const props = {name:key, required:true, readOnly:pending, style,
            "aria-invalid":bad, "aria-describedby":bad ? "issue-"+key : undefined};
          return <label key={key}>{fieldLabels[key]}
            {key === "message" ? <textarea {...props} rows={4} maxLength={3000}/> :
              <input {...props} autoComplete={key} type={key === "email" ? "email" : "text"} maxLength={key === "email" ? 254 : 90}/>}
            {bad && <small id={"issue-"+key}>{hints[key]}</small>}
          </label>;
        })}
        <small>Send your details to Ishank’s private inbox for a reply. A daily cleanup removes messages older than 30 days.</small>
      </>}
      <button type="submit" disabled={pending} style={{ background: "#86e3dc", color: "#0c2529", padding: 14, borderRadius: 12, fontWeight: 700, cursor: "pointer" }}>
        {pending ? "Working…" : receipt ? "Withdraw message" : "Send message"}
      </button>
      <p role="status" aria-live="polite">{status}</p>
    </form>
  );
}
