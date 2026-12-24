---
name: iterator
description: Sequential traversal over custom collections without exposing internal
  representation.
display_name: Iterator
---

# Iterator

**Force:** Sequential traversal over custom collections without exposing internal representation.

**Ruby 3.x+ Shape:**
```ruby
# frozen_string_literal: true

class BatchCollection
  include Enumerable
  def initialize(batches) = @batches = batches
  def each(&block) = @batches.each(&block)
end
```

**Guardrail:** Implement `#each` and `include Enumerable` (returning an `Enumerator` when no block is given) instead of custom `has_next?`/`next` cursors.
