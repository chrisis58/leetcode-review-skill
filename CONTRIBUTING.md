# Contributing to LC-Review Skill

## Adding a New Language Guide

Language guides serve as **focus reminders** for reviewers, pointing out angles they might overlook — not teaching materials they already know.

### Template

Create a new file in `lc-review/languages/<language>.md` using this format:

```markdown
# <Language> Review Checklist

- [ ] **<Topic 1>**: <Question to prompt review focus>

  <Brief explanation of impact and recommended approach>

- [ ] **<Topic 2>**: <Question to prompt review focus>

  <Brief explanation of impact and recommended approach>

- [ ] **<Topic 3>**: <Question to prompt review focus>

  <Brief explanation of impact and recommended approach>
```

### Example (Java)

```markdown
# Java Review Checklist

- [ ] **Boxing Overhead**: Are DP memoization tables or hot arrays using `Integer[][]` instead of `int[][]`?

  Autoboxing in tight loops or large arrays frequently causes TLE and MLE. Prefer primitive types (`int`, `long`) and encode "uncalculated" states as sentinel values.

- [ ] **Stack/Queue Implementation**: Is `LinkedList` being used for stack or queue operations?

  Replace with `ArrayDeque` for better performance. For maximum efficiency when capacity is known, simulate with a raw array.
```

### Guidelines

1. **Focus on LeetCode-specific pitfalls**: Issues that cause TLE/MLE or are commonly overlooked in competitive programming context.

2. **Use checklist format**: Each item should be a question that prompts the reviewer to check a specific angle.

3. **Keep it concise**: 3-6 items per language, each item ~2-3 lines of explanation.

4. **Avoid trivial issues**: Skip imports, syntax, or general programming knowledge the model already knows.

5. **Prioritize impact**: Focus on issues that significantly affect performance or correctness in LeetCode context.

### Common Topics by Language

| Language | Typical Focus Areas |
|----------|---------------------|
| Java | Boxing overhead, Map vs Array, Stack/Queue implementation, String building |
| Python | Recursion depth, generator vs list, built-in function efficiency |
| C++ | Pass by reference, STL container choice, move semantics |
| Go | Slice capacity, pointer vs value receiver |
| Rust | `.clone()` avoidance, iterator efficiency |
| JavaScript | Array vs TypedArray, V8 optimization hints |

## Testing the Skill

Before submitting, test your language guide:

1. Install the skill locally
2. Submit a sample code snippet with known pitfalls in your language
3. Verify the reviewer:
   - Mentions issues from your checklist
   - Does NOT comment on trivial issues (imports, syntax)
   - Provides actionable guidance

## Pull Request Checklist

- [ ] File uses checklist format with 3-6 items
- [ ] Each item targets LeetCode-specific pitfalls
- [ ] Explanations are concise (~2-3 lines each)
- [ ] No trivial issues (imports, syntax trivia)
- [ ] Tested with sample code

## Questions?

Open an issue or discussion on GitHub.