---
name: ruby-design-patterns
description: "Compact Ruby design pattern index mapping problem forces to exact references/design-patterns/ file paths. Consulted by the orchestrator during task scoping to select 1-2 patterns for implementer."
metadata:
  user-invocable: 'false'
---

# Ruby Design Patterns Index

Use this compact decision matrix during task scoping to select **1–2 relevant Ruby design patterns** for the task brief.

## Strict Loading Rules

1. **Never bulk-load `references/design-patterns/`.** Do not read all 17 pattern files into context.
2. **Orchestrator:** Pick at most 1–2 patterns from the table below that match the task's primary design forces, and pass **only those exact `$HERMES_HOME/profiles/ruby-craft-profile/references/design-patterns/<pattern>.md` paths** in the `implementer` brief.
3. **Implementer:** Load **only** the 1–2 pattern reference files explicitly named in your task brief. If no pattern is named (e.g., a trivial value object or one-line fix), do not load any pattern file.

## Pattern Selection Matrix

| Problem / Design Force | Pattern | Exact Reference Path |
| --- | --- | --- |
| Interchangeable algorithms, policies, or runtime-swappable behaviors without `case`/`if` chains | Strategy | `$HERMES_HOME/profiles/ruby-craft-profile/references/design-patterns/strategy.md` |
| Fixed algorithm skeleton with customizable steps in subclasses or injected hooks | Template Method | `$HERMES_HOME/profiles/ruby-craft-profile/references/design-patterns/template-method.md` |
| Incompatible third-party or legacy interfaces that must conform to a uniform domain interface | Adapter | `$HERMES_HOME/profiles/ruby-craft-profile/references/design-patterns/adapter.md` |
| Decoupling an abstraction from its platform/transport implementation so both vary independently | Bridge | `$HERMES_HOME/profiles/ruby-craft-profile/references/design-patterns/bridge.md` |
| Layering optional or cross-cutting responsibilities (logging, caching, formatting) dynamically around an object | Decorator | `$HERMES_HOME/profiles/ruby-craft-profile/references/design-patterns/decorator.md` |
| Controlling access, lazy loading, remote/auth gating, or shielding an expensive subject | Proxy | `$HERMES_HOME/profiles/ruby-craft-profile/references/design-patterns/proxy.md` |
| Encapsulating requests as objects for queuing, retries, audit logs, or undo/redo | Command | `$HERMES_HOME/profiles/ruby-craft-profile/references/design-patterns/command.md` |
| Decoupling state changes from multiple subscribers, hooks, or event listeners | Observer | `$HERMES_HOME/profiles/ruby-craft-profile/references/design-patterns/observer.md` |
| Uniformly treating individual leaf objects and nested tree/group structures | Composite | `$HERMES_HOME/profiles/ruby-craft-profile/references/design-patterns/composite.md` |
| Sequential traversal over custom collections without exposing internal representation | Iterator | `$HERMES_HOME/profiles/ruby-craft-profile/references/design-patterns/iterator.md` |
| Encapsulating object instantiation or selecting concrete implementations from config/input | Factory | `$HERMES_HOME/profiles/ruby-craft-profile/references/design-patterns/factory.md` |
| Creating families of related objects matching a coherent domain or tenant variant | Abstract Factory | `$HERMES_HOME/profiles/ruby-craft-profile/references/design-patterns/abstract-factory.md` |
| Step-by-step construction of complex objects with many optional parts or staged validation | Builder | `$HERMES_HOME/profiles/ruby-craft-profile/references/design-patterns/builder.md` |
| Single shared instance for global coordination or resource pools (use sparingly; prefer DI) | Singleton | `$HERMES_HOME/profiles/ruby-craft-profile/references/design-patterns/singleton.md` |
| Reducing boilerplate by deriving structure, wiring, or defaults from naming/directory conventions | Convention Over Configuration | `$HERMES_HOME/profiles/ruby-craft-profile/references/design-patterns/convention-over-configuration.md` |
| Expressive domain-specific configuration or declarative Ruby syntax (`instance_eval`, blocks) | Ruby DSL | `$HERMES_HOME/profiles/ruby-craft-profile/references/design-patterns/ruby-dsl.md` |
| Dynamic method dispatch, mixins, or class-level macros when static Ruby falls short | Meta-Programming | `$HERMES_HOME/profiles/ruby-craft-profile/references/design-patterns/meta-programming.md` |
