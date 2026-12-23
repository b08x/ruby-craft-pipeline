# OOD Philosophy for Ruby

The primary goal of OOD is to **reduce the cost of change** by ensuring code remains malleable in the face of uncertain future requirements.

## Tactical General Rules

1. **Naming:** Choose names that reflect business reality, not implementation. Use positive names (`active` not `not_deleted`). Prefer custom errors for business rules.
2. **Expressiveness:** Embrace Ruby's expressiveness, idioms, and community conventions.
3. **Ruby 3.x capabilities:** Pattern matching (`case/in`, `in`, `=>`), endless methods for simple one-liners, `Data.define` for immutable value objects, keyword arguments, and safe navigation (`&.`).
4. **Value objects over raw hashes:** Create small well-named value objects instead of passing around hashes as method return values.
5. **Minimal public surface:** Aggressively limit public methods. Expose a small, intuitive message-passing API to limit coupling.

## 1. Core Philosophy: Messaging and Distributed Process

Shift perspective from domain nouns to the **messages** (verbs) passing between objects:

- **Behavior over Data:** Depend on what an object *does* rather than what it *is*.
- **Distributed Process:** Process emerges through objects talking to objects rather than centralized god-objects.
- **Trust over Control:** Public interfaces ask for *what* the sender wants instead of telling the receiver *how* to behave.
- **Late Binding:** Hide internal state-process behind messages.

## 2. Judging Code Quality: The TRUE Heuristic

Evaluate every class and method against **TRUE** (Sandi Metz):

- **Transparent:** Consequences of change are obvious in the changing code and distant callers.
- **Reasonable:** Cost of any change is proportional to its benefit.
- **Usable:** Existing code works in new and unexpected contexts.
- **Exemplary:** The code encourages future maintainers to perpetuate these qualities.

## 3. Cohesion and Single Responsibility

- **The One-Sentence Rule:** If describing a class requires "and" or "or", it likely has too many responsibilities.
- **Incidental Details:** Move gory calculation or caching details into dedicated POROs or mixins.
- **Avoid "Christmas Trees":** Resist hanging unrelated methods onto objects.

## 4. Tactical Coding Rules

- **Composed Method:** Methods perform one identifiable task at one level of abstraction, typically only a few lines long.
- **Intention-Revealing Selectors:** Name methods after intent (`includes?`), not mechanism (`linear_search`).
- **Keyword Arguments:** Remove positional order dependencies and document call sites.
- **Indirect Variable Access:** Wrap instance variables in private accessor methods (`attr_reader`) to isolate data representation.

## 5. Relationship & Dependency Management

- **Favor Composition Over Inheritance:** Use inheritance only for strict "is-a" specializations.
- **Law of Demeter:** Only talk to immediate neighbors; avoid train wrecks (`a.b.c.execute`).
- **Tell, Don't Ask:** Tell collaborators what to do instead of querying their internals to decide for them.
- **Dependency Injection & Duck Typing:** Inject collaborators and depend on message roles (`Preparer`, `Schedulable`) rather than concrete class names.

## 6. SOLID Principles

- **SRP:** Do the smallest possible useful thing.
- **Open/Closed:** When a new requirement arrives, refactor first to be open to the change, then make the easy change.
- **LSP:** Subtypes must honor their supertype's contract.
- **DIP:** Depend on abstractions (roles) rather than concretions.

## 7. Effective Testing Strategy

- **Test Public Interfaces:** Test incoming queries for return values, incoming commands for direct public side effects, and outgoing commands with mocks/spies. Do not test outgoing queries.
- **Ignore Private Methods:** Test private methods only indirectly through the public API.
- **Role Verification:** Use shared test modules to verify all duck-type players honor the role contract.

## 8. Naming

- **Predicates:** End boolean queries with `?` (`active?`, not `is_active`).
- **Role over Type:** Name variables for their role, pluralize collections, avoid abbreviations.
- **Domain Concepts over Pattern Names:** Name classes `BottleNumber`, not `NumberDecorator`.
