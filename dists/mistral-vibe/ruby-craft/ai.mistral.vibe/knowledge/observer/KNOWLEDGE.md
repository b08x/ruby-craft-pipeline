---
name: observer
description: Decoupling state changes from multiple subscribers, hooks, or event listeners.
display_name: Observer
---

# Observer

**Force:** Decoupling state changes from multiple subscribers, hooks, or event listeners.

**Ruby 3.x+ Shape:**
```ruby
# frozen_string_literal: true

class EventBus
  def initialize = @listeners = Hash.new { |h, k| h[k] = [] }
  def subscribe(event, handler) = @listeners[event] << handler
  def publish(event, payload) = @listeners[event].each { |h| h.call(payload) }
end
```

**Guardrail:** Keep listener execution explicit and error-isolated; avoid Ruby's deprecated stdlib `Observable` mixin.
