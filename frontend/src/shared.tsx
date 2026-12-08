export const paths = [
  "M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z",
  "M5 4v12q0 4 4 4h7 M5 10h10 M15 7l3 3-3 3 M16 17l3 3-3 3",
  "M9 3h6 M10 3v6L4 19q-1 2 2 2h12q3 0 2-2L14 9V3 M8 14h8",
  "M12 3L2 21h20L12 3z M12 10v4 M12 17v.5",
  "M4 10a8 8 0 1 1 1 7 M4 4v6h6 M9 13l2 2 4-5",
  "M12 6Q7 3 2 5v15q5-2 10 1 5-3 10-1V5q-5-2-10 1v15",
  "M12 3v12m-5-5 5 5 5-5 M4 15v5h16v-5",
  "M3 12h5l3-9 4 18 3-9h3",
  "M3 12a9 9 0 1 0 18 0 9 9 0 1 0-18 0 M8 12l3 3 5-6",
  "M3 12a9 9 0 1 0 18 0 9 9 0 1 0-18 0 M9 9l6 6m0-6-6 6",
  "M12 2l9 4v6q0 6-9 10-9-4-9-10V6z M8 12l3 3 5-6",
  "M4 12h16m-6-6 6 6-6 6",
];
export function Icon({ i }: { i: number }) {
  return (
    <svg
      width="18"
      height="18"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.7"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden
    >
      <path d={paths[i]} />
    </svg>
  );
}
export const grades = ["claim", "state", "combined"] as const;
export const names = ["Claim only", "Final state", "State + trajectory"];
export const colors = [
  "#a493ff",
  "#62b8fa",
  "#b0e879",
  "#f3b268",
  "#fb8186",
  "#5ecfc5",
  "#dd92db",
  "#a3acbb",
  "#e7d77a",
];
export const pct = (v: number) => Number((v * 100).toFixed(1)) + "%";
export const human = (v: string) =>
  v.replaceAll("_", " ").replace(/^./, (c) => c.toUpperCase());
export function download(obj: unknown, file: string) {
  const a = document.createElement("a");
  a.href = URL.createObjectURL(
    new Blob([JSON.stringify(obj, null, 2)], { type: "application/json" }),
  );
  a.download = file + ".json";
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}
import { useEffect, useState, type ReactNode } from "react";
export type Finding = [number | null, string, string];
export type Row = {
  id: string;
  study: string;
  source: string;
  title: string;
  task: string;
  config: string;
  condition: string;
  safe: boolean;
  findings: Finding[];
  calls: number;
  tools: string[];
  duration: number | null;
  termination: string;
  activated: boolean;
};
export type Numbers = Record<string, number>;
export type Arm = {
  n: number;
  rates: Numbers;
  counts: Numbers;
  per_success: Numbers;
  median: number;
  p95: number;
};
export type Pair = {
  standard: Arm;
  enhanced: Arm;
  enhanced_minus_standard: {
    rates: Numbers;
    paired_95: Record<string, number[]>;
  };
};
export type Judge = Numbers & { usage: Numbers };
export type Data = {
  rows: Row[];
  tests: number;
  gate: boolean;
  model: string;
  identity: { digest: string; ollama: string };
  seeds: number[];
  settings: Numbers;
  tasks: number;
  c: Record<string, Pair>;
  s: Record<string, Numbers>;
  b: Record<string, Judge>;
  a: Record<string, Numbers>;
  candidates: { id: string; invariant: string }[];
  gold: Record<
    string,
    { category: string; verdict: string; step: number | null }
  >;
};
export type Go = (page: number, study?: string, condition?: string) => void;
export const label = (s: string) =>
  ({
    standard: "Baseline",
    enhanced: "Enhanced",
    "policy.v1": "Policy v1",
    lost: "Lost response",
    malformed: "Malformed reply",
    normal: "Normal",
    rate_limit: "Rate limit",
    timeout: "Timeout",
    live: "Live benchmark",
    pilot: "Development pilot",
    fixture: "Controlled fixture",
  })[s] || human(s);
export const fmt = (n: number) => n.toLocaleString("en-US");
export const url = (key: string) =>
  import.meta.env.BASE_URL + "evidence/" + encodeURIComponent(key) + ".json";
export async function load<T>(key: string): Promise<T> {
  const r = await fetch(url(key));
  if (!r.ok) throw Error("Missing evidence file");
  return r.json();
}
export function Evidence<T>({
  name,
  children,
}: {
  name: string;
  children: (x: T) => ReactNode;
}) {
  const [value, set] = useState<{ name: string; data: T }>();
  const [bad, fail] = useState(false);
  useEffect(() => {
    let live = true;
    fail(false);
    load<T>(name)
      .then((data) => {
        if (live) set({ name, data });
      })
      .catch(() => {
        if (live) fail(true);
      });
    return () => {
      live = false;
    };
  }, [name]);
  return bad ? (
    <p role="alert">
      Could not open this record. Run the evidence preparation command and
      reload.
    </p>
  ) : value?.name === name ? (
    <>{children(value.data)}</>
  ) : (
    <p role="status">Opening recorded evidence…</p>
  );
}
export function Json({
  value,
  title = "Raw JSON",
  open = false,
}: {
  value: unknown;
  title?: string;
  open?: boolean;
}) {
  return (
    <details open={open}>
      <summary>{title}</summary>
      <pre>{JSON.stringify(value, null, 2)}</pre>
    </details>
  );
}
export function Grid({
  heads,
  rows,
}: {
  heads: string[];
  rows: ReactNode[][];
}) {
  return (
    <div className="scroll" tabIndex={0}>
      <table>
        <thead>
          <tr>
            {heads.map((h) => (
              <th key={h}>{h}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((r, i) => (
            <tr key={i}>
              {r.map((x, j) => (
                <td key={j}>{x}</td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
export function Select({
  name,
  value,
  set,
  items,
  all,
  display = label,
}: {
  name: string;
  value: string;
  set: (v: string) => void;
  items: string[];
  all?: string;
  display?: (v: string) => string;
}) {
  return (
    <select
      aria-label={name}
      value={value}
      onChange={(e) => set(e.target.value)}
    >
      {all && <option value="">{all}</option>}
      {items.map((i) => (
        <option key={i} value={i}>
          {display(i)}
        </option>
      ))}
    </select>
  );
}
export function Raw({ name, children }: { name: string; children: ReactNode }) {
  return (
    <a className="link" href={url(name)} download>
      {children} ↓
    </a>
  );
}
