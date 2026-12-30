import { useEffect, useState, useRef } from "react";
import { createRoot } from "react-dom/client";
import {
  ArrowUpRight,
  Route,
  Network,
  BriefcaseBusiness,
  Plus,
  X,
  Check,
  Search,
  ChevronDown,
  GraduationCap,
  ArrowRight,
  CircleHelp,
  BookOpen,
} from "lucide-react";
import { api, levels, initial, Catalog, Job, Plan, Scores } from "./model";
import { Graph } from "./Graph";
import "./styles.css";

const tabs = ["Карта навыков", "Маршрут", "Вакансии"];
function Workspace({ c }: { c: Catalog }) {
  const [start] = useState(() => initial(c));
  const [role, setRole] = useState(start.role),
    [scores, setScores] = useState<Scores>(start.scores);
  const profile = useRef(start.id),
    last = useRef(""),
    queue = useRef(Promise.resolve());
  const [tab, setTab] = useState(0),
    [plan, setPlan] = useState<Plan>(),
    [error, setError] = useState(""),
    [retry, refresh] = useState(0);
  const [pick, setPick] = useState<number | null>(null),
    [query, search] = useState(""),
    dialog = useRef<HTMLDialogElement>(null);
  const [job, setJob] = useState<Job>(),
    [data, setData] = useState<{ items: Job[]; unavailable: string[] }>(),
    [jobError, fail] = useState(false),
    [term, filter] = useState(""),
    [country, setCountry] = useState(""),
    [limit, setLimit] = useState(24),
    [all, showAll] = useState(false);
  const [previous, setPrevious] = useState<string>();
  const [saving, setSaving] = useState(true);
  useEffect(() => {
    let current = true;
    setSaving(true);
    setError("");
    localStorage.setItem(
      "roadmap:v2",
      JSON.stringify({ id: profile.current, scores, code: role.code }),
    );
    const timer = setTimeout(() => {
      queue.current = queue.current.then(async () => {
        if (!current) return;
        try {
          const skills = Object.entries(scores).map(([id, level]) => ({
            skill_id: +id,
            level,
          }));
          const body = JSON.stringify(skills);
          if (last.current !== body) {
            if (profile.current) {
              try {
                await api("profiles/" + profile.current, { skills }, "PUT");
              } catch (e) {
                if ((e as Error).message === "Профиль не найден")
                  profile.current = 0;
                else throw e;
              }
            }
            if (!profile.current)
              profile.current = (
                await api<{ id: number }>("profiles", { skills })
              ).id;
            last.current = body;
          }
          if (!current) return;
          localStorage.setItem(
            "roadmap:v2",
            JSON.stringify({ id: profile.current, scores, code: role.code }),
          );
          const result = await api<Plan>("plan", {
            profile_id: profile.current,
            specialty_id: role.id,
            focus: job?.skills,
          });
          if (current) setPlan(result);
        } catch (e) {
          if (current)
            setError(
              e instanceof TypeError
                ? "Сервер недоступен"
                : (e as Error).message,
            );
        } finally {
          if (current) setSaving(false);
        }
      });
    }, 120);
    return () => {
      current = false;
      clearTimeout(timer);
    };
  }, [role, scores, job, retry]);
  function loadJobs() {
    fail(false);
    setData(undefined);
    api<{ items: Job[]; unavailable: string[] }>("jobs")
      .then(setData)
      .catch(() => fail(true));
  }
  useEffect(() => {
    if (tab === 2 && !data) loadJobs();
  }, [tab]);
  function open(id: number) {
    search("");
    setPick(id);
    dialog.current?.showModal();
  }
  function change(id: number, level: number) {
    setScores({ ...scores, [id]: level });
  }
  function remove(id: number) {
    const next = { ...scores };
    delete next[id];
    setScores(next);
  }
  const target = plan?.target ?? role.needs;
  const ids = [
    ...new Set([
      ...Object.keys(target).map(Number),

      ...Object.keys(scores).map(Number),
    ]),
  ];
  const count = Object.keys(target).length,
    done = count - (plan?.steps.length ?? count);
  const timed = [...new Set(plan?.steps.flatMap((step) => step.materials))]
    .map((id) => c.materials[id]?.hours)
    .filter((hours): hours is number => !!hours);
  const minutes = Math.round(timed.reduce((a, b) => a + b, 0) * 60);
  const locations = (j: Job) =>
    j.countries?.length ? j.countries : ["Страна не указана"];
  const russian = (j: Job) => locations(j).includes("Россия");
  const countries = [...new Set(data?.items.flatMap(locations))].sort((a, b) =>
    a === "Россия" ? -1 : b === "Россия" ? 1 : a.localeCompare(b, "ru"),
  );
  useEffect(() => setLimit(24), [country, term, role, all, data]);
  const jobs = (data?.items ?? []).filter(
    (j) =>
      (!country || country === "all" || locations(j).includes(country)) &&
      [j.title, j.company, ...j.skills.map((id) => c.skills[id])]
        .join(" ")
        .toLowerCase()
        .includes(term.toLowerCase().trim()),
  );
  const relevant = jobs.filter(
    (j) =>
      j.roles.includes(role.code) ||
      j.skills.filter((i) => role.needs[i]).length >= 2,
  );
  const rank = (j: Job) =>
    (j.roles.includes(role.code) ? 10 : 0) +
    j.skills.filter((i) => role.needs[i]).length +
    j.skills.filter((i) => (scores[i] || 0) >= (role.needs[i] || 1)).length /
      j.skills.length;
  const ranked = (all ? jobs : relevant).sort(
    (a, b) => Number(russian(b)) - Number(russian(a)) || rank(b) - rank(a),
  );
  const localCount = ranked.filter(russian).length;
  const pool =
    country || !localCount
      ? ranked
      : ranked.slice(0, localCount + Math.floor((localCount * 2) / 3));
  const results = pool.slice(0, limit);
  const choices = Object.keys(c.skills)
    .map(Number)
    .filter(
      (i) =>
        !(i in scores) &&
        c.skills[i].toLowerCase().includes(query.toLowerCase().trim()),
    );
  return (
    <main>
      <div className="top">
        <h1>Карта развития</h1>
        <label className="select">
          <GraduationCap />
          <select
            aria-label="Специальность"
            value={role.code}
            onChange={(e) => {
              if (e.target.value === role.code) return;
              setPrevious(role.name);
              setRole(c.roles.find((x) => x.code === e.target.value)!);
              setJob(undefined);
              setPlan(undefined);
              showAll(false);
              filter("");
            }}
          >
            {c.roles.map((r) => (
              <option key={r.code} value={r.code}>
                {r.name}
              </option>
            ))}
          </select>
          <ChevronDown />
        </label>
      </div>
      {previous && !job && plan && (
        <div className="focus">
          <span>
            {previous} → {role.name} · Подходят {done} из {count} навыков
          </span>
          <button
            aria-label="Скрыть переход"
            onClick={() => setPrevious(undefined)}
          >
            <X />
          </button>
        </div>
      )}
      {job && (
        <div className="focus">
          <BriefcaseBusiness />
          {job.title} · {job.company}
          <button
            onClick={() => {
              setPlan(undefined);
              setJob(undefined);
            }}
            title="Вернуться к специальности"
          >
            <X />
          </button>
        </div>
      )}
      {error && (
        <div className="focus" role="alert">
          {error}
          <button onClick={() => refresh(retry + 1)}>Повторить</button>
        </div>
      )}
      <div className="layout">
        <aside>
          <div className="row">
            <h2>Мои навыки</h2>
            <button
              className="help"
              title="Шкала навыков"
              onClick={() => open(-1)}
            >
              <CircleHelp />
            </button>
            <button className="add" onClick={() => open(0)}>
              <Plus />
              Добавить
            </button>
          </div>
          <div className="labels">
            <span>Навык</span>
            <span>Мой уровень</span>
          </div>
          <div className="skills">
            {ids.map((id) => (
              <div className="skill" key={id}>
                <button className="name" onClick={() => open(id)}>
                  {c.skills[id]}
                </button>
                <div className="scale">
                  {levels.map((label, n) => (
                    <button
                      key={n}
                      title={label}
                      aria-label={c.skills[id] + " · " + label}
                      aria-pressed={(scores[id] ?? 0) === n}
                      onClick={() => change(id, n)}
                    >
                      {n}
                    </button>
                  ))}
                </div>
                <button
                  className="clear"
                  title={"Удалить " + c.skills[id]}
                  disabled={!(id in scores)}
                  onClick={() => remove(id)}
                >
                  <X />
                </button>
              </div>
            ))}
          </div>
          <div className="summary">
            <div className="row">
              <span>Освоено навыков</span>
              <b>
                {done} из {count}
              </b>
            </div>
            <progress max={count || 1} value={done} />
          </div>
          <button
            className="primary"
            disabled={saving || !!error}
            onClick={() => {
              setTab(tab === 1 ? 0 : 1);
              document
                .querySelector("section")
                ?.scrollIntoView({ block: "nearest" });
            }}
          >
            {tab === 1 ? "Показать карту" : "Открыть маршрут"}
            <ArrowRight />
          </button>
        </aside>
        <section>
          <nav>
            {[Network, Route, BriefcaseBusiness].map((Icon, i) => (
              <button
                key={i}
                aria-pressed={tab === i}
                onClick={() => setTab(i)}
              >
                <Icon />
                {tabs[i]}
              </button>
            ))}
          </nav>
          {tab === 0 && (
            <Graph c={c} scores={scores} target={target} edit={open} />
          )}
          {tab === 1 && (
            <div className="panel" key="route">
              {minutes > 0 && (
                <small>
                  Материалы с указанной длительностью · {minutes} мин
                </small>
              )}
              {!plan ? (
                <p>{error || "Расчёт маршрута…"}</p>
              ) : !plan.steps.length ? (
                <p>Все требования выполнены</p>
              ) : (
                plan.steps.map((step, index) => (
                  <article key={step.id}>
                    <div className="number">{index + 1}</div>
                    <div className="detail">
                      <h3>{c.skills[step.id]}</h3>
                      <small>
                        Уровень {scores[step.id] || 0} → {target[step.id]} ·{" "}
                        {step.base
                          ? "Базовое требование"
                          : ["", "Низкий", "Средний", "Высокий"][
                              step.priority
                            ] + " приоритет"}
                      </small>
                      {step.materials.map((m) => {
                        const item = c.materials[m];
                        return (
                          <a
                            key={m}
                            href={item.url}
                            target="_blank"
                            rel="noreferrer"
                          >
                            <BookOpen />
                            {item.title} · {item.lang.toUpperCase()}
                            {item.hours
                              ? " · " + Math.round(item.hours * 60) + " мин"
                              : ""}
                            <ArrowUpRight />
                          </a>
                        );
                      })}
                    </div>
                    <button
                      className="complete"
                      disabled={saving || !!error}
                      onClick={() => change(step.id, target[step.id])}
                      title={"Освоено до уровня " + target[step.id]}
                    >
                      <Check />
                      Освоено
                    </button>
                  </article>
                ))
              )}
            </div>
          )}
          {tab === 2 && (
            <div className="panel" key="jobs">
              <div className="jobfilters">
                <label className="search">
                  <Search />
                  <input
                    placeholder="Вакансия, компания или навык"
                    value={term}
                    onChange={(e) => filter(e.target.value)}
                  />
                </label>
                <select
                  aria-label="Страна"
                  value={country}
                  onChange={(e) => setCountry(e.target.value)}
                >
                  <option value="">Сначала Россия</option>
                  <option value="all">Все страны</option>
                  {countries.map((name) => (
                    <option key={name}>{name}</option>
                  ))}
                </select>
              </div>
              <div className="switch">
                {["По специальности", "Все вакансии"].map((t, i) => (
                  <button
                    key={t}
                    aria-pressed={all === !!i}
                    onClick={() => showAll(!!i)}
                  >
                    {t}
                  </button>
                ))}
              </div>
              {jobError || !!data?.unavailable.length ? (
                <p>
                  Часть источников недоступна.{" "}
                  <button onClick={loadJobs}>Повторить</button>
                </p>
              ) : !data ? (
                <p>Загружаем вакансии…</p>
              ) : null}
              {data && !results.length && (
                <p>
                  Совпадений нет.{" "}
                  {!all && (
                    <button onClick={() => showAll(true)}>Все вакансии</button>
                  )}
                </p>
              )}
              {results.map((j) => (
                <article key={j.url}>
                  <div className="detail">
                    <h3>{j.title}</h3>
                    <small>
                      {[
                        j.company,
                        j.location,
                        ...locations(j).filter(
                          (name) => !j.location?.includes(name),
                        ),
                      ]
                        .filter(Boolean)
                        .join(" · ")}
                    </small>
                    <small>
                      Совпадает навыков:{" "}
                      {
                        j.skills.filter(
                          (i) => (scores[i] || 0) >= (role.needs[i] || 1),
                        ).length
                      }{" "}
                      из {j.skills.length}
                    </small>
                    <div className="tags">
                      {j.skills.map((i) => (
                        <span
                          className={
                            (scores[i] || 0) >= (role.needs[i] || 1)
                              ? "yes"
                              : ""
                          }
                          key={i}
                        >
                          {c.skills[i]}
                        </span>
                      ))}
                    </div>
                    <div className="row">
                      <a href={j.url} target="_blank" rel="noreferrer">
                        {j.source}
                        <ArrowUpRight />
                      </a>
                      <button
                        className="add"
                        onClick={() => {
                          if (job !== j) {
                            setJob(j);
                            setPlan(undefined);
                          }
                          setTab(1);
                          document
                            .querySelector("section")
                            ?.scrollIntoView({ block: "start" });
                        }}
                      >
                        Построить маршрут
                        <ArrowRight />
                      </button>
                    </div>
                  </div>
                </article>
              ))}
              {results.length < pool.length && (
                <button className="more" onClick={() => setLimit(limit + 24)}>
                  Показать ещё · {pool.length - results.length}
                </button>
              )}
              {data &&
                results.length === pool.length &&
                pool.length < ranked.length && (
                  <button className="more" onClick={() => setCountry("all")}>
                    Показать все страны
                  </button>
                )}
              {data && results.length > 0 && (
                <small>
                  Навыки из описаний. Уровни взяты из каталога, для
                  дополнительных навыков принят уровень 1.
                </small>
              )}
            </div>
          )}
        </section>
      </div>
      <dialog
        ref={dialog}
        onClose={() => setPick(null)}
        onClick={(e) => {
          if (e.target === e.currentTarget) dialog.current?.close();
        }}
      >
        <div className="modal">
          <div className="row">
            <h2>
              {pick === -1
                ? "Уровни навыков"
                : pick
                  ? c.skills[pick]
                  : "Добавить навык"}
            </h2>
            <button
              aria-label="Закрыть"
              onClick={() => dialog.current?.close()}
            >
              <X />
            </button>
          </div>
          {pick === 0 ? (
            <>
              <label className="search">
                <Search />
                <input
                  ref={(el) => {
                    if (el) el.focus();
                  }}
                  placeholder="Название навыка"
                  value={query}
                  onChange={(e) => search(e.target.value)}
                />
              </label>
              {choices.length ? (
                choices.map((i) => (
                  <button className="choice" key={i} onClick={() => setPick(i)}>
                    {c.skills[i]}
                    <Plus />
                  </button>
                ))
              ) : (
                <p>Нет новых навыков</p>
              )}
            </>
          ) : (
            <>
              {pick && pick > 0 && target[pick] && (
                <p>Требуется уровень {target[pick]}</p>
              )}
              {levels.map((label, n) => (
                <button
                  key={n}
                  className="choice"
                  disabled={pick === -1}
                  onClick={() => {
                    if (pick && pick > 0) {
                      change(pick, n);
                      dialog.current?.close();
                    }
                  }}
                >
                  {n} · {label}
                  {pick && pick > 0 && (scores[pick] ?? 0) === n && <Check />}
                </button>
              ))}
            </>
          )}
        </div>
      </dialog>
    </main>
  );
}
const root = createRoot(document.getElementById("root")!);
function boot() {
  root.render(<p>Загрузка…</p>);
  api<Catalog>("catalog")
    .then((c) => root.render(<Workspace c={c} />))
    .catch(() =>
      root.render(
        <p>
          Сервер недоступен. <button onClick={boot}>Повторить</button>
        </p>,
      ),
    );
}
boot();
