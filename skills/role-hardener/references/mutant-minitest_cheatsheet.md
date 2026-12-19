# Mutant + Minitest Cheatsheet

## Quick Command

```sh
bundle exec mutant run \
  --include lib \
  --include test \
  --require my_app \
  --use minitest \
  'MyApp::OrderCalculator*'
```

## Explicit Subject Coverage in Minitest

`mutant-minitest` maps test classes to production subjects using `cover` (from `mutant/minitest/coverage`):

```ruby
# frozen_string_literal: true

require "test_helper"

class OrderCalculatorTest < Minitest::Test
  cover "MyApp::OrderCalculator*"

  def test_calculates_discounted_total
    calc = MyApp::OrderCalculator.new(subtotal: 100, discount: 15)
    assert_equal 85, calc.total
  end
end
```

## Subject Globs

| Expression | Matches |
|---|---|
| `MyApp::Foo` | Exact module/class `MyApp::Foo` methods |
| `MyApp::Foo*` | `MyApp::Foo` and all nested constants/methods |
| `MyApp::Foo#bar` | Instance method `bar` only |
| `MyApp::Foo.baz` | Singleton/class method `baz` only |

## Common Diagnostics

- **`No tests matched`:** Verify `cover "MyApp::..."` matches the exact constant name and that `--include test` is passed.
- **Slow runs:** Narrow the subject glob to the exact methods in `production_files` and pass `--jobs <N>` if CPU cores allow.
- **Mutants surviving on `super` / `raise` / `fail`:** Add an explicit `assert_raises(MyApp::SpecificError)` checking both exception class and actionable message.
