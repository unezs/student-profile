
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { isProfile, skillError, profileError } from '../src/model.ts';
const skill = { id: '1', name: 'React', level: 2 };
test('Пустое имя, дубликаты и длинное имя', () => {
  assert.ok(skillError('  ', [])); assert.ok(skillError(' REACT ', [skill]));
  assert.ok(skillError('x'.repeat(61), [])); assert.equal(skillError('TypeScript', [skill]), '');
});
test('Уровни 0–3 и проверка повреждённых данных', () => {
  for (const level of [0,1,2,3]) assert.equal(isProfile({specialty:'frontend',skills:[{...skill,level}]}), true);
  for (const level of [-1,4,1.5,'2',null]) assert.equal(isProfile({specialty:'frontend',skills:[{...skill,level}]}), false);
  assert.equal(isProfile({specialty:'unknown',skills:[]}), false);
  assert.equal(isProfile({specialty:'frontend',skills:[skill,skill]}), false);
  assert.equal(isProfile(null), false);
});
test('Для сохранения нужны направление и навык', () => {
  assert.ok(profileError({specialty:'',skills:[skill]})); assert.ok(profileError({specialty:'frontend',skills:[]}));
  assert.equal(profileError({specialty:'frontend',skills:[skill]}), '');
});

