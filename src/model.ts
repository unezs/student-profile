export const levels = ["Отсутствует", "Базовый", "Средний", "Продвинутый"];
export type Scores = Record<number, number>;
export type Role = { id: number; name: string; code: string; needs: Scores };
export type Catalog = {
  roles: Role[];
  skills: Record<number, string>;
  edges: number[][];
  materials: Record<
    number,
    { url: string; title: string; lang: string; hours: number | null }
  >;
};
export type Job = {
  title: string;
  company: string;
  source: string;
  countries: string[];
  location: string;
  url: string;
  skills: number[];
  roles: string[];
};
export type Plan = {
  target: Scores;
  steps: { id: number; priority: number; base: boolean; materials: number[] }[];
};
export async function api<T>(
  path: string,
  data?: unknown,
  method = "POST",
): Promise<T> {
  const res = await fetch(
    "/api/v1/" + path,
    data
      ? {
          method,
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(data),
        }
      : {},
  );
  if (!res.ok)
    throw new Error(
      res.status === 409
        ? "Обнаружен цикл в связях навыков"
        : res.status === 404
          ? "Профиль не найден"
          : "Не удалось получить данные",
    );
  return res.json();
}
export function initial(c: Catalog) {
  let scores: Scores = {},
    role = c.roles[0],
    id = 0;
  try {
    const cached = JSON.parse(localStorage.getItem("roadmap:v2") || "null");
    const old = JSON.parse(
      localStorage.getItem("student-profile:v1") || "null",
    );
    role =
      c.roles.find((x) => x.code === (cached?.code ?? old?.specialty)) ?? role;
    if (cached) {
      id = cached.id;
      scores = cached.scores;
    } else
      for (const skill of old?.skills ?? []) {
        const key = Object.keys(c.skills).find(
          (i) => c.skills[+i].toLowerCase() === skill.name.toLowerCase(),
        );
        if (key) scores[+key] = skill.level;
      }
  } catch {}
  scores = Object.fromEntries(
    Object.entries(scores || {}).filter(
      ([k, v]) => c.skills[+k] && Number.isInteger(v) && v >= 0 && v <= 3,
    ),
  );
  return { scores, role, id };
}
