---
name: command
description: Encapsulating requests as objects for queuing, retries, audit logs, or
  undo/redo.
display_name: Command
---

# Command

**Force:** Encapsulating requests as objects for queuing, retries, audit logs, or undo/redo.

**Ruby 3.x+ Shape:**
```ruby
# frozen_string_literal: true

CreateOrder = Data.define(:account_id, :items) do
  def call(repo:) = repo.create(account_id:, items:)
end
```

**Guardrail:** Keep commands immutable (`Data.define`) and separate command data from execution side effects when queuing or serializing.
