---
name: strategy
description: Interchangeable algorithms, policies, or runtime-swappable behaviors
  without `case`/`if` chains.
display_name: Strategy
---

# Strategy

**Force:** Interchangeable algorithms, policies, or runtime-swappable behaviors without `case`/`if` chains.

**Ruby 3.x+ Shape:**
```ruby
# frozen_string_literal: true

class Report
  def initialize(formatter:) = @formatter = formatter
  def render(data) = @formatter.call(data)
end

HtmlFormatter = ->(data) { "<h1>#{data.fetch(:title)}</h1>" }
```

**Guardrail:** Prefer duck-typed collaborators or callables (`#call`) over inheritance; use Strategy instead of Template Method unless the skeleton order is strictly invariant.
