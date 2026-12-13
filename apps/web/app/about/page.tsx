export default function About() {
  return (
    <main style={{ display: "block" }}>
      <header>
        <strong style={{ margin: 0 }}>NEXUS</strong>
        <div className="grow" />
        <a href="/docs">API</a>
        <a href="/">Launch console ↗</a>
      </header>
      <article style={{ maxWidth: 1040 }}>
        <div
          style={{
            padding: "10% 2%",
            background:
              "radial-gradient(ellipse at 86% 50%, #41288d77,transparent 58%)",
          }}
        >
          <code>FROM INTENTION TO EXECUTION</code>
          <h1
            style={{
              fontSize: "clamp(44px,7vw,92px)",
              lineHeight: 1,
              letterSpacing: "-.06em",
              marginTop: 30,
            }}
          >
            Autonomous agents.
            <br />
            <span style={{ color: "#a998ff" }}>Real execution.</span>
          </h1>
          <p style={{ fontSize: 19 }}>
            Plan, execute, observe and verify complex browser and computer
            workflows.
          </p>
          <a
            style={{ width: "fit-content", marginTop: 28 }}
            className="primary"
            href="/"
          >
            Launch Console →
          </a>
        </div>
        {[
          [
            "01 / Plan",
            "Start with a deterministic scenario or ask a local model to choose a template and price limit.",
          ],
          [
            "02 / Execute",
            "Playwright opens a fresh browser context with a private test catalog. Inspect the DOM and accessibility snapshots after each action.",
          ],
          [
            "03 / Approve",
            "Pause before a CRM save. Review the filled form and reject or approve the change.",
          ],
          [
            "04 / Verify",
            "Compare the exported CSV against the catalog and download the full JSON record.",
          ],
        ].map(([title, text]) => (
          <details
            key={title}
            className="card"
            style={{ display: "block", marginBottom: 12 }}
          >
            <summary style={{ cursor: "pointer" }}>{title}</summary>
            <p>{text}</p>
          </details>
        ))}
        <a href="/docs">Explore API documentation ↗</a>
      </article>
    </main>
  );
}
