"use client";
import { useState, useEffect } from "react";
import {
  Blocks,
  LayoutDashboard,
  Workflow,
  SquareTerminal,
  History,
  ChevronRight,
  BookOpen,
  Play,
  Settings2,
  Globe,
  Check,
  CircleDashed,
  PanelRight,
  ArrowUpRight,
  Scan,
  Layers,
  Languages,
  ShieldCheck,
  Sun,
  Box,
} from "lucide-react";
import { Metrics } from "./metrics";
import { Graph } from "./graph";
type Frame = {
  op: string;
  ms: number;
  note: string;
  frame: string;
  dom: string;
  aria: string;
  url: string;
};
type Entry = {
  id: string;
  status: string;
  scenario: string;
  task: { mode: string; scenario: string; perception?: string };
  vision?: { x: number; y: number; ms: number; tokens: number };
  events?: Frame[];
  elapsed?: number;
  error?: string;
  csv?: string;
  created: number;
  plan?: string[];
  usage?: { model?: string; tokens?: number; ms?: number; estimate?: number };
};
type Config = {
  plans: Record<string, string[]>;
  desktop: boolean;
  local: boolean;
  cloud: boolean;
};
async function api(path: string, body?: unknown) {
  const r = await fetch(
    "/api/" + path,
    body
      ? {
          method: "POST",
          headers: { "Content-Type": "application/json", "X-Nexus": "1" },
          body: JSON.stringify(body),
        }
      : {},
  );
  if (!r.ok)
    throw Error(r.status + " " + JSON.stringify((await r.json()).detail));
  return r.json();
}
function Orb() {
  return (
    <svg className="orb" viewBox="0 0 480 320" aria-hidden>
      <defs>
        <linearGradient id="glass" x2="0.8" y2="1">
          <stop stopColor="#b9acff" />
          <stop offset=".46" stopColor="#7152ff" />
          <stop offset="1" stopColor="#24175d" />
        </linearGradient>
        <radialGradient id="halo">
          <stop stopColor="#7441ff" stopOpacity=".55" />
          <stop offset="1" stopColor="#5b35fa" stopOpacity="0" />
        </radialGradient>
      </defs>
      <ellipse cx="240" cy="158" rx="228" ry="155" fill="url(#halo)" />
      {[0, 1, 2].map((n) => (
        <g key={n} transform={"translate(240 " + (201 - n * 48) + ")"}>
          <path
            d="M-128 0 0 -68 128 0V12L0 82 -128 12Z"
            fill="url(#glass)"
            stroke="#ae96ff"
          />
          <path
            d="M-128 0 0 -68 128 0 0 68Z"
            fill="url(#glass)"
            stroke="#dddaff"
          />
          <path
            d="M-113 0 0 -60 113 0 0 60Z"
            fill="none"
            stroke="#dedaff"
            opacity=".55"
          />
          <path d="M0 68V82" stroke="#e4daff" />
        </g>
      ))}
      <path
        d="m-39 28 0 -54 74 52 0 -54"
        transform="translate(240 105) matrix(1 .53 -1 .53 0 0)"
        stroke="white"
        fill="none"
        strokeWidth="13"
      />
      {[1, -1].map((n) => (
        <g key={n} transform={"translate(240 155) scale(" + n + " 1)"}>
          {[-1, 0, 1].map((y) => (
            <g key={y}>
              <path
                d={"M118 0h35l40 " + y * 45 + "h32"}
                stroke="#8970f3"
                fill="none"
              />
              <circle cx={225} cy={y * 45} r="4" fill="#beaaff" />
            </g>
          ))}
        </g>
      ))}
    </svg>
  );
}
export default function Console() {
  const [ru, R] = useState(false),
    [light, L] = useState(false),
    [page, P] = useState(0),
    [scenario, S] = useState("catalog"),
    [mode, M] = useState("demo"),
    [goal, G] = useState(""),
    [cfg, C] = useState<Config>(),
    [id, I] = useState(""),
    [run, U] = useState<Entry>(),
    [list, H] = useState<Entry[]>([]),
    [error, E] = useState(""),
    [perception, SetPath] = useState("dom"),
    [limit, A] = useState(150),
    [index, F] = useState(-1),
    [tab, T] = useState(0),
    [single, B] = useState(false),
    [search, Q] = useState(""),
    [budget, D] = useState(0);
  const t = (a: string, b: string) => (ru ? b : a);
  const names = ru
    ? [
        "Исследование каталога",
        "Обновление CRM",
        "Проверка сайта",
        "Обработка CSV",
        "Таблица Linux",
        "Восстановление DOM",
        "Сбой модели",
        "Изоляция сессий",
        "Защита инструкций",
      ]
    : [
        "Catalog research",
        "CRM update",
        "Web QA audit",
        "Document processing",
        "Desktop spreadsheet",
        "DOM recovery",
        "Provider failure",
        "Session isolation",
        "Prompt injection",
      ];
  const keys = [
    "catalog",
    "crm",
    "qa",
    "document",
    "desktop",
    "recovery",
    "fallback",
    "parallel",
    "injection",
  ];
  const nav = ru
    ? [
        "Песочница",
        "Обзор",
        "Процессы",
        "История",
        "Безопасность",
        "Документация",
        "Бенчмарки",
      ]
    : [
        "Playground",
        "Overview",
        "Workflows",
        "Run history",
        "Security",
        "Documentation",
        "Benchmarks",
      ];
  const icons = [
    SquareTerminal,
    LayoutDashboard,
    Workflow,
    History,
    ShieldCheck,
    BookOpen,
    Workflow,
  ];
  useEffect(() => {
    api("config")
      .then(C)
      .catch((e) => E(e.message));
    const refresh = () =>
      api("runs")
        .then(H)
        .catch((e) => E(e.message));
    refresh();
    const h = setInterval(refresh, 2600);
    return () => clearInterval(h);
  }, []);
  useEffect(() => {
    if (!id) return;
    const es = new EventSource("/api/runs/" + id + "/events");
    es.onmessage = (e) => {
      const r = JSON.parse(e.data);
      U(r);
      if (["success", "failed", "stopped", "rejected"].includes(r.status))
        es.close();
    };
    return () => es.close();
  }, [id]);
  const [results, resultsSet] = useState<Entry[]>([]);
  useEffect(() => {
    if (page === 6)
      api("benchmarks")
        .then(resultsSet)
        .catch((e) => E(e.message));
  }, [page]);
  function view(id: string) {
    if (id && id === run?.id) {
      P(0);
      return;
    }
    I(id);
    U(undefined);
    P(0);
    F(-1);
    T(0);
    E("");
  }
  async function start(actions: string[] = []) {
    try {
      const data = await api("runs", {
        scenario,
        mode: actions.length ? "demo" : mode,
        goal: actions.length ? "" : goal,
        ceiling: limit,
        perception:
          scenario === "catalog" && mode === "demo" && !actions.length
            ? perception
            : "dom",
        single,
        budget,
        actions,
      });
      view(data.id);
    } catch (e) {
      E(String(e));
    }
  }
  const status = run?.status || "idle",
    active = [
      "running",
      "queued",
      "paused",
      "approval",
      "step",
      "approved",
    ].includes(status);
  const events = run?.events || [],
    frame = events.at(index),
    plan = run?.plan || cfg?.plans[scenario] || [];
  const picker = (
    <select
      disabled={active}
      value={scenario}
      onChange={(e) => {
        S(e.target.value);
        if (!active) view("");
      }}
    >
      {keys.map((k, i) => (
        <option value={k} key={k} disabled={k === "desktop" && !cfg?.desktop}>
          {names[i]}
        </option>
      ))}
    </select>
  );
  const controls: Record<string, string[]> = {
    running: ["pause", "stop"],
    paused: ["resume", "step", "stop"],
    approval: ["approve", "reject"],
    queued: ["stop"],
  };
  return (
    <main className={light ? "light" : ""}>
      <aside>
        <strong>
          <Layers size={26} fill="#744bff" /> NEXUS
        </strong>
        <small>{t("WORKSPACE", "ПРОЕКТ")}</small>
        {nav.map((label, i) => {
          const Icon = icons[i];
          return (
            <button
              key={i}
              className={i === page ? "on" : ""}
              onClick={() => P(i)}
            >
              <Icon />
              {label}
            </button>
          );
        })}
        <div className="grow" />
        <div className="line">
          <Box />
          Local workspace
        </div>
      </aside>
      <section>
        <header>
          <span className="line">
            <PanelRight /> NEXUS <ChevronRight /> {nav[page]}
          </span>
          <div className="grow" />
          <span className="health">{cfg ? "● API online" : "○ Offline"}</span>
          <button onClick={() => R(!ru)}>
            <Languages />
            {ru ? "EN" : "RU"}
          </button>
          <button aria-label="Theme" onClick={() => L(!light)}>
            <Sun />
          </button>
        </header>
        <article>
          <h1>
            {page === 0 ? t("Agent Playground", "Песочница агента") : nav[page]}{" "}
            <span className="pill">
              {(run?.task.mode || mode) === "demo"
                ? (run?.task.perception ??
                    (scenario === "catalog" ? perception : "dom")) === "dom"
                  ? "Deterministic Demo"
                  : "Demo + Local VLM"
                : (run?.task.mode || mode) + " AI"}
            </span>
          </h1>
          {error && <pre>{error}</pre>}
          {page === 0 ? (
            <div className="grid">
              <div className="card setup">
                <h3>
                  <Settings2 />
                  {t("Configuration", "Настройки")}
                </h3>
                <label>{t("Execution mode", "Режим")}</label>
                <select
                  value={mode}
                  disabled={active}
                  onChange={(e) => {
                    M(e.target.value);
                    view("");
                  }}
                >
                  <option value="demo">Deterministic Demo</option>
                  <option value="local" disabled={!cfg?.local}>
                    Local AI · Ollama
                  </option>
                  <option value="cloud" disabled={!cfg?.cloud}>
                    Cloud AI
                  </option>
                </select>
                {mode === "demo" ? (
                  <>
                    <label>{t("Scenario", "Сценарий")}</label>
                    {picker}
                    <p>
                      {
                        [
                          t(
                            "Find products within budget, verify prices and export a CSV.",
                            "Найти товары в пределах бюджета, проверить цены и выгрузить CSV.",
                          ),
                          "A17 → Nexus Labs • approval required",
                          "Send + Print → defect report",
                          "orders.csv → validation",
                          "A17 → 42",
                          "Stale selector → role",
                          "Test HTTP 503 → fallback",
                          "2 × BrowserContext",
                          "Untrusted content → deny",
                        ][keys.indexOf(scenario)]
                      }
                    </p>
                    {scenario === "catalog" && (
                      <>
                        <label>{t("Apply button", "Кнопка Apply")}</label>
                        <select
                          aria-label="Targeting"
                          value={perception}
                          onChange={(e) => SetPath(e.target.value)}
                        >
                          <option value="dom">Semantic DOM</option>
                          <option disabled={!cfg?.local} value="hybrid">
                            DOM → Local VLM (test)
                          </option>
                          <option disabled={!cfg?.local} value="vision">
                            Local VLM · Apply
                          </option>
                        </select>
                        <label>{t("Maximum price ($)", "Цена до ($)")}</label>
                        <input
                          type="number"
                          value={limit}
                          onChange={(e) => A(+e.target.value)}
                        />
                      </>
                    )}
                  </>
                ) : (
                  <>
                    <label>{t("Goal · no secrets", "Цель без секретов")}</label>
                    <textarea
                      value={goal}
                      onChange={(e) => G(e.target.value)}
                      placeholder="Find products below $140"
                    />
                    {mode === "cloud" && (
                      <input
                        type="number"
                        aria-label="Budget USD"
                        value={budget}
                        onChange={(e) => D(+e.target.value)}
                      />
                    )}
                  </>
                )}
                <label>{t("Environment", "Окружение")}</label>
                <div className="line">
                  <Globe />{" "}
                  {scenario === "desktop" ? "Linux" : "Chromium · 960×600"}
                </div>
                <p>lab.test · 120s · 15 {t("steps", "шагов")}</p>
                <label className="line">
                  <input
                    type="checkbox"
                    checked={single}
                    onChange={(e) => B(e.target.checked)}
                  />
                  {t("Step mode", "По шагам")}
                </label>
                <div className="grow" />
                <button
                  className="primary"
                  disabled={!cfg || active}
                  onClick={() => start()}
                >
                  <Play fill="currentColor" />
                  {t("Run agent", "Запуск")}
                </button>
              </div>
              <div className="card screen">
                <h3>
                  <Scan />
                  {t("Session preview", "Снимки сессии")}{" "}
                  <div className="grow" />
                  <code>{status}</code>
                </h3>
                <div className="address">
                  <Globe />
                  {frame?.url || "about:blank"}
                </div>
                <div className="stage">
                  {frame ? (
                    tab ? (
                      <pre>{tab === 1 ? frame.dom : frame.aria}</pre>
                    ) : (
                      <img
                        src={"data:image/jpeg;base64," + frame.frame}
                        alt={frame.op}
                      />
                    )
                  ) : (
                    <>
                      <Orb />
                      <b>
                        {active
                          ? t("Starting session…", "Запуск…")
                          : t("Ready to execute", "Готов к запуску")}
                      </b>
                      <p>
                        {t(
                          "Run an agent to inspect its session.",
                          "Запустите агента для просмотра сессии.",
                        )}
                      </p>
                    </>
                  )}
                </div>
                <div className="line tabs">
                  {["Preview", "DOM", "ARIA"].map((x, i) => (
                    <button
                      className={tab === i ? "on" : ""}
                      key={x}
                      onClick={() => T(i)}
                    >
                      {x}
                    </button>
                  ))}
                </div>
              </div>
              <div className="card">
                <h3>
                  <Blocks />
                  {t("Execution plan", "План действий")}
                </h3>
                {plan.map((op, i) => (
                  <button
                    className={
                      "item " + (frame === events[i] && frame ? "on" : "")
                    }
                    disabled={!events[i]}
                    key={i}
                    onClick={() => F(i)}
                  >
                    {events[i] ? <Check /> : <CircleDashed />}
                    <div>
                      {op}
                      <small>{events[i]?.note}</small>
                    </div>
                    <div className="grow" />
                    {events[i] && events[i].ms + "ms"}
                  </button>
                ))}
                <div className="grow" />
                {run?.error && <pre>{run.error}</pre>}
                {run?.vision && (
                  <p>
                    Local VLM · ({Math.round(run.vision.x)},{" "}
                    {Math.round(run.vision.y)}) · {run.vision.ms}ms ·{" "}
                    {run.vision.tokens} tokens
                  </p>
                )}
                {run?.usage?.model && (
                  <p>
                    {run.usage.model} · {run.usage.tokens} tokens ·{" "}
                    {run.usage.ms}ms · ≈ ${run.usage.estimate}
                  </p>
                )}
                {status === "approval" && (
                  <b>{t("Approve write?", "Разрешить запись?")}</b>
                )}
                {controls[status]?.map((x) => (
                  <button
                    key={x}
                    className="primary"
                    onClick={() =>
                      api("runs/" + id + "/" + x, {}).catch((e) => E(e.message))
                    }
                  >
                    {x}
                  </button>
                ))}
                {run?.csv && (
                  <a
                    download="result.csv"
                    href={
                      "data:text/csv;charset=utf-8," +
                      encodeURIComponent(run.csv)
                    }
                  >
                    ↓ CSV
                  </a>
                )}
                {run && (
                  <a download="report.json" href={"/api/runs/" + id}>
                    ↓ {t("Export report", "Скачать отчёт")}
                  </a>
                )}
              </div>
            </div>
          ) : page === 2 ? (
            <div className="card">
              {picker}
              <p>
                {t(
                  "Add checks before the final step. Select edges and press Delete to rewire. Versions are local.",
                  "Добавляйте проверки перед последним шагом. Delete удаляет выделенные связи. Версии хранятся в браузере.",
                )}
              </p>
              {cfg && (
                <Graph key={scenario} plan={cfg.plans[scenario]} run={start} />
              )}
            </div>
          ) : page === 6 ? (
            <>
              <Metrics data={results} ru={ru} />
              <p>Deterministic Demo · Chromium · python bench.py</p>
              <a href="/api/benchmarks">JSON ↗</a>
            </>
          ) : page === 4 ? (
            <div className="card">
              <h3>
                lab.test · {t("Only local fixtures", "Только локальные данные")}
              </h3>
              <p>
                Save / Sheet →{" "}
                {t("Approval required", "Требуется подтверждение")}
              </p>
              {list
                .filter((r) =>
                  ["running", "paused", "approval", "queued"].includes(
                    r.status,
                  ),
                )
                .map((r) => (
                  <button
                    key={r.id}
                    onClick={() =>
                      api("runs/" + r.id + "/stop", {}).catch((e) =>
                        E(e.message),
                      )
                    }
                  >
                    Stop {r.scenario} {r.id.slice(0, 8)}
                  </button>
                ))}
            </div>
          ) : page === 5 ? (
            <div className="card">
              <h3>{t("Local operator guide", "Руководство оператора")}</h3>
              <p>
                {t(
                  "Select Catalog research and run. Inspect the DOM at each checkpoint. CRM requires approval before writing. Local AI selects a template and price. Only the local test site is accessible. Do not enter secrets.",
                  "Выберите каталог и запустите агента. Проверяйте DOM на каждом шаге. CRM требует подтверждения. Локальная модель выбирает шаблон и цену. Доступен только тестовый сайт. Не вводите секреты.",
                )}
              </p>
              <a href="/about/">NEXUS ↗</a>
              <a href="/docs">
                OpenAPI <ArrowUpRight />
              </a>
              <a href="/api/traces">OpenTelemetry ↗</a>
              <a href="/metrics">
                Prometheus <ArrowUpRight />
              </a>
            </div>
          ) : (
            <>
              {page === 1 && <Metrics data={list} ru={ru} />}
              <h3>
                {list.filter((x) => x.status === "success").length} /{" "}
                {list.length}{" "}
                {t("successful · latest 50", "успешных · последние 50")}
              </h3>
              <input
                placeholder={t("Search", "Поиск")}
                value={search}
                onChange={(e) => Q(e.target.value)}
              />
              {list
                .filter((x) => JSON.stringify(x).includes(search))
                .map((r) => (
                  <button key={r.id} className="row" onClick={() => view(r.id)}>
                    {new Date(r.created * 1000).toLocaleString()} · {r.scenario}{" "}
                    <div className="grow" />
                    {r.elapsed}s <code>{r.status}</code>
                    <ChevronRight />
                  </button>
                ))}
            </>
          )}
        </article>
      </section>
    </main>
  );
}
