---
name: template-method
description: Fixed algorithm skeleton with customizable steps in subclasses or injected
  hooks.
display_name: Template Method
---

# Template Method

**Force:** Fixed algorithm skeleton with customizable steps in subclasses or injected hooks.

**Ruby 3.x+ Shape:**
```ruby
# frozen_string_literal: true

class Importer
  def run(source) = persist(transform(extract(source)))

  private

  def extract(_source) = fail(NotImplementedError)
  def transform(rows) = rows
  def persist(_rows) = fail(NotImplementedError)
end
```

**Guardrail:** Keep the template method final in intent and small; if multiple axes vary independently, switch to Strategy + composition.
