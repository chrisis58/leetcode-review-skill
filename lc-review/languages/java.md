# Java Review Checklist

- [ ] **Boxing Overhead**: Are DP memoization tables or hot arrays using `Integer[][]` instead of `int[][]`?

  Autoboxing in tight loops or large arrays frequently causes TLE and MLE. Prefer primitive types (`int`, `long`) and encode "uncalculated" states as sentinel values (e.g., `-1`, `Integer.MIN_VALUE`) rather than relying on `null`.

- [ ] **Map/Set vs Array (Hash Table Downgrade)**: When counting character or bounded integer frequencies, is `HashMap<Character, Integer>` still being used?

  For bounded ranges (lowercase letters, ASCII, or constraints like `0 <= nums[i] <= 1000`), native arrays (`int[26]`, `int[1001]`) outperform `HashMap` due to O(1) direct indexing without hash collisions or resizing overhead.

- [ ] **Stack/Queue Implementation**: Is `LinkedList` being used for stack or queue operations?

  Replace with `ArrayDeque` for better performance. For maximum efficiency when capacity is known, simulate with a raw array (`int[] stack = new int[n]; int size = 0;`) to eliminate object allocation entirely.

- [ ] **Loop Allocations & Backtracking State**: Is `new ArrayList<>()` being called inside each recursion or loop iteration?

  In backtracking or DFS, reuse a single `List` or `StringBuilder` by appending/removing elements. Avoid cloning collections at each recursive call—state mutation is more efficient than state copying.

- [ ] **String Building**: Is `+=` being used inside a loop?

  String concatenation in loops creates intermediate objects with O(n²) complexity. Use `StringBuilder` instead. For maximum performance when length is known, operate on `char[]` and construct `new String(charArray)` at the end.