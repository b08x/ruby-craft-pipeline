---
name: composite
description: Uniformly treating individual leaf objects and nested tree/group structures.
display_name: Composite
---

# Composite

**Force:** Uniformly treating individual leaf objects and nested tree/group structures.

**Ruby 3.x+ Shape:**
```ruby
# frozen_string_literal: true

TaskStep = Data.define(:name, :cost)
class TaskGroup
  def initialize(steps:) = @steps = steps
  def cost = @steps.sum(&:cost)
end
```

**Guardrail:** Both leaf and composite must honor the exact same query/command interface so callers never branch on node type.
