---
name: ruby-design-patterns
description: "Compact Ruby design pattern index mapping problem forces to exact references/Design_Patterns/ file paths. Consulted by the orchestrator during task scoping to select 1-2 patterns for implementer."
metadata:
  user-invocable: 'false'
---

# Ruby Design Patterns Index

Use this compact decision matrix during task scoping to select **1–2 relevant Ruby design patterns** for the task brief.

## Strict Loading Rules

1. **Never bulk-load `references/Design_Patterns/`.** Do not read all 15 pattern files into context.
2. **Orchestrator:** Pick at most 1–2 patterns from the table below that match the task's primary design forces, and pass **only those exact `$HERMES_HOME/profiles/ruby-craft-profile/references/Design_Patterns/...` paths** in the `implementer` brief.
3. **Implementer:** Load **only** the 1–2 pattern reference files explicitly named in your task brief. If no pattern is named (e.g., a trivial value object or one-line fix), do not load any pattern file.

## Pattern Selection Matrix

| Problem / Design Force | Pattern | Exact Reference Path |
| --- | --- | --- |
| Interchangeable algorithms, policies, or runtime-swappable behaviors without `case`/`if` chains | Strategy | `$HERMES_HOME/profiles/ruby-craft-profile/references/Design_Patterns/Strategy Pattern in Ruby Refactoring.md` |
| Fixed algorithm skeleton with customizable steps in subclasses or collaborators | Template Method | `$HERMES_HOME/profiles/ruby-craft-profile/references/Design_Patterns/Ruby Template Method Pattern.md` |
| Incompatible third-party or legacy interfaces that must conform to a uniform domain interface | Adapter | `$HERMES_HOME/profiles/ruby-craft-profile/references/Design_Patterns/Adapter Pattern in Ruby.md` |
| Layering optional or cross-cutting responsibilities (logging, caching, formatting) dynamically around an object | Decorator | `$HERMES_HOME/profiles/ruby-craft-profile/references/Design_Patterns/Decorator Pattern in Ruby Design.md` |
| Controlling access, lazy loading, remote/auth gating, or shielding an expensive subject | Proxy | `$HERMES_HOME/profiles/ruby-craft-profile/references/Design_Patterns/Proxy Pattern in Ruby Design.md` |
| Encapsulating requests as objects for queuing, retries, audit logs, or undo/redo | Command | `$HERMES_HOME/profiles/ruby-craft-profile/references/Design_Patterns/Ruby Command Pattern Design.md` |
| Decoupling state changes from multiple subscribers, hooks, or event listeners | Observer | `$HERMES_HOME/profiles/ruby-craft-profile/references/Design_Patterns/Observer Pattern in Ruby Design.md` |
| Uniformly treating individual leaf objects and nested tree/group structures | Composite | `$HERMES_HOME/profiles/ruby-craft-profile/references/Design_Patterns/Composite Design Pattern in Ruby.md` |
| Sequential traversal over custom collections without exposing internal representation | Iterator | `$HERMES_HOME/profiles/ruby-craft-profile/references/Design_Patterns/Iterator Pattern in Ruby Design.md` |
| Encapsulating object instantiation or selecting concrete implementations from config/input | Factory | `$HERMES_HOME/profiles/ruby-craft-profile/references/Design_Patterns/Factory Pattern in Ruby Code.md` |
| Step-by-step construction of complex objects with many optional parts or validation | Builder | `$HERMES_HOME/profiles/ruby-craft-profile/references/Design_Patterns/Ruby Builder Design Pattern.md` |
| Single shared instance for global coordination or resource pools (use sparingly; prefer DI) | Singleton | `$HERMES_HOME/profiles/ruby-craft-profile/references/Design_Patterns/Ruby Singleton Design Pattern.md` |
| Reducing boilerplate by deriving structure, wiring, or defaults from naming/directory conventions | Convention Over Configuration | `$HERMES_HOME/profiles/ruby-craft-profile/references/Design_Patterns/Convention Over Configuration.md` |
| Expressive domain-specific configuration or declarative Ruby syntax (`instance_eval`, blocks) | Ruby DSL | `$HERMES_HOME/profiles/ruby-craft-profile/references/Design_Patterns/Ruby DSL Pattern Concise Syntax.md` |
| Dynamic method dispatch, mixins, or class-level macros when static Ruby falls short | Meta-Programming | `$HERMES_HOME/profiles/ruby-craft-profile/references/Design_Patterns/Ruby Meta-Programming Patterns.md` |
