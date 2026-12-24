---
name: bridge
description: Decouple an abstraction (e.g., `Widget` / `Window`) from its platform/transport
  implementation (`WebImpl`, `TuiImpl`) so both vary independently.
display_name: Bridge
---

# Bridge

**Force:** Decouple an abstraction (e.g., `Widget` / `Window`) from its platform/transport implementation (`WebImpl`, `TuiImpl`) so both vary independently.

**Ruby 3.x+ Shape:**
```ruby
# frozen_string_literal: true

class Button
  def initialize(renderer:) = @renderer = renderer
  def draw(label:) = @renderer.render_button(label)
end
```

**Guardrail:** Use Bridge when you have an M×N class explosion (abstractions × platforms); for a single-axis wrapper, use Adapter or Strategy.
