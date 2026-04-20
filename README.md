# LC-Review Skill

A Agent skill for progressive, coaching-oriented review of LeetCode algorithm solutions.

## Features

- **Tiered Coaching**: Assesses user's algorithm proficiency level (L1-L4) and guides them one step forward, never skipping levels
- **Language-Specific Reminders**: Checklist-style focus points for Java, Python, C++, Go, Rust, JavaScript
- **Multi-language Output**: Automatically adapts output language to match user (Chinese/English)
- **Bundled Metadata Fetcher**: Supports both LeetCode ID and slug lookup via `lc-review/scripts/fetch_lc.py`

## Quick Start

### Install the Skill

```bash
# Clone this repo
git clone https://github.com/chrisis58/leetcode-review-skill.git

# Package and install
claude skill install lc-review/lc-review
```

### Use the Skill

In Claude Code, invoke with:

```
/lc-review
problem_id: 1
user_code: |
  class Solution {
  public:
      vector<int> twoSum(vector<int>& nums, int target) {
          // your code here
      }
  };
```

Or simply share your LeetCode code and ask for feedback — the skill will auto-trigger when you mention problem IDs or phrases like "这道题" / "my solution". Language is auto-detected from code patterns.

## Skill Structure

```
lc-review/
├── SKILL.md          # Core skill definition
├── scripts/
│   └── fetch_lc.py   # LeetCode metadata fetcher
└── languages/
    ├── java.md       # Java review checklist
    ├── python.md     # Python review checklist
    └── ...           # Add more languages as needed
```

Language guides serve as **focus reminders**, not teaching materials — they help reviewers avoid overlooking common pitfalls specific to each language.

## Output Format

The skill outputs structured feedback:

```markdown
### 📊 Current Baseline & Stretch Goal
- **Current State**: Level 1 brute force, O(n²) nested loops.
- **Next Step**: Reduce to O(n) using hash table.

### 🎯 Score: 5 / 10

### 💡 Hint
- One actionable heuristic (never gives complete solution)

### 🎙️ Encouragement
- Positive reinforcement for beginners
```

## Adding Language Guides

See [CONTRIBUTING.md](CONTRIBUTING.md) for how to add new language-specific review checklists.

## License

MIT