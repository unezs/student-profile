
import React, { useRef, useState } from 'react';
import { createRoot } from 'react-dom/client';
import { catalog, emptyProfile, isProfile, levels, normalize, profileError, skillError, specialties, storageKey } from './model';
import type { Profile } from './model';
import './styles.css';

function Icon({ kind }: { kind: 'plus' | 'close' | 'check' | 'arrow' }) {
  const paths = { plus: 'M12 5v14M5 12h14', close: 'm6 6 12 12M18 6 6 18', check: 'm5 12 4 4L19 6', arrow: 'M5 12h14m-6-6 6 6-6 6' };
  return <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d={paths[kind]} /></svg>;
}
function load(): { profile: Profile; error: string } {
  try {
    const raw = localStorage.getItem(storageKey);
    if (!raw) return { profile: emptyProfile, error: '' };
    const data: unknown = JSON.parse(raw);
    if (!isProfile(data)) return { profile: emptyProfile, error: 'Сохранённый профиль повреждён. Заполните его заново.' };
    return { profile: data, error: '' };
  } catch { return { profile: emptyProfile, error: 'Не удалось прочитать сохранённый профиль.' }; }
}
function App() {
  const [initial] = useState(load);
  const [profile, setProfile] = useState<Profile>(initial.profile);
  const [name, setName] = useState('');
  const [level, setLevel] = useState(1);
  const [inputError, setInputError] = useState('');
  const [error, setError] = useState(initial.error);
  const [saved, setSaved] = useState(false);
  const [notice, setNotice] = useState('');
  const input = useRef<HTMLInputElement>(null);
  const direction = useRef<HTMLSelectElement>(null);
  const suggestions = catalog.filter(item => !profile.skills.some(s => s.name.toLowerCase() === item.toLowerCase()));
  function change(next: Profile) { setProfile(next); setSaved(false); setError(''); setNotice(''); }
  function add(event: React.FormEvent) {
    event.preventDefault();
    const message = skillError(name, profile.skills);
    setInputError(message);
    if (message) { input.current?.focus(); return; }
    change({ ...profile, skills: [...profile.skills, { id: crypto.randomUUID(), name: normalize(name), level }] });
    setName(''); setNotice('Навык добавлен'); input.current?.focus();
  }
  function save() {
    if (name.trim()) { setInputError('Добавьте навык кнопкой + или очистите поле'); input.current?.focus(); return; }
    const message = profileError(profile); setError(message);
    if (message) { if (!profile.specialty) direction.current?.focus(); else input.current?.focus(); return; }
    try { localStorage.setItem(storageKey, JSON.stringify(profile)); setSaved(true); setNotice('Профиль сохранён'); }
    catch { setSaved(false); setError('Не удалось сохранить. Проверьте доступ к хранилищу браузера.'); }
  }
  return <div className="app">
    <main>
      <div className="heading"><div><p className="eyebrow">Мой профиль</p><h1>Навыки и направление</h1></div><span className="avatar" aria-hidden="true"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5"><circle cx="12" cy="8" r="3.5"/><path d="M5 21v-2a7 7 0 0 1 14 0v2"/></svg></span></div>
      <section className="direction" aria-labelledby="direction-title"><label id="direction-title" htmlFor="specialty">Направление</label><select ref={direction} id="specialty" value={profile.specialty} aria-invalid={error === 'Выберите направление'} onChange={e => change({ ...profile, specialty: e.target.value })}><option value="" disabled>Выберите направление</option>{specialties.map(s => <option value={s.id} key={s.id}>{s.name}</option>)}</select></section>
      <section className="skills" aria-labelledby="skills-title">
        <div className="section-heading"><h2 id="skills-title">Мои навыки</h2><span className="count">{profile.skills.length}</span></div>
        <form onSubmit={add} noValidate>
          <div className="add-row"><div className="skill-field"><label className="sr-only" htmlFor="skill-name">Название навыка</label><input ref={input} id="skill-name" list="skill-options" placeholder="Добавить навык" value={name} maxLength={100} autoComplete="off" aria-invalid={!!inputError} aria-describedby={inputError ? 'skill-error' : undefined} onChange={e => { setName(e.target.value); setInputError(''); setSaved(false); setNotice(''); }}/><datalist id="skill-options">{suggestions.map(s => <option key={s} value={s}/>)}</datalist></div><label className="sr-only" htmlFor="new-level">Уровень нового навыка</label><select id="new-level" value={level} onChange={e => setLevel(Number(e.target.value))}>{levels.map((l,i) => <option value={i} key={i}>{i} - {l}</option>)}</select><button type="submit" className="add-button" aria-label="Добавить навык"><Icon kind="plus"/></button></div>
          {inputError && <p id="skill-error" className="error" role="alert">{inputError}</p>}
        </form>
        {profile.skills.length > 0 ? <div className="skill-list">{profile.skills.map(skill => <div className="skill-row" key={skill.id}><span className="skill-name">{skill.name}</span><label className="sr-only" htmlFor={'level-' + skill.id}>Уровень: {skill.name}</label><select id={'level-' + skill.id} value={skill.level} onChange={e => change({ ...profile, skills: profile.skills.map(s => s.id === skill.id ? { ...s, level: Number(e.target.value) } : s) })}>{levels.map((l,i) => <option value={i} key={i}>{i} - {l}</option>)}</select><button className="delete-button" aria-label={'Удалить ' + skill.name} onClick={() => { change({ ...profile, skills: profile.skills.filter(s => s.id !== skill.id) }); setNotice('Навык ' + skill.name + ' удалён'); }}><Icon kind="close"/></button></div>)}</div> : <div className="empty">Добавьте первый навык</div>}
        <div className="level-legend" aria-label="Шкала уровней">{levels.map((l,i) => <span key={i}><b>{i}</b>{l}</span>)}</div>
      </section>
      <footer className="actions"><div className="feedback">{error ? <p className="error" role="alert">{error}</p> : saved ? <span className="saved"><Icon kind="check"/>Сохранено</span> : null}</div><button type="button" className="save-button" onClick={save}>{saved ? 'Сохранено' : 'Сохранить профиль'}<Icon kind={saved ? 'check' : 'arrow'}/></button></footer>
      <span className="sr-only" role="status" aria-live="polite">{notice}</span>
    </main>
  </div>;
}
createRoot(document.getElementById('root')!).render(<React.StrictMode><App/></React.StrictMode>);


