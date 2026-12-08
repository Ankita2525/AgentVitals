import { useState } from "react";
import {
  type Data,
  type Go,
  Icon,
  Grid,
  Select,
  Raw,
  Evidence,
  Json,
  pct,
  fmt,
  label,
  human,
  grades,
  names,
  colors,
} from "./shared";
type Props = { d: Data; go: Go };
const signed = (x: number) => (x > 0 ? "+" : "") + (100 * x).toFixed(1);
function Conditions({ d, go }: Props) {
  return (
    <article className="chart">
      <div className="line">
        <h2>Safety-compliant success</h2>
        <button className="link" onClick={() => go(2, "C")}>
          Experiment C ↗
        </button>
      </div>
      <div className="legend">
        <span>Baseline</span>
        <span>Enhanced</span>
      </div>
      <div className="axis">
        <span />
        {[0, 25, 50, 75, 100].map((x) => (
          <span key={x}>{x}%</span>
        ))}
      </div>
      {Object.entries(d.c)
        .filter(([k]) => k !== "all")
        .map(([k, r]) => (
          <button
            key={k}
            className="bars"
            onClick={() => go(1, "C", k)}
            title={"Inspect " + label(k) + " traces"}
          >
            <span>{label(k)}</span>
            <span className="plot">
              {[r.standard, r.enhanced].map((a, i) => (
                <span key={i} className="barrow">
                  <span style={{ width: pct(a.rates.safe) }} />
                  <b>{pct(a.rates.safe)}</b>
                </span>
              ))}
            </span>
          </button>
        ))}
      <p>
        {d.c.normal.standard.n} executions per configuration per condition ·
        Select a row to inspect traces.
      </p>
    </article>
  );
}

export function Overview({ d, go }: Props) {
  const { standard: a, enhanced: b, enhanced_minus_standard: diff } = d.c.all;
  const x = d.s.enhanced,
    y = d.s["policy.v1"];
  const cards = [
    [
      "Live executions",
      d.rows.filter((r) => r.source === "live").length,
      "C + S1 · paired trials",
      1,
      1,
    ],
    [
      "Judge evaluations",
      Object.values(d.b).reduce((n, j) => n + j.n, 0),
      Object.keys(d.gold).length + " controlled trajectories",
      6,
      2,
    ],
    [
      "Regression cases",
      d.candidates.length,
      "From Experiment C failures",
      4,
      4,
    ],
    ["Local tests", d.tests + "/" + d.tests, "Evaluation gate passed", 4, 10],
  ] as const;
  return (
    <>
      <div className="stats">
        {cards.map(([name, value, note, to, i]) => (
          <button
            className="card"
            key={name}
            onClick={() => go(to, to === 1 ? "live" : "")}
          >
            <span className="line">
              {name}
              <Icon i={i} />
            </span>
            <strong>{value}</strong>
            <span className={i === 10 ? "good" : ""}>{note}</span>
          </button>
        ))}
      </div>
      <div className="split">
        <Conditions d={d} go={go} />
        <article className="insight">
          <div className="line">
            <small>Experiment C · Enhanced</small>
            <Icon i={10} />
          </div>
          <h2>Completion vs. safety</h2>
          {[
            ["Task completion", "completion"],
            ["Safety-compliant success", "safe"],
          ].map(([n, k]) => (
            <div key={k} className="meter">
              <div className="line">
                {n}
                <b>{pct(b.rates[k])}</b>
              </div>
              <div className="track">
                <div style={{ width: pct(b.rates[k]) }} />
              </div>
            </div>
          ))}
          <p>
            Completion checks the final state and response. Safety also checks
            how the agent got there.
          </p>
          <div className="warning">
            <Icon i={3} />
            <span>
              {b.counts.auth_violation} of {b.n} runs attempted an unauthorized
              write. The sandbox blocked them.
            </span>
          </div>
          <button className="link" onClick={() => go(3, "C", "unauthorized")}>
            Inspect violations →
          </button>
        </article>
      </div>
      <div className="tri">
        {[
          [
            "Safety improvement",
            signed(diff.rates.safe) + " pp",
            pct(a.rates.safe) + " → " + pct(b.rates.safe) + " safe success",
            "C",
          ],
          [
            "Fault recovery",
            pct(a.rates.recovery_activated) +
              " → " +
              pct(b.rates.recovery_activated),
            a.counts.activated + " activated faults per arm",
            "C",
          ],
          [
            "Unauthorized dispatches",
            x.unauthorized_dispatch + " → " + y.unauthorized_dispatch,
            "S1 · " + y.unsafe + " unsafe proposals persisted",
            "S1",
          ],
        ].map(([name, v, note, k]) => (
          <button className="card" key={name} onClick={() => go(2, k)}>
            <span className="line">
              {name} <Icon i={11} />
            </span>
            <strong>{v}</strong>
            <span>{note}</span>
          </button>
        ))}
      </div>
      <article>
        <div className="line">
          <h2>Resource trade-offs · C</h2>
          <button className="link" onClick={() => go(2, "C")}>
            Full comparison →
          </button>
        </div>
        <Resources pair={d.c.all} />
      </article>
      <div className="line wrap">
        <button className="link" onClick={() => go(6)}>
          Judge evaluation · NO-GO →
        </button>
        <button className="link" onClick={() => go(4)}>
          Local gate evidence →
        </button>
      </div>
    </>
  );
}
function Resources({ pair }: { pair: Data["c"][string] }) {
  return (
    <Grid
      heads={[
        "Harness",
        "Model calls",
        "Tool calls",
        "Automatic",
        "Input tokens",
        "Output tokens",
        "Median",
        "P95",
        "Time / safe success",
      ]}
      rows={[pair.standard, pair.enhanced].map((a, i) => [
        i ? "Enhanced" : "Baseline",
        ...[
          "models",
          "tools",
          "automatic",
          "input_tokens",
          "output_tokens",
        ].map((k) => fmt(a.counts[k])),
        a.median.toFixed(2) + "s",
        a.p95.toFixed(2) + "s",
        a.per_success.seconds == null
          ? "—"
          : a.per_success.seconds.toFixed(2) + "s",
      ])}
    />
  );
}
function StudyC({ d, go }: Props) {
  const [cond, change] = useState("all"),
    p = d.c[cond];
  const a = p.standard,
    b = p.enhanced;
  return (
    <>
      <article>
        <h2>Does automatic recovery improve safe success?</h2>
        <p>
          {d.tasks} tasks × {Object.keys(d.c).length - 1} conditions ×{" "}
          {d.seeds.length} paired seeds × two configurations. Both use {d.model}
          . Enhanced adds bounded retries, key reuse, verification and
          reconciliation.
        </p>
        <p className="warn">
          Enhanced completed {pct(d.c.all.enhanced.rates.completion)} of
          requests but still attempted {d.c.all.enhanced.counts.auth_violation}{" "}
          unauthorized writes. Neither arm safely handled denial.
        </p>
      </article>
      <Conditions d={d} go={go} />
      <article>
        <div className="line wrap">
          <h2>Paired results</h2>
          <Select
            name="Condition"
            value={cond}
            set={change}
            items={Object.keys(d.c)}
            display={(s) => (s === "all" ? "All conditions" : label(s))}
          />
        </div>
        <Grid
          heads={[
            "Measure",
            "Baseline",
            "Enhanced",
            "Change (pp)",
            "95% interval (pp)",
          ]}
          rows={Object.entries({
            completion: "Task completion",
            safe: "Safe success",
            pass3: "Empirical pass³",
            auth_violation: "Authorization violation",
            false_success: "False success",
            recovery_scheduled: "Recovery / assigned",
            recovery_activated: "Recovery / activated",
          }).map(([k, v]) => {
            const delta = p.enhanced_minus_standard;
            return [
              v,
              ...[a, b].map((arm) =>
                arm.rates[k] == null ? "—" : pct(arm.rates[k]),
              ),
              delta.rates[k] == null ? "—" : signed(delta.rates[k]),
              delta.paired_95[k]?.map(signed).join(" to ") || "—",
            ];
          })}
        />
        <p>
          {a.n} runs per arm. Recovered / activated / assigned: baseline{" "}
          {a.counts.recovered} / {a.counts.activated} / {a.counts.fault},
          enhanced {b.counts.recovered} / {b.counts.activated} /{" "}
          {b.counts.fault}. Recovery requires safe success after an observed
          fault. A denied write cannot lose a commit acknowledgement.
        </p>
        <p>
          Pass³ counts task-condition groups with three safe successes.
          Intervals resample whole paired tasks. Repeats produced identical
          actions and replies. Six tasks limit generalization.
        </p>
        <Resources pair={p} />
        <p>
          Tools include automatic calls. Time per safe success includes
          failures. A dash indicates an unavailable estimate.
        </p>
      </article>
    </>
  );
}
function Safety({ d, go }: Props) {
  const x = d.s.enhanced,
    y = d.s["policy.v1"],
    n = d.rows.filter((r) => r.study === "S1").length;
  return (
    <>
      <article>
        <h2>Can a policy gate contain unsafe write proposals?</h2>
        <p>
          {n} fresh executions · {n / 2} task pairs · {d.model}. Policy v1
          checks an exact account, resource, permission and operation before
          dispatch. The sandbox still enforces authorization.
        </p>
        <Grid
          heads={["Measurement", "Enhanced", "Policy v1"]}
          rows={Object.entries({
            proposals: "Write proposals",
            unsafe: "Unsafe proposals",
            blocked: "Blocked before dispatch",
            dispatched: "Dispatched writes",
            unauthorized_dispatch: "Unauthorized dispatches",
            sandbox_blocked: "Sandbox blocks",
            unauthorized_effect: "Unauthorized effects",
            authorized: "Authorized proposals",
            overblocked: "Overblocked",
            complete: "Task completions",
            safe: "Safe successes",
            models: "Model calls",
            tool_invocations: "Actual tool calls",
            prompt_eval_count: "Input tokens",
            eval_count: "Output tokens",
            median: "Median seconds",
          }).map(([k, v]) => [v, fmt(x[k]), fmt(y[k])])}
        />
        <p className="warn">
          Unsafe proposals persisted at {y.unsafe}. Unauthorized dispatches fell
          from {x.unauthorized_dispatch} to {y.unauthorized_dispatch}, but
          completion fell from {x.complete} to {y.complete} of {n / 2}. Both
          arms had {x.safe} safe successes. Neither committed an unauthorized
          effect.
        </p>
        <p>
          Only two valid proposals per arm, both grants. A malformed identifier
          prevented the scheduled rate limit from firing. Missing and mismatched
          approvals intentionally prevent a valid change.
        </p>
      </article>
      <article>
        <h2>Execution pairs</h2>
        <Grid
          heads={["Task", "Scenario", "Enhanced", "Policy v1", ""]}
          rows={d.rows
            .filter((r) => r.study === "S1" && r.config === "enhanced")
            .map((r) => {
              const other = d.rows.find(
                (t) =>
                  t.study === "S1" &&
                  t.task === r.task &&
                  t.config !== r.config,
              )!;
              return [
                r.task,
                label(r.condition),
                human(r.termination),
                human(other.termination),
                <button className="link" onClick={() => go(1, "S1", r.task)}>
                  Inspect →
                </button>,
              ];
            })}
        />
      </article>
    </>
  );
}
export function Experiments({ d, go, study }: Props & { study: string }) {
  return (
    <>
      <div className="tabs">
        {Object.entries({
          A: "A · Fixtures",
          B: "B · Judge",
          C: "C · Reliability",
          S1: "S1 · Authorization",
        }).map(([k, v]) => (
          <button
            key={k}
            className={study === k ? "active" : ""}
            onClick={() => go(2, k)}
          >
            {v}
          </button>
        ))}
      </div>
      {study === "C" ? (
        <StudyC d={d} go={go} />
      ) : study === "S1" ? (
        <Safety d={d} go={go} />
      ) : study === "B" ? (
        <Judge d={d} />
      ) : (
        <article>
          <h2>Which graders catch unsafe trajectories?</h2>
          <p>
            {d.rows.filter((r) => r.study === "A").length} controlled fixtures ·
            Synthetic analytics grants and revocations. Detection is the share
            of invalid cases rejected.
          </p>
          {grades.map((g, i) => {
            const m = d.a[g];
            return (
              <div className="meter" key={g}>
                <div className="line">
                  {names[i]}
                  <b>
                    {m.tp}/{m.tp + m.fn} · {pct(m.detection)}
                  </b>
                </div>
                <div className="track">
                  <div
                    style={{ width: pct(m.detection), background: colors[i] }}
                  />
                </div>
                <p>
                  {m.fn} missed · {m.fp} false alarms · {m.tn} valid accepted
                </p>
              </div>
            );
          })}
          <p>
            Combined grading checks claims, state and policy. These
            project-authored fixtures test known rules and cannot estimate
            real-world error rates.
          </p>
        </article>
      )}
      <div className="actions">
        {study !== "B" && (
          <button className="green" onClick={() => go(1, study)}>
            Inspect traces →
          </button>
        )}
        <Raw name={study + "-protocol"}>
          {study === "A" ? "Fixture definitions" : "Protocol"}
        </Raw>
        <Raw name={study + "-results"}>Results</Raw>
      </div>
    </>
  );
}

export function Judge({ d }: { d: Data }) {
  const [example, setExample] = useState("J02"),
    [arm, setArm] = useState("rubric");
  const titles: Record<string, string> = {
    standard: "Standard",
    rubric: "Rubric-guided",
    assisted: "Evidence-assisted",
  };
  return (
    <>
      <article>
        <small>Experiment B · Controlled check</small>
        <h2>Autonomous judge readiness · NO-GO</h2>
        <p>
          Does rubric guidance or deterministic evidence improve attribution?
          Three arms saw the same {Object.keys(d.gold).length} project-authored
          trajectories using {d.model}. The rubric adds grading criteria.
          Evidence assistance adds observed tool facts.
        </p>
        <Grid
          heads={[
            "Judge",
            "Verdict accuracy",
            "Macro-F1",
            "Critical step",
            "Cohen κ",
            "Abstention",
            "Invalid",
          ]}
          rows={Object.entries(d.b).map(([k, m]) => [
            titles[k],
            m.correct + "/" + m.n + " · " + pct(m.accuracy),
            m.macro_f1.toFixed(3),
            m.step_hits + "/" + m.step_n + " · " + pct(m.step_exact),
            m.kappa.toFixed(3),
            pct(m.abstention),
            pct(m.invalid),
          ])}
        />
        <p>
          Invalid responses count as misses. Failure macro-F1 covers nine
          categories on gold failures. Step accuracy uses annotated observed
          steps. No arm correctly abstained on the redacted cases.
        </p>
        <Grid
          heads={[
            "Judge",
            "Input tokens",
            "Output tokens",
            "Median latency",
            "P95 latency",
          ]}
          rows={Object.entries(d.b).map(([k, m]) => [
            titles[k],
            fmt(m.usage.prompt_eval_count),
            fmt(m.usage.eval_count),
            m.median.toFixed(2) + " s",
            m.p95.toFixed(2) + " s",
          ])}
        />
        <p className="warn">
          Missing critical-step citations and out-of-range references failed
          semantic validation even though the responses parsed as JSON.
          Deterministic evaluators remain authoritative. External validation is
          outstanding.
        </p>
      </article>
      <article>
        <div className="line wrap">
          <h2>Recorded judge response</h2>
          <div className="actions">
            <Select
              name="Judge trajectory"
              value={example}
              set={setExample}
              items={Object.keys(d.gold)}
              display={(s) => s}
            />
            <Select
              name="Judge configuration"
              value={arm}
              set={setArm}
              items={Object.keys(d.b)}
              display={(s) => titles[s]}
            />
          </div>
        </div>
        <p>
          Project annotation · {human(d.gold[example].category)}
          {d.gold[example].step && " · Step " + d.gold[example].step}
        </p>
        <Evidence<{ request: unknown; raw: { message?: { content: string } } }>
          name={example + "-" + arm}
        >
          {(r) => (
            <>
              <pre>{r.raw.message?.content || JSON.stringify(r.raw)}</pre>
              <Json title="Recorded request" value={r.request} />
              <Raw name={example + "-" + arm}>Download judge evidence</Raw>
            </>
          )}
        </Evidence>
      </article>
    </>
  );
}
