---
name: jest-testing
description: "Jest matchers, mocking, async, React Testing Library and snapshots, plus anti-patterns. Use when writing or reviewing Jest tests in a JS/TS project that actually uses Jest. Reference only on this VM today — no Jest suite exists here yet."
tags: [2. Dev discipline, vm, KEEP, imported]
---

# Jest Testing

## How a call travels (the one route)

The route is law: `system/TOOL_CRIB.md` §0 (live: gate `channels/channel_law`).

- **Typed work** goes through the MCP gate: `tools_find` → `tools_help` → `tools_run` (id, e.g.
  `bin.pw-run`). Every script that lands in `bin/` or `tools/` is registered automatically.
- **Free-form shell** goes direct by job class: `ws_exec` for structured/bulk, `om-ssh` for
  root, interactive or huge stdin. The gate never proxies an arbitrary command.
- **Device work** goes through `device_queue` — the VM never dials the phone.

> **Status on this VM (checked 2026-12-10): no Jest suite exists.**
> `rg --files $HQ_ROOT/../.. -g 'jest.config*'` → 0 files; `*.test.ts*` → 0;
> no `package.json` declares a `jest` dependency. The 105 `*.test.*` files
> under `$HQ_ROOT/../..` are all `node:test` (`.test.mjs`/`.js`), e.g.
> `npm test` → `node --test --test-concurrency=1 "test/*.test.mjs"` in
> `apps/reno-planner-app/template`. Everything below is a **reference** for
> the first project that adopts Jest, not a runnable-here recipe.

## Where it runs here

- **Device (iSH/phone): scratch only** — read/draft here. Never clone a repo
  into `/var/minis/workspace`; never install Jest/deps just to try this skill.
- **VM (`$HQ_ROOT`, via `ws_exec`/`om-ssh`):** the repo, its
  real test suites, tools and network. A Jest command runs only inside a
  project that already declares Jest — on the VM today that is none of them;
  run the suite that project actually has (`npm test`) instead.

## Jest vs `tdd` — when to use which

| Skill | Owns | Use when |
|---|---|---|
| `tdd` | The red-green loop: what a good test is, where tests go, mocking discipline | Building/fixing anything test-first, any framework |
| `jest-testing` (this) | Jest mechanics: matchers, `jest.mock`, fake timers, RTL, snapshots | The project already runs Jest and you need its API |
| `dev-verification-gate` | Evidence before any "it passes" claim | Before reporting completion, any framework |

Start with `tdd` for the loop, drop to this skill for Jest syntax, close
with `dev-verification-gate`. Do not use Jest idioms in a `node:test` suite:
`expect`/`jest.fn` do not exist there — use `node:assert/strict` (see the
reno-planner template tests).

## Core Patterns

### Matchers

```javascript
expect(value).toBe(exact);                 // === strict
expect(value).toEqual(object);             // deep equality
expect(value).toBeTruthy();
expect(value).toBeNull();
expect(value).toBeGreaterThan(3);
expect(value).toBeCloseTo(0.3, 5);
expect(str).toMatch(/regex/);
expect(arr).toContain(item);
expect(arr).toHaveLength(3);
expect(obj).toHaveProperty('name');
expect(obj).toMatchObject({ name: 'Alice' });
expect(() => fn()).toThrow(CustomError);
```

### Mocking

```javascript
const mockFn = jest.fn();
mockFn.mockReturnValue(42);
mockFn.mockResolvedValue({ data: 'test' });
expect(mockFn).toHaveBeenCalledWith('arg1');
expect(mockFn).toHaveBeenCalledTimes(1);

jest.mock('./api', () => ({
  fetchUsers: jest.fn().mockResolvedValue([{ name: 'Alice' }]),
}));

const spy = jest.spyOn(console, 'log').mockImplementation();
expect(spy).toHaveBeenCalledWith('expected');
spy.mockRestore();

jest.useFakeTimers();
jest.advanceTimersByTime(1000);
jest.useRealTimers();
```

### Async Testing

```javascript
test('fetches users', async () => {
  const users = await fetchUsers();
  expect(users).toHaveLength(3);
});

test('rejects with error', () => {
  return expect(fetchBadData()).rejects.toThrow('not found');
});
```

### React Testing Library

```javascript
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import '@testing-library/jest-dom';

test('submits login form', async () => {
  const onSubmit = jest.fn();
  render(<LoginForm onSubmit={onSubmit} />);
  fireEvent.change(screen.getByLabelText('Email'),
    { target: { value: 'user@test.com' } });
  fireEvent.click(screen.getByRole('button', { name: /login/i }));
  await waitFor(() => {
    expect(onSubmit).toHaveBeenCalledWith({ email: 'user@test.com' });
  });
});
```

### Snapshots

```javascript
expect(tree).toMatchSnapshot();   // update deliberately, review the diff
```

## Commands

Only in a project that declares Jest (none on this VM yet):

| Task | Command |
|---|---|
| Run all | `npx jest` |
| One file / one test | `npx jest tests/calc.test.js` / `test.only(...)` while debugging |
| Coverage | `npx jest --coverage` |
| Update snapshots | `npx jest --updateSnapshot` |

On this VM today, run what exists: `npm test` in the project root
(e.g. the reno-planner template's `node --test ... "test/*.test.mjs"`).

## Anti-Patterns

| Bad | Good | Why |
|---|---|---|
| `expect(x === y).toBe(true)` | `expect(x).toBe(y)` | Better errors |
| No `await` on async test | Always `await` / return the promise | Swallows failures, false green |
| Snapshot everything | Snapshot rendered UI, assert logic | Snapshot fatigue hides regressions |
| `test.only` committed | Remove before handoff | Silently skips the rest of the suite |
| Mocking the unit under test | Mock only its collaborators | Green tests, broken code |

## Deep Patterns

`references/playbook.md` (production config, mocking deep dive, `test.each`,
custom matchers, RTL/hooks, API testing, CI gates, debugging table) and
`references/advanced-patterns.md` carry the long form. Read them when the
one-screen patterns above are not enough.
