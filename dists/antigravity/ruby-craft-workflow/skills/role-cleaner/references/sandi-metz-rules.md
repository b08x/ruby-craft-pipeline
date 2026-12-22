# Sandi Metz's Four Rules for Ruby

## 1. Classes Can Be No Longer Than 100 Lines of Code

- **Signal:** A class exceeding 100 lines usually violates the Single Responsibility Principle (describing it requires "and" or "or").
- **Refactors:**
  - Extract cohesive domain concepts into small POROs or `Data.define` value objects.
  - Separate formatting/serialization, persistence mapping, and policy decisions into collaborators injected via `initialize`.
- **RuboCop cop:** `Metrics/ClassLength` (`Max: 100`).

## 2. Methods Can Be No Longer Than 5 Lines of Code

- **Signal:** Long methods mix abstraction altitudes (orchestration mixed with string formatting, SQL, or branching).
- **Refactors:**
  - Apply **Composed Method**: keep the top-level method as a readable sequence of intention-revealing helper calls.
  - Order extracted private helpers **breadth-first by abstraction altitude** (see `skills/ruby/references/method_ordering.md`).
  - Use guard clauses and endless methods (`def foo = ...`) for crisp one-liners.
- **RuboCop cop:** `Metrics/MethodLength` (`Max: 5` or project threshold).

## 3. Pass No More Than 4 Parameters Into a Method

- **Signal:** Long parameter lists indicate missing domain abstractions (primitive obsession) or coupled callers.
- **Refactors:**
  - Group cohesive parameters into a `Data.define` or `Dry::Struct` value object.
  - Use keyword arguments (`def initialize(repo:, clock: Time)`) to eliminate positional coupling.
- **RuboCop cop:** `Metrics/ParameterLists` (`Max: 4`).

## 4. Controllers / Route Handlers Can Instantiate Only One Object

- **Signal:** Roda routes, Sinatra handlers, or Rails controllers assembling multiple services, queries, and presenters leak domain orchestration into the HTTP layer.
- **Refactors:**
  - Introduce a single Facade, Presenter, or Use-Case / Service object that coordinates collaborators behind one public message.
  - Keep the route block focused solely on parsing input, invoking the single entry point, and mapping the `Result` to an HTTP response.

## Exception Heuristic

Before keeping a violation, ask: *"Does extracting this reduce the cost of change (TRUE: Transparent, Reasonable, Usable, Exemplary), or does it create indirection for its own sake?"* If extraction harms clarity, keep the simpler code and document the rationale.
