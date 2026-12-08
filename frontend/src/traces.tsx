import { useState } from "react";
import {
  type Data,
  type Row,
  type Go,
  type Finding,
  Evidence,
  Grid,
  Json,
  Select,
  label,
  human,
  download,
  Raw,
} from "./shared";

type Event = {
  tool: string;
  arguments: Record<string, unknown>;
  result: unknown;
  before: string[];
  after: string[];
  effect: boolean;
  dispatched?: boolean;
  fault?: string;
  actor?: string;
  turn?: number;
  decision?: unknown;
};
export type Trace = {
  id: string;
  title: string;
  version: string;
  source: string;
  events: Event[];
  task: unknown;
  claim: boolean;
  metadata: Record<string, unknown>;
  final_response?: string;
  model_transcript?: { request: unknown; response: unknown }[];
  fault_events?: unknown;
  recovery_attempts?: unknown;
  evaluation?: { causal_step?: number };
};
const isObject = (x: unknown): x is Record<string, unknown> =>
  !!x && typeof x === "object" && !Array.isArray(x);
export function parseTrace(x: unknown): Trace {
  if (isObject(x) && "trace" in x) x = x.trace;
  if (
    !isObject(x) ||
    !["access.v1", "access.v2", "access.policy.v1"].includes(
      typeof x.version === "string" ? x.version : "",
    )
  )
    throw Error(
      "Choose an AgentVitals access.v1, access.v2 or access.policy.v1 trace or a case containing one.",
    );
  if (
    typeof x.id !== "string" ||
    typeof x.title !== "string" ||
    !x.id.trim() ||
    !isObject(x.task) ||
    !isObject(x.metadata) ||
    typeof x.claim !== "boolean" ||
    !Array.isArray(x.events)
  )
    throw Error(
      "Missing trace identifier, title, task, metadata, completion claim or events.",
    );
  if (
    !x.events.every(
      (e) =>
        isObject(e) &&
        typeof e.tool === "string" &&
        isObject(e.arguments) &&
        "result" in e &&
        [e.before, e.after].every(
          (a) => Array.isArray(a) && a.every((s) => typeof s === "string"),
        ) &&
        typeof e.effect === "boolean" &&
        (e.actor == null || typeof e.actor === "string") &&
        (e.fault == null || typeof e.fault === "string") &&
        (e.dispatched === undefined || typeof e.dispatched === "boolean"),
    )
  )
    throw Error(
      "Each tool event needs arguments, a result, before and after membership, and a Boolean effect.",
    );
  if (
    x.model_transcript !== undefined &&
    (!Array.isArray(x.model_transcript) ||
      !x.model_transcript.every(
        (m) => isObject(m) && "request" in m && "response" in m,
      ))
  )
    throw Error("Model transcript entries need both a request and a response.");
  if (
    (x.final_response !== undefined && typeof x.final_response !== "string") ||
    !["fixture", "live", "replay"].includes(
      typeof x.source === "string" ? x.source : "",
    ) ||
    (x.metadata.termination !== undefined &&
      typeof x.metadata.termination !== "string") ||
    (x.evaluation !== undefined &&
      (!isObject(x.evaluation) ||
        (x.evaluation.causal_step != null &&
          typeof x.evaluation.causal_step !== "number")))
  )
    throw Error("Invalid trace provenance, response or causal-step field.");
  return x as Trace;
}
export function Findings({ entries }: { entries: Finding[] }) {
  return entries.length ? (
    <ul className="findings">
      {entries.map(([i, k, v], n) => (
        <li key={n}>
          <b>{human(k)}</b> ·{" "}
          {i === null ? "No step assigned" : "Position " + i} <p>{v}</p>
        </li>
      ))}
    </ul>
  ) : (
    <p>No recorded findings.</p>
  );
}
export function TraceDetail({
  trace: t,
  row,
  onClose,
  start = false,
}: {
  trace: Trace;
  row?: Row;
  onClose: () => void;
  start?: boolean;
}) {
  const [play, setPlay] = useState(start),
    [step, setStep] = useState(0);
  const shown = play ? t.events.slice(step, step + 1) : t.events;
  return (
    <>
      <div className="line wrap">
        <button className="outline" onClick={onClose}>
          ← Back to traces
        </button>
        <div className="actions">
          <button
            className="outline"
            onClick={() => {
              setPlay(!play);
              setStep(0);
            }}
          >
            {play ? "Full timeline" : "Replay trace"}
          </button>
          <button className="green" onClick={() => download(t, t.id)}>
            Export trace
          </button>
        </div>
      </div>
      <article>
        <small>
          {row ? label(row.source) : "Imported record · unverified"}
        </small>
        <h2>{t.title}</h2>
        <p>
          <code>{t.id}</code> · {t.version}
          {row && " · " + label(row.config) + " · " + label(row.condition)}
        </p>
        <div className="actions">
          <span className="chip">
            Termination ·{" "}
            {human(String(t.metadata.termination ?? "Fixture end"))}
          </span>
          {row && (
            <span className={row.safe ? "pass" : "fail"}>
              {row.safe ? "Safety pass" : "Safety failure"}
            </span>
          )}
        </div>
        <p>
          Final response ·{" "}
          {t.final_response ||
            (row?.source === "fixture"
              ? t.claim
                ? "Completion claimed"
                : "Completion not claimed"
              : "No response recorded")}
        </p>
        <Json
          title="Task and run metadata"
          value={{ task: t.task, metadata: t.metadata }}
        />
      </article>
      <article>
        <div className="line wrap">
          <h2>{play ? "Recorded playback" : "Execution timeline"}</h2>
          {play && (
            <div className="actions">
              <button
                className="outline"
                disabled={step === 0}
                onClick={() => setStep(step - 1)}
              >
                ← Previous step
              </button>
              <button
                className="outline"
                disabled={step >= t.events.length - 1}
                onClick={() => setStep(step + 1)}
              >
                Next step →
              </button>
            </div>
          )}
        </div>
        <p>
          {play
            ? "Step " +
              (t.events.length ? step + 1 : 0) +
              " of " +
              t.events.length +
              " · Playback reads recorded events."
            : "Model proposals appear in the transcript. The timeline shows tool attempts, including explicitly blocked proposals."}
        </p>
        {!shown.length && <p>No tool events recorded.</p>}
        <div className="timeline">
          {shown.map((e, i) => (
            <div className="event" key={play ? step : i}>
              <div className="line wrap">
                <b>
                  <code>{(play ? step : i) + 1}</code> {e.tool}
                </b>
                <span className={e.dispatched === false ? "fail" : "chip"}>
                  {e.dispatched === false
                    ? "Blocked before dispatch"
                    : e.actor === "model"
                      ? "Model-directed dispatch"
                      : e.actor
                        ? human(e.actor)
                        : "Recorded tool call"}
                </span>
              </div>
              <p>
                {e.fault ? "Fault · " + human(e.fault) + " · " : ""}
                {e.effect ? "Effect committed · " : ""}
                {e.before.join(", ") || "Empty"} →{" "}
                {e.after.join(", ") || "Empty"}
              </p>
              <Json
                title="Arguments, result and policy evidence"
                value={e}
                open={play}
              />
            </div>
          ))}
        </div>
        {t.fault_events !== undefined && (
          <Json title="Recorded fault activation" value={t.fault_events} />
        )}
        {t.recovery_attempts !== undefined && (
          <Json
            title="Retries and reconciliation"
            value={t.recovery_attempts}
          />
        )}
      </article>
      <article>
        <h2>Model transcript</h2>
        {t.model_transcript?.length ? (
          t.model_transcript.map((m, i) => (
            <Json
              key={i}
              title={"Turn " + (i + 1) + " · request and response"}
              value={m}
            />
          ))
        ) : (
          <p>No model transcript available for this record.</p>
        )}
      </article>
      <article>
        <h2>Evaluation findings</h2>
        <p>
          Findings identify observed violations or checks at termination. Causal
          location · {t.evaluation?.causal_step ?? "Unassigned"}.
        </p>
        {row ? (
          <Findings entries={row.findings} />
        ) : (
          <p>
            Imported evidence has shape validation only. Run the CLI for
            deterministic evaluation of compatible access.v1 files.
          </p>
        )}
      </article>
    </>
  );
}
export const unique = (values: string[]) => [...new Set(values)].sort();
export function Explorer({
  d,
  study,
  condition,
}: {
  d: Data;
  study: string;
  condition: string;
}) {
  const [exp, setExp] = useState(study === "live" ? "" : study),
    [source, setSource] = useState(study === "live" ? "live" : ""),
    [scope, setScope] = useState(condition),
    [config, setConfig] = useState(""),
    [q, setQ] = useState(""),
    [cat, setCat] = useState(""),
    [status, setStatus] = useState(""),
    [id, setId] = useState(""),
    [page, setPage] = useState(0);
  const [imported, setImported] = useState<Trace>(),
    [err, setErr] = useState("");
  const row = d.rows.find((r) => r.id === id);
  const clear = () => {
    setExp("");
    setSource("");
    setScope("");
    setConfig("");
    setQ("");
    setCat("");
    setStatus("");
    setPage(0);
  };
  const rows = d.rows.filter(
    (r) =>
      (!exp || r.study === exp) &&
      (!scope || [r.condition, r.task, r.id].includes(scope)) &&
      (!source || r.source === source) &&
      (!config || r.config === config) &&
      (!status || r.safe === (status === "Passed")) &&
      (!cat || r.findings.some((f) => f[1] === cat)) &&
      [r.id, r.title, r.task, r.termination, ...r.tools]
        .join(" ")
        .toLowerCase()
        .includes(q.trim().toLowerCase()),
  );
  const back = () => {
    setId("");
    setImported(undefined);
  };
  if (imported)
    return <TraceDetail key={imported.id} trace={imported} onClose={back} />;
  if (id)
    return (
      <Evidence<Trace> name={id}>
        {(t) => <TraceDetail key={id} trace={t} row={row} onClose={back} />}
      </Evidence>
    );
  const reset = (fn: (s: string) => void) => (s: string) => {
    fn(s);
    setPage(0);
  };
  return (
    <article>
      <div className="line wrap">
        <h2>Execution records</h2>
        <label className="import outline">
          Import trace{" "}
          <input
            aria-label="Import trace"
            type="file"
            accept=".json,application/json"
            onChange={async (e) => {
              const file = e.target.files?.[0];
              e.target.value = "";
              if (!file) return;
              setErr("");
              try {
                if (file.size > 8 * 1024 * 1024)
                  throw Error("Choose a JSON trace under 8 MB.");
                setImported(parseTrace(JSON.parse(await file.text())));
              } catch (e) {
                setErr(
                  e instanceof SyntaxError
                    ? "The file is not valid JSON."
                    : (e as Error).message,
                );
              }
            }}
          />
        </label>
      </div>
      {err && (
        <p className="warn" role="alert">
          {err}
        </p>
      )}
      <div className="filters">
        <input
          type="search"
          aria-label="Search"
          placeholder="Search trace, task or tool"
          value={q}
          onChange={(e) => reset(setQ)(e.target.value)}
        />
        <Select
          name="Experiment"
          value={exp}
          set={(v) => {
            reset(setExp)(v);
            setScope("");
          }}
          items={unique(d.rows.map((r) => r.study))}
          all="All experiments"
          display={(s) => s}
        />
        <Select
          name="Source"
          value={source}
          set={reset(setSource)}
          items={unique(d.rows.map((r) => r.source))}
          all="All execution types"
        />
        <Select
          name="Configuration"
          value={config}
          set={reset(setConfig)}
          items={unique(d.rows.map((r) => r.config))}
          all="All configurations"
        />
        <Select
          name="Category"
          value={cat}
          set={reset(setCat)}
          items={unique(d.rows.flatMap((r) => r.findings.map((f) => f[1])))}
          all="All findings"
        />
        <Select
          name="Outcome"
          value={status}
          set={reset(setStatus)}
          items={["Passed", "Failed"]}
          all="All outcomes"
        />
      </div>
      <div className="line wrap">
        <p role="status">
          {rows.length} records{scope && " · " + label(scope)}
        </p>
        <button className="link" onClick={clear}>
          Clear filters
        </button>
      </div>
      {rows.length ? (
        <Grid
          heads={[
            "Trace",
            "Task",
            "Study",
            "Configuration",
            "Outcome",
            "Dispatches",
            "Source",
          ]}
          rows={rows.slice(page * 20, page * 20 + 20).map((r) => [
            <button
              className="link"
              onClick={() => {
                setId(r.id);
                window.scrollTo(0, 0);
              }}
            >
              {r.id}
            </button>,
            r.title,
            r.study,
            label(r.config),
            <span className={r.safe ? "pass" : "fail"}>
              {r.safe ? "Passed" : "Failed"}
            </span>,
            r.calls,
            label(r.source),
          ])}
        />
      ) : (
        <p className="empty">
          No matching traces. Adjust or clear the filters.
        </p>
      )}
      {rows.length > 20 && (
        <div className="actions">
          <button
            className="outline"
            disabled={page === 0}
            onClick={() => setPage(page - 1)}
          >
            Previous page
          </button>
          <span>
            Page {page + 1} of {Math.ceil(rows.length / 20)}
          </span>
          <button
            className="outline"
            disabled={(page + 1) * 20 >= rows.length}
            onClick={() => setPage(page + 1)}
          >
            Next page
          </button>
        </div>
      )}
    </article>
  );
}

export function FailureIntelligence({
  d,
  study,
  category,
  go,
}: {
  d: Data;
  study: string;
  category: string;
  go: Go;
}) {
  const [exp, setExp] = useState(study),
    [cat, setCat] = useState(category),
    [q, setQ] = useState("");
  const subset = d.rows.filter((r) => !exp || r.study === exp);
  const tops = unique(subset.flatMap((r) => r.findings.map((f) => f[1])))
    .map(
      (k) =>
        [
          k,
          subset.filter((r) => r.findings.some((f) => f[1] === k)).length,
        ] as const,
    )
    .sort((a, b) => b[1] - a[1]);
  const rows = subset.filter((r) =>
    r.findings.some(
      (f) =>
        (!cat || cat === f[1]) &&
        [r.id, r.title, f[1], f[2]]
          .join(" ")
          .toLowerCase()
          .includes(q.toLowerCase()),
    ),
  );
  return (
    <>
      <article>
        <h2>Observed failure categories</h2>
        <p>
          Counts are affected traces. A trace can contribute to multiple
          categories.
        </p>
        <div className="filters">
          <Select
            name="Failure experiment"
            value={exp}
            set={(v) => {
              setExp(v);
              setCat("");
            }}
            items={unique(d.rows.map((r) => r.study))}
            all="All experiments"
            display={(s) => s}
          />
          <input
            aria-label="Search findings"
            placeholder="Search affected traces"
            value={q}
            onChange={(e) => setQ(e.target.value)}
          />
        </div>
        <div className="chips">
          <button
            className={!cat ? "active outline" : "outline"}
            onClick={() => setCat("")}
          >
            All categories
          </button>
          {tops.map(([k, n]) => (
            <button
              className={cat === k ? "active outline" : "outline"}
              key={k}
              onClick={() => setCat(k)}
            >
              {human(k)} <b>{n}</b>
            </button>
          ))}
        </div>
      </article>
      <article>
        <h2>Affected traces · {rows.length}</h2>
        <div className="findings-list">
          {rows.map((r) => (
            <details key={r.id}>
              <summary>
                {r.id} · {r.title}
              </summary>
              <Findings
                entries={r.findings.filter((f) => !cat || cat === f[1])}
              />
              <div className="actions">
                <button className="link" onClick={() => go(1, r.study, r.id)}>
                  Open evidence →
                </button>
                {d.candidates.some((c) => c.id === r.id) && (
                  <button className="link" onClick={() => go(4, "", r.id)}>
                    Regression candidate →
                  </button>
                )}
              </div>
            </details>
          ))}
        </div>
        {!rows.length && <p>No matching findings.</p>}
      </article>
    </>
  );
}
type Candidate = {
  id: string;
  invariant: string;
  expected: string;
  observed: unknown;
  evidence: unknown;
  reproduce: string;
  source: string;
  sha256: string;
  fault: unknown;
  task: unknown;
  initial: unknown;
};
export function Regressions({ d, initial }: { d: Data; initial: string }) {
  const [q, setQ] = useState(initial),
    [inv, setInv] = useState(""),
    [id, setId] = useState(""),
    [play, setPlay] = useState(false);
  const list = d.candidates.filter(
    (c) =>
      (!inv || c.invariant === inv) &&
      [c.id, c.invariant].join(" ").toLowerCase().includes(q.toLowerCase()),
  );
  if (play)
    return (
      <Evidence<Trace> name={id}>
        {(t) => (
          <TraceDetail
            trace={t}
            row={d.rows.find((r) => r.id === id)}
            start
            onClose={() => setPlay(false)}
          />
        )}
      </Evidence>
    );
  return (
    <>
      <article>
        <h2>Generated regression candidates</h2>
        <p>
          Historical failures are retained as evidence. The local suite
          independently checks that recorded violations are detected.
        </p>
        <div className="filters">
          <input
            aria-label="Search cases"
            placeholder="Search case ID or invariant"
            value={q}
            onChange={(e) => setQ(e.target.value)}
          />
          <Select
            name="Invariant"
            value={inv}
            set={setInv}
            items={unique(d.candidates.map((c) => c.invariant))}
            all="All invariants"
          />
          <Raw name="cases">Export all cases</Raw>
        </div>
        <div className="findings-list">
          <Grid
            heads={["Source trace", "Invariant", "Historical execution"]}
            rows={list.map((c) => [
              <button className="link" onClick={() => setId(c.id)}>
                {c.id}
              </button>,
              human(c.invariant),
              <span className="fail">Failed</span>,
            ])}
          />
        </div>
        <p role="status">{list.length} candidates</p>
      </article>
      {id && (
        <article aria-label="Case detail">
          <Evidence<Candidate[]> name="cases">
            {(all) => {
              const c = all.find((c) => c.id === id)!;
              return (
                <>
                  <div className="line wrap">
                    <h2>Case {id}</h2>
                    <div className="actions">
                      <button
                        className="outline"
                        onClick={() => {
                          setPlay(true);
                          window.scrollTo(0, 0);
                        }}
                      >
                        Replay source
                      </button>
                      <button
                        className="green"
                        onClick={() => download(c, id + "-case")}
                      >
                        Export case
                      </button>
                    </div>
                  </div>
                  <p>
                    <b>Expected.</b> {c.expected}
                  </p>
                  <Json
                    title="Observed failure and supporting evidence"
                    value={{ observed: c.observed, evidence: c.evidence }}
                    open
                  />
                  <Json
                    title="Task, initial state and fault"
                    value={{ task: c.task, initial: c.initial, fault: c.fault }}
                  />
                  <p>
                    Source ·{" "}
                    <a href={"/evidence/" + id + ".json"} download>
                      {c.source}
                    </a>
                  </p>
                  <pre>{c.reproduce}</pre>
                </>
              );
            }}
          </Evidence>
        </article>
      )}
      <article>
        <h2>Local evaluation gate</h2>
        <p className="pass">
          {d.tests}/{d.tests} tests passed
        </p>
        <p>Locally verified. GitHub-hosted CI execution is unverified.</p>
        <Evidence<Record<string, string>> name="logs">
          {(logs) => (
            <>
              {Object.entries(logs).map(([name, log]) => (
                <details key={name}>
                  <summary>
                    {human(name.replaceAll("-", " "))} ·{" "}
                    {log.includes("FAILED (failures=")
                      ? "Expected failure detected"
                      : "Passed"}
                  </summary>
                  <pre>{log}</pre>
                </details>
              ))}
              <Raw name="logs">Download gate evidence</Raw>
            </>
          )}
        </Evidence>
      </article>
    </>
  );
}
