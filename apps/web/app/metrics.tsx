import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
} from "recharts";
type RecordRow = {
  scenario: string;
  status: string;
  elapsed?: number;
  usage?: { tokens?: number };
};
export function Metrics({ data, ru }: { data: RecordRow[]; ru: boolean }) {
  const measured = data.filter((r) => r.elapsed !== undefined);
  const times = measured.map((r) => r.elapsed!).sort((a, b) => a - b);
  const pct = (f: number) =>
    times[Math.ceil(f * times.length) - 1]?.toFixed(2) ?? "—";
  const series = Array.from(new Set(measured.map((x) => x.scenario))).map(
    (name) => {
      const subset = measured.filter((r) => r.scenario === name);
      return {
        name,
        seconds: +(
          subset.reduce((a, x) => a + x.elapsed!, 0) / subset.length
        ).toFixed(3),
      };
    },
  );
  return (
    <div className="card">
      <h3>
        {ru ? "Длительность по сценариям · с" : "Mean duration by scenario · s"}
      </h3>
      <div
        className="line"
        style={{ flexWrap: "wrap", justifyContent: "space-between" }}
      >
        {[
          [
            "Success",
            measured.filter((x) => x.status === "success").length +
              " / " +
              measured.length,
          ],
          ["P50", pct(0.5)],
          ["P95", pct(0.95)],
          ["Tokens", measured.reduce((a, x) => a + (x.usage?.tokens ?? 0), 0)],
        ].map(([label, v]) => (
          <div key={label}>
            <small>{label}</small>
            <b>{v}</b>
          </div>
        ))}
      </div>
      {times.length ? (
        <div style={{ height: 270 }}>
          <ResponsiveContainer>
            <BarChart data={series}>
              <XAxis dataKey="name" fontSize={12} />
              <YAxis />
              <Tooltip contentStyle={{ background: "#151820" }} />
              <Bar dataKey="seconds" fill="#8064ff" radius={[6, 6, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      ) : (
        <p>Not measured</p>
      )}
    </div>
  );
}
