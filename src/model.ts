
export const specialties = [
  { id: 'frontend', name: 'Frontend-разработчик' },
  { id: 'python-backend', name: 'Python backend-разработчик' },
  { id: 'data-analyst', name: 'Аналитик данных' },
] as const;
export const catalog = ['HTML', 'CSS', 'JavaScript', 'TypeScript', 'React', 'Git', 'Python', 'FastAPI', 'SQL', 'PostgreSQL', 'Pandas', 'NumPy', 'Docker', 'Linux', 'REST API', 'Алгоритмы', 'Структуры данных', 'Тестирование', 'Статистика', 'Визуализация данных'];
export const levels = ['Отсутствует', 'Базовый', 'Средний', 'Продвинутый'];
export type Skill = { id: string; name: string; level: number };
export type Profile = { specialty: string; skills: Skill[] };
export const storageKey = 'student-profile:v1';
export const emptyProfile: Profile = { specialty: '', skills: [] };
export function normalize(value: string) { return value.trim().replace(/\s+/g, ' ').normalize('NFKC'); }
export function skillError(name: string, skills: Skill[]) {
  const value = normalize(name);
  if (!value) return 'Введите навык';
  if (value.length > 60) return 'Не более 60 символов';
  if (/[\u0000-\u001f\u007f]/.test(value)) return 'Уберите специальные символы';
  if (skills.some(s => normalize(s.name).toLocaleLowerCase('ru') === value.toLocaleLowerCase('ru'))) return 'Навык уже добавлен';
  return '';
}
export function isProfile(value: unknown): value is Profile {
  if (!value || typeof value !== 'object') return false;
  const p = value as Profile;
  if (typeof p.specialty !== 'string' || (p.specialty !== '' && !specialties.some(s => s.id === p.specialty)) || !Array.isArray(p.skills)) return false;
  const seen: Skill[] = [];
  const ids = new Set<string>();
  for (const skill of p.skills) {
    if (!skill || typeof skill.id !== 'string' || !skill.id || ids.has(skill.id) || typeof skill.name !== 'string' || skillError(skill.name, seen) || !Number.isInteger(skill.level) || skill.level < 0 || skill.level > 3) return false;
    seen.push(skill); ids.add(skill.id);
  }
  return true;
}
export function profileError(profile: Profile) {
  if (!specialties.some(s => s.id === profile.specialty)) return 'Выберите направление';
  if (!profile.skills.length) return 'Добавьте хотя бы один навык';
  if (!isProfile(profile)) return 'Проверьте навыки и уровни';
  return '';
}


