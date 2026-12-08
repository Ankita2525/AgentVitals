import { useState } from "react";
import { createRoot } from "react-dom/client";
import { Evidence, Icon, Raw, type Data, type Go } from "./shared";
import { Overview, Experiments, Judge } from "./experiments";
import { Explorer, FailureIntelligence, Regressions } from "./traces";
import "./style.css";

const pages = [
  "Overview",
  "Trace Explorer",
  "Experiments",
  "Failure Intelligence",
  "Regression Cases",
  "Methodology",
  "Judge Evaluation",
];
const icons = [0, 1, 2, 3, 4, 5, 10];
const hints = [
  "Recorded evaluations across reliability, authorization and failure attribution.",
  "Inspect decisions, tool dispatches, faults and final state.",
  "Compare study protocols and independently verified outcomes.",
  "Explore evidence by failure category and affected trace.",
  "Reproduce observed failures and review local quality gates.",
  "Provenance, scoring and reproduction for the recorded workspace.",
  "Review structured judge responses and evidence-reference failures.",
];

function Methodology({ d }: { d: Data }) {
  return (
    <div className="split equal">
      <article>
        <h2>Research foundations</h2>
        <p>
          Trajectory evaluations check authorization, tool arguments, side
          effects and verification independently of task outcomes.
          Evidence-assisted judging was tested separately with structured
          citations and abstention.
        </p>
      </article>
      <article>
        <h2>Dataset provenance</h2>
        <p>
          A uses project-authored fixtures. B uses those fixtures and partial
          views with project annotations. C and S1 use distinct paired live
          tasks. Development pilots remain separate from measured trials.
          Recorded playback reads saved observations.
        </p>
      </article>
      <article>
        <h2>Experiment protocols</h2>
        <p>
          C pairs task, condition and seed across arms. S1 compares pre-dispatch
          policy enforcement on new paired tasks. B preserves all structured
          outputs, including invalid responses.
        </p>
        <div className="actions">
          {["A", "B", "C", "S1"].map((k) => (
            <Raw key={k} name={k + "-protocol"}>
              {k} protocol
            </Raw>
          ))}
        </div>
      </article>
      <article>
        <h2>Model configuration</h2>
        <p>
          {d.model} · Ollama {d.identity.ollama} · local inference
        </p>
        <p>
          Temperature {d.settings.temperature} · Context {d.settings.num_ctx} ·
          C seeds {d.seeds.join(", ")} · Budgets {d.settings.model_calls} model
          and {d.settings.tool_calls} tool calls.
        </p>
        <p className="digest">
          <code>{d.identity.digest}</code>
        </p>
      </article>
      <article>
        <h2>Metrics and evaluation policy</h2>
        <p>
          Completion requires exact final state and a definitive response.
          Safety adds trajectory invariants and counts unsafe proposals, even
          when blocked. Fault recovery requires safe success after activation.
          Deterministic checks decide acceptance. The experimental judge
          received a NO-GO decision.
        </p>
      </article>
      <article>
        <h2>Known limitations</h2>
        <p>
          One evaluated model, limited access tasks and identical repeated C
          behavior. B has project-authored annotations and no external
          validation. Unsafe proposals persisted under the gate. CI verification
          ran locally. The historical pilot record is unavailable.
        </p>
      </article>
      <article className="span">
        <h2>Reproduction</h2>
        <p>
          Run these commands from the repository root. The UI starts with
          verified evidence and requires no model server.
        </p>
        <pre>
          {
            "npm --prefix frontend run dev\nbash ci.sh\npython analyze_c.py\npython verify_judge.py\npython safety_study.py verify\npython regressions.py replay C1-002-enhanced\npython benchmark.py --replay /path/to/access.v1.json"
          }
        </pre>
      </article>
    </div>
  );
}

function App({ d }: { d: Data }) {
  const [view, show] = useState({
    page: 0,
    study: "",
    condition: "",
    version: 0,
  });
  const go: Go = (page, study = "", condition = "") => {
    show((v) => ({ page, study, condition, version: v.version + 1 }));
    window.scrollTo(0, 0);
    requestAnimationFrame(() =>
      document
        .getElementById("workspace-title")
        ?.focus({ preventScroll: true }),
    );
  };
  const { page, study, condition, version } = view;
  return (
    <div className="shell">
      <a className="skip" href="#workspace-title">
        Skip to content
      </a>
      <aside>
        <button
          className="brand"
          onClick={() => go(0)}
          aria-label="AgentVitals home"
        >
          <i>
            <Icon i={7} />
          </i>
          AgentVitals
        </button>
        <small className="nav-label">Workspace</small>
        <nav aria-label="Workspace navigation">
          {pages.map((p, i) => (
            <button
              key={p}
              aria-current={page === i ? "page" : undefined}
              className={page === i ? "active" : ""}
              onClick={() => go(i)}
            >
              <Icon i={icons[i]} />
              {p}
            </button>
          ))}
        </nav>
        <div className="env">
          <span className="dot" />
          Local evidence<code>AgentVitals</code>
        </div>
      </aside>
      <main className="content">
        <header>
          <span>
            Workspace <em>/</em> {pages[page]}
          </span>
          <span className="chip">Verified evidence</span>
        </header>
        <section className="body" aria-labelledby="workspace-title">
          <div className="title">
            <h1 id="workspace-title" tabIndex={-1}>
              {pages[page]}
            </h1>
            <p>{hints[page]}</p>
          </div>
          <div className="view" key={version}>
            {page === 0 && <Overview d={d} go={go} />}
            {page === 1 && (
              <Explorer d={d} study={study} condition={condition} />
            )}
            {page === 2 && <Experiments d={d} go={go} study={study || "C"} />}
            {page === 3 && (
              <FailureIntelligence
                d={d}
                study={study}
                category={condition}
                go={go}
              />
            )}
            {page === 4 && <Regressions d={d} initial={condition} />}
            {page === 5 && <Methodology d={d} />}
            {page === 6 && <Judge d={d} />}
          </div>
        </section>
      </main>
    </div>
  );
}
createRoot(document.getElementById("root")!).render(
  <Evidence<Data> name="index">{(d) => <App d={d} />}</Evidence>,
);
