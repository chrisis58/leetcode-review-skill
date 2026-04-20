## Project Overview

**lc-review** is a Agent skill for reviewing LeetCode algorithm solutions with progressive coaching.

### Core Philosophy

| Principle | Implementation |
|-----------|----------------|
| **Coaching, not teaching** | Never give code solutions unless explicitly requested |
| **Tiered guidance** | Level 1→4 progression, one step at a time |
| **Language-aware** | Auto-detect language, apply language-specific reminders |
| **Environment-aware** | Ignore LeetCode-specific trivia (imports, debug output) |

---

## Project Structure

```
leetcode-review-skill/
├── README.md              # Human documentation
├── CONTRIBUTING.md        # How to add language guides
├── AGENTS.md              # This file
│
└── lc-review/             # Skill definition directory
    ├── SKILL.md           # Agent loads this (YAML frontmatter + instructions)
    ├── scripts/
    │   └── fetch_lc.py    # LeetCode metadata fetcher
    └── languages/
        └── java.md        # Language-specific checklist
```

### File Roles

| File | Reader | When loaded |
|------|--------|-------------|
| `SKILL.md` | Agent | Always (on skill trigger) |
| `scripts/fetch_lc.py` | Agent | Executed for metadata |
| `languages/*.md` | Agent | On-demand (auto-detected) |
| `README.md`, `CONTRIBUTING.md` | Human | Never (skill doesn't read these) |

---

## Key Design Decisions

### 1. Input Collection (Auto-Gather)

Don't ask user for parameters. Instead:
- `problem_id`: Extract from user message ("帮我看看这道题 1" → ID=1)
- `user_code`: Check IDE context → selected code → opened file → user paste
- `language`: Auto-detect from code patterns (`vector<int>` → cpp, `def solution` → python)

### 2. Language Detection → File Matching

Detection outputs filename (not language name):
- `vector<int>` → `cpp` → read `languages/cpp.md`
- `class Solution {` without STL → `java` → read `languages/java.md`

Process:
1. `ls languages/*.md` (discover available guides)
2. Infer candidate from code patterns
3. Try reading matching file
4. Apply if exists, skip if not

### 3. Language Guides as Reminders

**NOT teaching materials**. They're checklists pointing out angles reviewers might overlook.

Format (see `languages/java.md`):
```markdown
- [ ] **Topic**: Question to prompt review focus
  Brief explanation of impact
```

Keep 3-6 items, LeetCode-specific pitfalls only.

### 4. Output Priority Ordering

| Priority | Issue type | When to mention |
|----------|------------|-----------------|
| **High** | Time/space complexity, algorithm inefficiency | Always (if exists) |
| **Medium** | Language-specific pitfalls (boxing, wrong collection) | If no high-priority |
| **Low** | Debug statements, code style | Only if nothing else |

### 5. Coaching vs Helper Mode

**Default: Coaching** — no code snippets, only conceptual hints.

**Switch to Helper** — when user explicitly requests ("能给我代码吗", "show me the code").

Coaching mode constraints:
- ❌ Implementation details: "Use `unordered_map`..."
- ❌ Code snippets: `dp[j] |= dp[j - stone]`
- ❌ Dependency explanations that reveal algorithm

Valid coaching hints:
- ✅ "Nested loops → O(n²). Consider O(1) lookup."
- ✅ "This problem type uses DP."

---

## Common Ignore Rules

LeetCode environment specifics — never comment on:
- Missing imports/includes
- Package declarations
- Main function (only solution class/function needed)
- Debug output (`System.out.println`, `print()`, `console.log`) — low priority

---

## Skill Metadata Script

`scripts/fetch_lc.py` fetches LeetCode problem metadata.

Usage:
```bash
python scripts/fetch_lc.py 1           # ID lookup (default: cn site)
python scripts/fetch_lc.py two-sum     # Slug lookup
python scripts/fetch_lc.py 1 --site com # International site
python scripts/fetch_lc.py --refresh   # Refresh cache
```

Output (simplified for agent consumption):
```json
{
  "id": "1",
  "title": "Two Sum",
  "difficulty": "Easy",
  "content": "Full problem statement...",
  "topics": ["Array", "Hash Table"],
  "hint": "First official hint..."
}
```

Reference: GraphQL logic from [leetcode-api](https://github.com/noworneverev/leetcode-api/blob/main/src/api/api.py)

---

## Output Format Structure

```markdown
### 📊 Current Baseline & Stretch Goal
- **Current State**: Level assessment + approach summary
- **Next Step**: One-level improvement target

### 🎯 Score: [X] / 10

### 💡 Hint
[Coaching: conceptual guidance only]

### 🎙️ Extension / Encouragement
[Level 3/4: challenging question | Level 1/2: encouragement]
```

Headers adapt to user language (Chinese/English).
