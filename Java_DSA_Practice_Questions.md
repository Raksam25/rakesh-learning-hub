# Java / DSA Practice Question Bank

*Last updated: 2026-12-25.*

> **Scope.** A topic-grouped bank of Java and DSA practice problems: basics, loops
> and digit manipulation through arrays, strings, recursion, sorting, searching,
> trees, graphs and dynamic programming. JVM, exceptions, design patterns, Spring
> Boot, OOP, collections and concurrency questions plus brain teasers live in
> [Java_Concept_Questions.md](Java_Concept_Questions.md).
>
> **Source and attribution.** These are problems I worked through while studying
> on Scaler Academy's "Introduction to Programming", "Intermediate DSA in Java"
> and "Backend LLD" tracks. The underlying exercises are standard
> computer-science problems; every problem statement, worked example and
> "Key pointer" note below is my own restatement and analysis, deduplicated to
> one entry per distinct concept. No course material, assignment text or official
> solution is reproduced here — for the original problem sets, go to the platform.
>
> **Answers are my own derivations**, not an official answer key, and are not
> verified against any platform. Treat this as study notes: useful for recall and
> interview prep, but check anything you intend to rely on.

---

## Table of Contents
- [1. Basics — I/O, Loops, Digit Manipulation](#1-basics--io-loops-digit-manipulation)
- [2. Number Theory](#2-number-theory)
- [3. Time Complexity Analysis (Conceptual)](#3-time-complexity-analysis-conceptual)
- [4. Pattern Printing (Nested Loops)](#4-pattern-printing-nested-loops)
- [5. Arrays — Basics](#5-arrays--basics)
- [6. Prefix Sum / Sliding Window / Two Pointers](#6-prefix-sum--sliding-window--two-pointers)
- [7. Hashing (HashMap / HashSet)](#7-hashing-hashmap--hashset)
- [8. Strings](#8-strings)
- [9. Bit Manipulation](#9-bit-manipulation)
- [10. Recursion](#10-recursion)
- [11. Binary Search](#11-binary-search)
- [12. Sorting](#12-sorting)
- [13. Linked Lists](#13-linked-lists)
- [14. Stacks, Queues, Deque](#14-stacks-queues-deque)
- [15. Trees (Binary Trees & BST)](#15-trees-binary-trees--bst)
- [16. Tries](#16-tries)
- [17. Greedy Algorithms](#17-greedy-algorithms)
- [18. Dynamic Programming](#18-dynamic-programming)
- [19. Backtracking](#19-backtracking)
- [20. Graphs](#20-graphs)
- [21. Combinatorics / Math (Advanced)](#21-combinatorics--math-advanced)
- [22. Solution Templates](#22-solution-templates)

---

## 1. Basics — I/O, Loops, Digit Manipulation

**Reference:**
- Scanner I/O: `Scanner sc = new Scanner(System.in); int n = sc.nextInt(); String s = sc.next();`
- Extract last digit: `n % 10`; strip last digit: `n /= 10`; build reversed number: `rev = rev*10 + digit`.
- Digit count: `(int)(Math.log10(n)) + 1` (careful for n=0) or loop-divide.
- `static` fields/methods belong to the class, shared across all instances — unlike instance fields.
- Casting `(int)` on a double truncates toward zero (doesn't floor).
- Primitive types (8): `byte` (1 B, -128 to 127, default `0`, wrapper `Byte`); `short` (2 B, -32,768 to 32,767, default `0`, `Short`); `int` (4 B, -2³¹ to 2³¹-1 ≈ ±2.1 billion, default `0`, `Integer`); `long` (8 B, -2⁶³ to 2⁶³-1, default `0L`, `Long`); `float` (4 B, ~±3.4×10³⁸, ~7 decimal digits, default `0.0f`, `Float`); `double` (8 B, ~±1.8×10³⁰⁸, ~15 decimal digits, default `0.0`, `Double`); `char` (2 B, 0 to 65,535, Unicode UTF-16, default `'\u0000'`, `Character`); `boolean` (size not defined by the JVM spec, only `true` or `false`, default `false`, `Boolean`).
- Literal rules: integer literals default to `int` (`3_000_000_000` alone is a compile error); add `L` for `long` (`1_000_000_000L`); decimal literals default to `double` (`float f = 19.99;` does not compile, use `19.99f`); underscores in numeric literals are allowed since Java 7 for readability.
- Default values apply only to fields (instance and static): `int`/`long`/`double` fields start at `0`/`0L`/`0.0`, `boolean` fields at `false`, `char` at `'\u0000'`. Local variables get no default and must be assigned before use, or the compiler rejects the code.
- Reference types (`String`, arrays, `List<String>`, wrapper classes) store a reference (memory address) to an object on the Heap; their default is `null`. Calling a method on a `null` reference throws `NullPointerException`. `String` literals are interned in the String Pool; `int[] nums = {1, 2, 3}` is an array on the Heap.
- Wrapper classes (`Byte`, `Short`, `Integer`, `Long`, `Float`, `Double`, `Character`, `Boolean`) are reference types, so they can hold `null`, while primitives cannot. Unboxing a `null` wrapper (`int y = nullInteger;`) throws `NullPointerException`.
- Widening (implicit, no cast): `byte` → `short` → `int` → `long` → `float` → `double`; `char` widens to `int` and up. Widening never fails to compile, but `int`/`long` → `float` and `long` → `double` can lose precision (e.g. `float f = 123456789;` gives `1.23456792E8`), so only the integer-to-integer and `float`-to-`double` steps are always lossless.
- Narrowing (explicit cast required, may lose data): `(int) 9.9` → `9` and `(int) -9.9` → `-9` (truncates toward zero, does not floor). Integer narrowing wraps modulo 2ⁿ: `(byte) 200` → `-56`, `(short) 70000` → `4464`. Casting a `double` out of range to `int` clamps to `Integer.MAX_VALUE`/`Integer.MIN_VALUE` rather than wrapping.
- `char` arithmetic: `char c = 'A'; c + 1` is an `int` expression (`66`); you must cast back (`(char)(c + 1)` → `'B'`). `char` stores a numeric code unit, so `'A' < 'a'` compares 65 < 97.
- Autoboxing caches small wrapper values: `Integer` values from `-128` to `127` are cached, so `==` on boxed values in that range is `true` but outside it is usually `false`. Use `.equals()` to compare boxed values by value.

- **Q:** Given T test cases, each with an integer A, print the sum of digits of A.
  - **Example:** Input: `T = 1, A = 1234` → Output: `10`
- **Q:** Given an integer N, print the count of digits in N.
  - **Example:** Input: `N = 9051` → Output: `4`
  - Key pointer: 0 is considered to have 1 digit — special-case it since a while loop dividing by 10 won't execute for N==0.
- **Q:** Given T test cases, for each an integer N, print the first and last digit of N.
  - **Example:** Input: `T = 1, N = 472` → Output: `4 2`
- **Q:** Reverse the digits of a given integer N, returning 0 if the reversal overflows a 32-bit signed integer.
  - **Example:** Input: `N = 1200` → Output: `21`
  - Key pointer: check for overflow *before* multiplying (`rev > Integer.MAX_VALUE/10`), since the multiplication itself can overflow.
- **Q:** Given a string, count the number of uppercase letters in it.
  - **Example:** Input: `"HeLLo World"` → Output: `4`
- **Q:** Take a decimal number N as input and print only its integral part (e.g., 28.45 → 28, -658.985 → -658).
  - **Example:** Input: `N = -658.985` → Output: `-658`
  - Key pointer: truncation toward zero, not floor — a negative decimal truncates toward 0, not further down.
- **Q:** What is the output of this code?
  ```java
  public class MyClass {
      static int x = 10;
      public static void main(String[] args) {
          MyClass obj1 = new MyClass();
          MyClass obj2 = new MyClass();
          obj1.x = 20;
          System.out.println(obj1.x + " " + obj2.x);
      }
  }
  ```
  - **Example:** Input: `obj1.x` set to `20` after creating `obj1` and `obj2` → Output: `20 20`
  - Key pointer: "20 20" — `x` is static, shared across all instances.
- **Q:** What is the output of calling a `static` method via an object reference (e.g. `obj.display()` where `display()` is static)?
  - **Example:** Input: `obj.display()` where `display()` prints "hi" → Output: `hi`
  - Key pointer: compiles and runs fine — Java allows calling static methods through an instance reference (discouraged style, not an error).
- **Q:** What are the size and range of a `byte`, and what does `b++` do when `b` is already `127`?
  - Key pointer: `byte` is signed, 1 byte, range -128 to 127; overflow wraps around silently with no exception.
  - **Example:** Input: `byte b = 127; b++; System.out.println(b);` → Output: `-128`
- **Q:** What is the default value of an uninitialized `long` instance field versus an uninitialized `long` local variable?
  - Key pointer: fields get `0L`; local variables have no default, so using one before assignment is a compile error.
  - **Example:** Input: class `A { long x; }` then `new A().x` → Output: `0`; local `long y; System.out.println(y);` → Output: compile error (variable might not have been initialized)
- **Q:** Why does `float f = 19.99;` fail to compile, and what is the correct fix?
  - Key pointer: decimal literals default to `double` (8 bytes); assigning to `float` (4 bytes) is a narrowing conversion that needs an explicit cast or the `f` suffix.
  - **Example:** Input: `float f = 19.99f;` → Output: compiles, `f` holds `19.99` at about 7 significant digits
- **Q:** What does `(int) -9.9` evaluate to, and why is it not `-10`?
  - Key pointer: narrowing a floating-point value to an integer type truncates toward zero; it does not floor like `Math.floor`.
  - **Example:** Input: `System.out.println((int) -9.9);` → Output: `-9`
- **Q:** What does `byte b = (byte) 200;` store, and what happens to values outside the `byte` range in general?
  - Key pointer: integer narrowing keeps the low-order bits (wraps modulo 256 for `byte`), so `200` becomes `200 - 256 = -56`.
  - **Example:** Input: `byte b = (byte) 200; System.out.println(b);` → Output: `-56`
- **Q:** Given `int big = 123456789; float f = big;`, does this compile, and does the value survive exactly?
  - Key pointer: `int` → `float` is an implicit widening conversion, so it compiles, but `float` has only about 7 decimal digits of precision, so the value is rounded.
  - **Example:** Input: `float f = 123456789; System.out.println(f);` → Output: `1.23456792E8`
- **Q:** What does `char c = 'A'; System.out.println(c + 1);` print, and what does `System.out.println((char)(c + 1));` print?
  - Key pointer: `char + int` promotes to `int` (65 + 1); a cast back to `char` yields the Unicode character with that code.
  - **Example:** Input: `char c = 'A'; System.out.println(c + 1);` → Output: `66`; `System.out.println((char)(c + 1));` → Output: `B`
- **Q:** Given `Integer a = 127, b = 127; Integer c = 128, d = 128;`, what do `a == b` and `c == d` evaluate to, and what does `c.equals(d)` return?
  - Key pointer: boxed `Integer` values from -128 to 127 are cached, so `==` compares the same object; outside that range `==` compares references and usually returns `false`, while `equals` compares values.
  - **Example:** Input: `a == b`, `c == d`, `c.equals(d)` → Output: `true`, `false`, `true`

---
- **Q:** How many elements are there between [135, 246] (inclusive of both ends)?
  - Key pointer: count of integers in an inclusive range [a, b] is b - a + 1, not b - a.
  - **Example:** Input: `a = 135, b = 246` → Output: `112` (options 111 / 112 / 113 / 114; the answer is 112)

## 2. Number Theory

**Reference:**
- Primality check: loop `i` from 2 to `sqrt(n)`, only check divisibility up to `i*i <= n`.
- GCD (Euclid): `gcd(a,b) = b==0 ? a : gcd(b, a%b)`. LCM: `(a*b)/gcd(a,b)` (divide first to avoid overflow).
- Sieve of Eratosthenes: boolean array, mark multiples of each prime starting at `i*i`, O(N log log N).
- Modular exponentiation (fast power): square-and-halve, O(log n); always mod intermediate products.
- Fermat's Little Theorem (p prime): `a^(p-1) ≡ 1 (mod p)` → modular inverse `a^-1 = a^(p-2) mod p`.
- Trailing zeros in n!: count factors of 5 → `n/5 + n/25 + n/125 + ...`.

- **Q:** Given an integer A, determine whether it is a prime number.
  - **Example:** Input: `A = 91` → Output: `NO`
- **Q:** Given an integer N, determine whether it is a "perfect number" (equal to the sum of its proper divisors, e.g. 6 = 1+2+3).
  - **Example:** Input: `N = 28` → Output: `YES`
- **Q:** Given an integer N, count the number of factors of N.
  - **Example:** Input: `N = 12` → Output: `6`
- **Q:** Given an integer N, print all Armstrong numbers between 1 and N (sum of cubes of digits equals the number, e.g. 153 = 1³+5³+3³).
  - **Example:** Input: `N = 200` → Output: `1 153`
- **Q:** Given two positive integers A and B, compute their HCF/GCD.
  - **Example:** Input: `A = 12, B = 18` → Output: `6`
- **Q:** Given two positive integers A and B, compute their LCM.
  - **Example:** Input: `A = 4, B = 6` → Output: `12`
  - Key pointer: `LCM(a,b) = (a*b) / GCD(a,b)`.
- **Q:** Given a positive integer A, print the sum of all even numbers in the range [1, A].
  - **Example:** Input: `A = 7` → Output: `12`
- **Q:** Given n (0≤n≤1000), count primes ≤ n efficiently.
  - **Example:** Input: `n = 10` → Output: `4`
  - Key pointer: Sieve of Eratosthenes.
- **Q:** Given integer A, return its square root if it's a perfect square, else -1.
  - **Example:** Input: `A = 49` → Output: `7`
- **Q:** A has 20 mangoes and B leftover slices (1 mango → 3 slices, 2 slices → 1 milkshake); find max milkshakes, accounting for slices carried over.
  - **Example:** Input: `A = 1, B = 1` → Output: `2`
  - Key pointer: greedy "trade-in" problem, same pattern as classic "bottle-cap exchange" puzzles.
- **Q:** What is the sum formula for the first n natural numbers?
  - **Example:** Input: `n = 4` → Output: `10`
  - Key pointer: n*(n+1)/2.
- **Q:** Given an even number A (>2), find two primes summing to A (Goldbach-style), returning the lexicographically smallest pair.
  - **Example:** Input: `A = 10` → Output: `3 7`
  - Key pointer: relies on Goldbach's conjecture — any even number ≥4 is the sum of two primes.
- **Q:** A "lucky number" has exactly 2 distinct prime divisors. Count lucky numbers in range [1, A].
  - **Example:** Input: `A = 10` → Output: `2`
- **Q:** Given A doors, pass k toggles every k-th door; after A passes, how many doors are open?
  - **Example:** Input: `A = 10` → Output: `3`
  - Key pointer: only perfect-square-numbered doors stay open (only they have an odd number of divisors) — answer is floor(sqrt(A)).
- **Q:** You are given an integer array; you must remove exactly one element and return the maximum possible GCD of the rest.
  - **Example:** Input: `A = [6, 12, 9]` → Output: `6`
  - Key pointer: precompute prefix and suffix GCD arrays so each "remove index i" case is O(1).
- **Q:** Given two very large numbers A and B (as strings, up to 10^100), find GCD(A, A+1, ..., B).
  - **Example:** Input: `A = "4", B = "10"` → Output: `2`
  - Key pointer: GCD of a range of >1 consecutive integers collapses to GCD(A,B) since consecutive integers are coprime.
- **Q:** Given an array that contains the GCD of every pair from an original array (including self-pairs), reconstruct the original array.
  - **Example:** Input: `B = [1, 2, 3]` (GCDs of every pair from [2, 3], including self-pairs) → Output: `2 3`
  - Key pointer: the max value in the GCD array must be one of the original numbers — "peel off" iteratively.
- **Q:** Given A, B find max X dividing A with gcd(X,B)=1.
  - **Example:** Input: `A = 12, B = 4` → Output: `3`
  - Key pointer: repeatedly divide A by gcd(A,B) until gcd becomes 1.
- **Q:** Implement `pow(A,B) % C` (modular exponentiation), handling negative A.
  - **Example:** Input: `A = -2, B = 3, C = 5` → Output: `2`
  - Key pointer: fast/binary exponentiation in O(log B); normalize with `((A%C)+C)%C`.
- **Q:** Given A, B prime, gcd(A,B)=1 — compute modular inverse of A mod B.
  - **Example:** Input: `A = 3, B = 7` → Output: `5`
  - Key pointer: Fermat's Little Theorem — A⁻¹ mod B = A^(B-2) mod B.
- **Q:** How many trailing zeros does A! have, computed in logarithmic time?
  - **Example:** Input: `A = 10` → Output: `2`
  - Key pointer: `A/5 + A/25 + A/125 + ...`.
- **Q:** Compute `(A ^ (B!)) % (10^9+7)` when B is too large to compute B! directly.
  - **Example:** Input: `A = 2, B = 3` → Output: `64`
  - Key pointer: Fermat's Little Theorem — A^X mod P = A^(X mod (P-1)) mod P when P is prime.
- **Q:** Find greatest M such that `A % M == B % M` for A≠B.
  - **Example:** Input: `A = 10, B = 4` → Output: `6`
  - Key pointer: answer is simply `|A-B|`.
- **Q:** N players have strengths A[i]; attacker J reduces I's strength to max(0, A[I]-A[J]) until one survives. Minimum possible health of the last survivor?
  - **Example:** Input: `A = [4, 6]` → Output: `2`
  - Key pointer: answer is GCD of all strengths.
- **Q:** Given A,B,C find count of integers ≤A divisible by both B and C ("special" integers).
  - **Example:** Input: `A = 20, B = 4, C = 6` → Output: `1`
  - Key pointer: count multiples of `lcm(B,C)`, not `B*C`.

---
- **Q:** You are given a large number as an array A of N digits (most significant first, each 0 <= A[i] <= 9, N up to 10^5) and an integer B (1 <= B <= 10^9). Return A % B as an integer.
  - Key pointer: never build the big number; scan digits left to right with `rem = (rem * 10 + d) % B` so every intermediate value stays below B (use long arithmetic).
  - **Example:** Input: A = [1, 4, 3], B = 2 → Output: 1; Input: A = [4, 3, 5, 3, 5, 3, 2, 1], B = 47 → Output: 20
- **Q:** You are given a number as an array A of N digits (each 0 <= A[i] <= 9, A[1] != 0, N up to 10^5). Return 1 if the number is divisible by 3, else return 0.
  - Key pointer: a number is divisible by 3 iff its digit sum is divisible by 3, so sum the digits and test `sum % 3 == 0`; no big-integer arithmetic is needed.
  - **Example:** Input: A = [1, 2, 3] → Output: 1 (123 = 3 × 41); Input: A = [1, 0, 0, 1, 2] → Output: 0 (digit sum 4)
- **Q:** Given an integer A (1 <= A <= 10^9) representing a year, return 1 if it is a leap year, else return 0. A year is a leap year if it is a multiple of 400, or it is a multiple of 4 but not a multiple of 100.
  - Key pointer: test both conditions with `%`: `(A % 400 == 0) || (A % 4 == 0 && A % 100 != 0)`.
  - **Example:** Input: A = 2020 → Output: 1; Input: A = 1999 → Output: 0
- **Q:** Given three positive integers A, B and C, a positive integer is "magical" if it is divisible by either B or C. Return the A-th smallest magical number, modulo 10^9+7. Constraints: 1 ≤ A ≤ 10^9, 2 ≤ B, C ≤ 40000. Prevent integer overflow.
  - Key pointer: binary search on the answer X; the count of magical numbers ≤ X is `X/B + X/C - X/lcm(B,C)`, so find the smallest X with count ≥ A. Compute lcm as `(B/gcd(B,C))*C` to avoid overflow.
  - **Example:** Input: `A=4, B=2, C=3` → Output: `6` (magical numbers 2, 3, 4, 6)
- **Q:** Given an integer A (1 ≤ A ≤ 10^6), return the list of all prime numbers in the range [1, A] in sorted order.
  - Key pointer: Sieve of Eratosthenes up to A (mark multiples of each prime starting at i*i), then collect the unmarked numbers ≥ 2 in increasing order.
  - **Example:** Input: `A = 12` → Output: `[2, 3, 5, 7, 11]`
- **Q:** Given an even integer N (2 ≤ N ≤ 10^9), represent N as a sum of primes (primes need not be distinct). Return the minimum number of primes needed.
  - Key pointer: if N itself is prime (only N = 2) the answer is 1; otherwise the answer is 2, by Goldbach's conjecture (N = p + q for some primes p, q), so a primality check on N suffices.
  - **Example:** Input: `N = 26` → Output: `2` (26 = 13 + 13)

## 3. Time Complexity Analysis (Conceptual)

**Reference:**
- Sequential blocks ADD complexities (O(N)+O(M)); nested loops MULTIPLY (O(N)*O(M)).
- Loop variable multiplying/dividing each iteration (`i*=2`, `i/=2`) → O(log n); additive step (`i+=c`) → O(n/c) = O(n).
- Drop constants and lower-order terms: O(2N+5) = O(N); O(N²+N) = O(N²).
- Always check what each loop variable actually does across the *whole* run (not just locally) — shared/non-reset counters are a common trap.
- Standard Java collection costs: `ArrayList` get O(1), add-at-end amortized O(1); `HashMap`/`HashSet` get/put O(1) average; `TreeMap`/`TreeSet` O(log n); `Collections.sort()` O(n log n).

- **Q:** Complexity of two sequential (non-nested) loops, O(N) and O(M)? → O(N+M), sequential loops add, not multiply.
  - **Example:** Input: `N = 3, M = 4` → Output: `7 steps (3 + 4)`
- **Q:** Complexity of a nested loop with inner bound depending linearly on outer index (triangular pattern)? → O(n²).
  - **Example:** Input: `n = 3` → Output: `6 inner iterations (1 + 2 + 3)`
- **Q:** Complexity of a while loop halving a variable each iteration until 0? → O(log n).
  - **Example:** Input: `n = 16` → Output: `5 iterations (16, 8, 4, 2, 1)`
- **Q:** Complexity of a for-loop whose counter multiplies by 2 each iteration (termination condition)? → O(log n) — common trap of assuming O(n).
  - **Example:** Input: `n = 16` → Output: `4 iterations (i = 1, 2, 4, 8)`
- **Q:** Complexity of three sequential (non-nested) O(N²) blocks run back to back? → still O(N²), sequential same-order blocks sum, not multiply.
  - **Example:** Input: `N = 3` → Output: `27 steps (3 × 9)`
- **Q:** Complexity of a loop where `i` runs from 0 to 2^N - 1 and an inner while loop runs `i` times? → O(4^N) — the inner loop depends on `i`, which grows to 2^N.
  - **Example:** Input: `N = 2` → Output: `6 inner steps (0 + 1 + 2 + 3)`
- **Q:** What is the time complexity of this snippet?
  ```java
  int j = 0;
  for(int i = 0; i < n; i++){ while(j <= i){ print(i+j); j++; } }
  ```
  - **Example:** Input: `n = 3` → Output: `3 prints (j goes from 0 to 3)`
  - Key pointer: `j` is never reset in the outer loop, so despite looking nested, `j` only ever grows to `n` total — overall O(n), not O(n²).
- **Q:** Time complexity of the iterative Euclidean GCD algorithm (using `%`/swap), n≥m? → Θ(log n).
  - **Example:** Input: `a = 48, b = 18` → Output: `3 steps (48 % 18 = 12, 18 % 12 = 6, 12 % 6 = 0)`

### Complexity-analysis multiple choice

Short "what is the time complexity of this loop" questions of the kind that come up throughout an intro DSA course, written out here with a plausible set of answer options. Every "Reasoning answer" is my own derivation — none of these are an official answer key, so work the complexity out yourself and treat my answer as a check, not an authority.

- **Q:** "What is the number of times we need to divide N by 2 till it reaches 1?" Options: `ceil(logN)` / `floor(logN)` / `logN` / `n/2`.
  - Reasoning answer: `floor(logN)` (base 2) with integer division; `ceil(logN)` applies only if each half is rounded up.
- **Q:** Find the number of times this code runs, where N is a perfect square:
  ```java
  for i -> 1 to N
      if (i * i == N) return i
  ```
  Options: `N` / `N/2` / `sqrt(N)` / `logN`.
  - Reasoning answer: `sqrt(N)` — the loop exits once `i == sqrt(N)`.
- **Q:** Time complexity of:
  ```java
  for (int i = 1; i <= n; i += 2) { System.out.print(i); }
  ```
  Options: `O(n^3)` / `O(n^2)` / `O(n)` / `O(logn)`.
  - Reasoning answer: `O(n)`.
- **Q:** Time complexity of:
  ```java
  static void solve(int N, int M) {
      for (int i = 1; i <= N; i++) if (N % i == 0) System.out.println(i);
      for (int i = 1; i <= M; i++) if (M % i == 0) System.out.println(i);
  }
  ```
  Options: `O(N)` / `O(M)` / `O(N+M)` / `O(NM)`.
  - Reasoning answer: `O(N+M)` — two *sequential* loops, not nested.
- **Q:** Time complexity of:
  ```java
  static int func(int n) {
      int s = 0;
      for (int i = 1; i <= 100; i++) { s += i; }
      return s;
  }
  ```
  Options: `O(n)` / `O(n^2)` / `O(s)` / `O(1)`.
  - Reasoning answer: `O(1)` — the loop bound (100) is a constant, independent of `n`.
- **Q:** Time complexity of:
  ```java
  for (int i = 0; i < n; i++) {
      for (int j = 0; j <= i; j++) { System.out.print(i + j + " "); }
      System.out.println();
  }
  ```
  Options: `O(n^2)` / `O(n)` / `O(nlogn)` / `O(n^3)`.
  - Reasoning answer: `O(n^2)` — inner work sums to ~n²/2 across all rows.
- **Q:** Time complexity of:
  ```java
  for (int i = 1; i <= n; i *= 2) {
      for (int j = 1; j <= n; j++) { System.out.print(i + j + " "); }
      System.out.println();
  }
  ```
  Options: `O(n^2)` / `O(nlogn)` / `O(n)` / `O(1)`.
  - Reasoning answer: `O(nlogn)` — outer loop runs `log n` times, inner always runs `n` times.
- **Q:** Time complexity of:
  ```java
  int a = 0, i = N;
  while (i > 0) { a = a + i; i = i / 2; }
  ```
  Options: `O(N)` / `O(Sqrt(N))` / `O(N/2)` / `O(log N)`.
  - Reasoning answer: `O(log N)`.
- **Q:** Time complexity of (outer bound is a fixed 100, not `n`):
  ```java
  for (int i = 1; i <= 100; i *= 2) {
      for (int j = 1; j <= n; j++) { System.out.print(i + j + " "); }
      System.out.println();
  }
  ```
  Options: `O(n^2)` / `O(n)` / `O(nlogn)` / `O(1)`.
  - Reasoning answer: `O(n)` — the outer loop always runs a fixed ~7 times (log₂100), regardless of n.
- **Q:** Time complexity of (trace it carefully — classic trap):
  ```java
  static int func(int n) {
      int s = 0;
      for (int i = 0; i < n; i = i * 2) { s += i; }
      return s;
  }
  ```
  Options: `O(n)` / `O(n^(1/2))` / `O(logn)` / `O(∞)`.
  - Key pointer: `i` starts at **0**, and `0 * 2` stays `0` forever — the loop never terminates. The intended trap answer is likely `O(∞)` (infinite loop), not `O(logn)` — verify this one carefully.
- **Q:** Time complexity of:
  ```java
  int func(int n) {
      int s = 0;
      for (int i = 1; i * i * i <= n; i++) { s = s + i; }
      return s;
  }
  ```
  Options: `O(n^(1/4))` / `O(n^(1/3))` / `O(n^(1/2))` / `O(n)`.
  - Reasoning answer: `O(n^(1/3))` — cube-root analog of the sqrt-loop pattern.
- **Q:** Time complexity of:
  ```java
  int ans = 0;
  for (int i = 0; i < n; i++) { ans += i * i; }
  return ans;
  ```
  Options: `O(nlogn)` / `O(n)` / `O(n^2)` / `O(1)` / `None of the above`.
  - Reasoning answer: `O(n)` — the `i*i` is O(1) work per iteration, the *result* being squared doesn't change the loop's cost.
- **Q:** Time complexity of:
  ```java
  for (int i = 1; i <= n; i++) {
      for (int j = 1; j <= Math.pow(3, i); j++) { print(i + j); }
  }
  ```
  Options: `O(n^2)` / `O(nlogn)` / `O(2^n)` / `O(3^n)`.
  - Reasoning answer: `O(3^n)` — the sum of a geometric series dominated by its last (largest) term, 3^n.
- **Q:** "If an algorithm has a time complexity of O(1), then the complexity of it is?" Options: `constant` / `polynomial` / `exponential` / `none of the mentioned`.
  - Reasoning answer: `constant`.
- **Q:** "If for an algorithm time complexity is given by O(log₂n) then complexity will:" Options: `constant` / `polynomial` / `exponential` / `none of the mentioned`.
  - Reasoning answer: `none of the mentioned` (logarithmic isn't offered as its own option).
- **Q:** "If an algorithm has a time complexity of O(n), then the complexity of it is?" Options: `constant` / `linear` / `exponential` / `none of the mentioned`.
  - Reasoning answer: `linear`.
- **Q:** "If for an algorithm time complexity is given by O((3/2)^n) then complexity will:" Options: `constant` / `quadratic` / `exponential` / `none of the mentioned`.
  - Reasoning answer: `exponential`.
- **Q:** Time complexity of:
  ```java
  int count = 0;
  while (N > 0) { count++; N /= 3; }
  ```
  Options: `O(N)` / `O(N*N)` / `O(NlogN)` / `O(log(N)) base 3` / `O(log(N)) base 2`.
  - Reasoning answer: `O(log(N)) base 3`.
- **Q:** Time complexity of:
  ```java
  public void solve() {
      int i = 1;
      while (i < n) {
          int x = i;
          while (x-- > 0) { /* O(1) op */ }
          i++;
      }
  }
  ```
  Options: `O(nlogn)` / `O(n)` / `O(n sqrt(n))` / `O(n^2)` / `None of the above`.
  - Reasoning answer: `O(n^2)` — inner loop totals `1+2+...+n`.
- **Q:** Time complexity of (watch the `break`):
  ```java
  for (int i = 0; i < N; i++) {
      for (int j = i; j < N; j++) { break; }
  }
  ```
  Options: `O(N*N)` / `O(N*log(N))` / `O(N)` / `O(log(N))` / `None of the above`.
  - Reasoning answer: `O(N)` — the inner loop always breaks on its very first iteration.
- **Q:** Time complexity of:
  ```java
  int a = 0;
  for (int i = 0; i < N; i++) {
      for (int j = N; j > i; j--) { a += i + j; }
  }
  ```
  Options: `O(N)` / `O(N*log(N))` / `O(N*Sqrt(N))` / `O(N*N)`.
  - Reasoning answer: `O(N*N)`.
- **Q:** Time complexity of two back-to-back blocks, one nested, one not:
  ```java
  int a = 0, b = 0;
  for (int i = 0; i < N; i++) { for (int j = 0; j < N; j++) { a += j; } }
  for (int k = 0; k < N; k++) { b += k; }
  ```
  Options: `O(N*N)` / `O(1)` / `O(N)` / `O(N*N*N)`.
  - Reasoning answer: `O(N*N)` — the nested O(N²) block dominates the sequential O(N) block.
- **Q:** Time complexity of:
  ```java
  public void solve(int N) {
      for (int i = 0; i < Math.pow(2, N); i++) {
          int j = i;
          while (j > 0) { j -= 1; }
      }
  }
  ```
  Options: `O(N*N)` / `O(4^N)` / `O(N*(2^N))` / `O(2^N)`.
  - Reasoning answer: `O(4^N)` — summing `i` for `i` from `0` to `2^N - 1` is ~`4^N`/2.
- **Q:** Time complexity of (classic "looks infinite, isn't" trap):
  ```java
  public void function(int n) {
      while (n > 0) { n++; n -= 2; }
  }
  ```
  Options: `Infinite loop` / `O(n)` / `O(nlogn)` / `O(logn)` / `None of the above`.
  - Reasoning answer: `O(n)` — net change per iteration is `-1`, so it does terminate; "Infinite loop" is the distractor.
- **Q:** Time complexity of (watch the inner loop's step direction):
  ```java
  for (int i = 0; i < n; i++) {
      for (int j = i - 1; j >= 0; j++) { ans += i + j; }
  }
  ```
  Options: `O(n)` / `O(n^2)` / `Code will run indefinitely` / `O(1)` / `None of the above`.
  - Key pointer: for `i >= 1`, `j` starts at `i-1 >= 0` and the loop *increments* `j` (`j++`) while the condition is `j >= 0` — `j` only grows, so the inner loop never ends. Reasoning answer: `Code will run indefinitely`.
- **Q:** Time complexity of (check the inner condition at entry):
  ```java
  int sum = 0;
  for (int i = 0; i <= N; i++) {
      for (int j = i; j <= N && j > i; j++) { sum += i; }
  }
  ```
  Options: `O(N^2)` / `O(N)` / `O(NlogN)` / `None of these`.
  - Key pointer: the inner condition `j > i` is false the moment `j == i` (its starting value), so the inner loop body never executes even once. Reasoning answer: `O(N)`.
- **Q:** "What is the time complexity for inserting/deleting at the beginning of the array?" Options: `O(1)` / `O(N)` / `O(logN)` / `O(N^2)`.
  - Reasoning answer: `O(N)` (all subsequent elements must shift).
- **Q:** "What is the time complexity of creating the prefix sum array of an array A of N integers?" Options: `O(1)` / `O(N)` / `O(N^2)` / `O(N^3)`.
  - Reasoning answer: `O(N)`.
- **Q:** Time and space complexity of:
  ```java
  void printSums(int ar[]) {
      int n = ar.length;
      for (int i = 0; i < n; i++) {
          int sum = 0;
          for (int j = i; j < n; j++) { sum = sum + ar[j]; print(sum); }
      }
  }
  ```
  Options: `TC=O(N), SC=O(1)` / `TC=O(N^2), SC=O(1)` / `TC=O(N), SC=O(N)` / `TC=O(N^2), SC=O(N)`.
  - Reasoning answer: `TC=O(N^2), SC=O(1)`.
- **Q:** Same goal as above (print sum of every subarray) but using a precomputed prefix array:
  ```java
  void printSums(int ar[]) {
      int n = ar.length;
      int[] pf = new int[n];
      pf[0] = ar[0];
      for (int i = 1; i < n; i++) pf[i] = pf[i-1] + ar[i];
      for (int i = 0; i < n; i++) {
          for (int j = i; j < n; j++) {
              print(i == 0 ? pf[j] : pf[j] - pf[i-1]);
          }
      }
  }
  ```
  Options: `TC=O(N), SC=O(N)` / `TC=O(N^2), SC=O(N)` / `TC=O(N), SC=O(N^2)` / `TC=O(N^2), SC=O(N^2)`.
  - Reasoning answer: `TC=O(N^2), SC=O(N)` — the prefix array makes each *individual* subarray sum O(1), but you still print one value per subarray (O(N²) of them), while using only O(N) extra space for `pf[]`.
- **Q:** Time complexity of:
  ```java
  ArrayList<Integer> v = new ArrayList<>();
  for (int i = 0; i < n; i++) v.add(i);
  Collections.sort(v);
  ```
  Options: `O(n)` / `O(nlogn)` / `O(1)` / `O(n^2)` / `None of the above`.
  - Reasoning answer: `O(nlogn)` — sorting dominates the O(n) build loop.
- **Q:** Time complexity of:
  ```java
  HashSet<Integer> s = new HashSet<>();
  for (int j = 0; j < n; j++) s.add(j);
  ```
  Options: `O(n)` / `O(logn)` / `O(nlogn)` / `O(n^2)` / `None of the above`.
  - Reasoning answer: `O(n)` — HashSet insert is O(1) average.
- **Q:** Time complexity of:
  ```java
  int function(int n) {
      if (n % 2 == 0) return 0;
      return function(n - 1) + function((int) Math.floor(n / 2.0));
  }
  ```
  Options: `O(n)` / `O(logn)` / `O(1)` / `None of these` / `O(n^2)`.
  - Key pointer: `n - 1` is even whenever `n` is odd, so that branch returns at once; only the `n / 2` branch recurses, giving `O(log n)`, which is `None of these` here.
- **Q:** Given `n >= m, n > m`, what is the time complexity of this C++-style GCD function (Θ/Ω notation)?
  ```cpp
  int gcd(int n, int m) {
      if (n % m == 0) return m;
      if (n < m) swap(n, m);
      while (m > 0) { n = n % m; swap(n, m); }
      return n;
  }
  ```
  Options: `Θ(logn)` / `Ω(n)` / `Θ(loglogn)` / `Θ(sqrt(n))`.
  - Key pointer: this is Euclid's algorithm — by Lamé's theorem its running time is `Θ(log(min(n,m)))`, matching `Θ(logn)`.

---
- **Q:** What is the time complexity of:
  ```java
  public static void function(int n) {
      for (int i = 0; i < n; i++) {
          int j = 0;
          while (j <= i) {
              print(i + j);
              j++;
          }
          i = n;
      }
  }
  ```
  Options: `O(1)` / `O(n^2)` / `O(n)` / `O(n * log(n))` / `None of these`.
  - Key pointer: `i = n` makes the outer condition false after its first pass, so the body runs once with i = 0 and the inner loop prints once. `j` is re-initialised each pass, unlike the shared-j snippet. Answer: O(1).
  - **Example:** Input: n = 1000 → Output: `print(0)` runs once, so the complexity is O(1)

## 4. Pattern Printing (Nested Loops)

**Reference:**
- Standard skeleton: outer loop = rows, inner loop(s) = columns (often one for leading spaces, one for the actual characters).
- Hollow shapes: print the character only on the first/last column of a row, or first/last row — else print a space.
- Use `System.out.print()` inside loops, `System.out.println()` once per row.
- Pyramids: row `i` (1-indexed) typically needs `(N-i)` leading spaces and `(2i-1)` symbols for a centered triangle.
- Diamonds = half-pyramid increasing to row N, then mirrored decreasing back to 1.

Each entry below gives the constraints and a sample input/output. Rows are separated by `/` to save space — print each on its own line. Where a note marks spaces visually with `_`, your actual output must use real space characters.

- **Q:** Print Number Pyramid — row `i` has `(N-i)` leading spaces then the numbers `1..i`, each followed by a trailing space. Constraints: `1 <= N <= 100`.
  - **Example:** Input: `N = 3` → Output: `  1 / 1 2 / 1 2 3 ` (row i: N-i spaces, then "1 2 ... i " with a trailing space after each number)
- **Q:** Print N stars in a single line. Constraints: `2 <= N <= 100`.
  - **Example:** Input: `N = 3` → Output: `***`
- **Q:** Print a solid matrix of stars — N rows of M stars each. Constraints: `2 <= N, M <= 100`.
  - **Example:** Input: `N = 3, M = 4` → Output: `****/****/****`
- **Q:** Stair Pattern — row `i` (1..N) has `i` stars, left-aligned. Constraints: `1 <= N <= 100`.
  - **Example:** Input: `N = 4` → Output: `*/**/***/****`
- **Q:** Skip Even Numbers Half Pyramid — row `i`, for `j=1..i`, print `j` if `j` is odd else a space. Constraints: `1 <= N <= 100`.
  - **Example:** Input: `N = 5` → Output: `1 /1_/1_3/1_3_/1_3_5` (using `_` to mark the space positions; row 2 is "1" + a space from j=2 being even)
- **Q:** Two Line Star Pattern — N rows, each row is `*` + `(N-2)` spaces + `*`. Constraints: `2 <= N <= 100`.
  - **Example:** Input: `N = 4` → Output: `*  */*  */*  */*  *` (2 spaces between the stars on every row)
- **Q:** Leading-space star pyramid — row `i` has `(N-i)` leading spaces then `i` stars (right-aligned solid triangle). Constraints: `1 <= N <= 100`.
  - **Example:** Input: `N = 3` → Output: `  */ **/***`
- **Q:** Inverted Numeric Pyramid — row 1 has `1..N`, each subsequent row drops the last number, single-space separated, no trailing space. Constraints: `1 <= N <= 100`.
  - **Example:** Input: `N = 4` → Output: `1 2 3 4/1 2 3/1 2/1`
- **Q:** Numeric Stair Pattern — row `i` has `1..i`, single-space separated, no extra trailing space. Constraints: `1 <= N <= 100`.
  - **Example:** Input: `N = 3` → Output: `1/1 2/1 2 3`
- **Q:** Inverted Half Pyramid of stars — row 1 has `N` stars, each subsequent row has one fewer, no leading spaces. Constraints: `1 <= N <= 100`.
  - **Example:** Input: `N = 4` → Output: `****/***/**/*`
- **Q:** Leading-spaces inverted pyramid — row 1 has `N` stars and 0 leading spaces; each next row has one fewer star and one more leading space. Constraints: `1 <= N <= 100`.
  - **Example:** Input: `N = 3` → Output: `***/ **/  *`
- **Q:** Hollow Pyramid — row `i` (of N) has `(N-i+1)` stars, then `2*(i-1)` spaces, then `(N-i+1)` stars (so row 1 is fully solid). Constraints: `2 <= N <= 100`.
  - **Example:** Input: `N = 3` → Output: `***/** **/* ****` (row 1: 3 stars; row 2: 2 stars, 2 spaces, 2 stars; row 3: 1 star, 4 spaces, 1 star)
  - Key pointer: this is the one "Full Pyramid" variant where row 1 (widest) is on top and fully solid, unlike the standard pyramid which narrows going up.
- **Q:** Star Pattern II — hollow inverted right triangle: row 1 is `N` stars; row `i` (2..N-1) is `*`, then `N-i-1` spaces, then `*`; the last row is a single `*`. Constraints: `1 <= N <= 1000`.
  - **Example:** Input: `N = 4` → Output: `****/* */**/*`
- **Q:** Photo Frame Pattern — a hollow square: full row of `N` stars, then `(N-2)` middle rows of `*` + `(N-2)` spaces + `*`, then a full row of `N` stars again. Constraints: `3 <= N <= 100`.
  - **Example:** Input: `N = 4` → Output: `****/*  */*  */****`
- **Q:** Hollow Inverted Pyramid — mirrors the Hollow Pyramid but narrow-at-top: row `i` has `i` stars, `2*(N-i)` spaces, `i` stars (row N is fully solid). Constraints: `2 <= N <= 100`.
  - **Example:** Input: `N = 3` → Output: `*    */**  **/******` (row 1: 1 star, 4 spaces, 1 star; row 2: 2 stars, 2 spaces, 2 stars; row 3: 6 stars solid)
- **Q:** Full Numeric Pyramid — row `i` (of N) occupies `2N-1` slots; it has `2i-1` numbers centered, rising from `i` at the edges to `2i-1` at the center then falling back to `i`, padded with `0` elsewhere, each number/zero followed by exactly one space. Constraints: `2 <= N <= 100`.
  - **Example:** Input: `N = 3` → Output: `0 0 1 0 0 /0 2 3 2 0 /3 4 5 4 3 ` *(row i has values i, i+1, ..., 2i-1, ..., i+1, i centered in 2N-1 slots)*
- **Q:** Full Pyramid of stars — row `i` has `(N-i)` leading spaces then `i` stars, each star followed by exactly one space. Constraints: `2 <= N <= 100`.
  - **Example:** Input: `N = 3` → Output: `  * / * * /* * * `
- **Q:** Hollow Inverted Half Pyramid — row `i` (1..N-1) is `*`, then `N-i` spaces, then `*`; the last row is a single `*`. Constraints: `2 <= N <= 100`.
  - **Example:** Input: `N = 3` → Output: `*  */* */*` (row1: 2 spaces between; row2: 1 space between; row3: single star)
- **Q:** Different Number Triangle — row `i` uses multiplier `m = N-i+1`; values are `m, 2m, 3m, ..., (2i-1)*m`, centered in `2N-1` slots, `0` elsewhere, single-space separated with a trailing space. Constraints: `2 <= N <= 100`.
  - **Example:** Input: `N = 2` → Output: `0 2 0 /1 2 3 ` (row1: m=2, single value "2" centered; row2: m=1, values "1 2 3")
- **Q:** Half Diamond — `2N-1` rows total: stars increase 1..N then decrease back N-1..1, left-aligned, no trailing spaces. Constraints: `2 <= N <= 100`.
  - **Example:** Input: `N = 3` → Output: `*/**/***/**/*`
- **Q:** Inverted Full Pyramid — row `i` has `(i-1)` leading spaces then `(N-i+1)` stars, each star followed by exactly one trailing space. Constraints: `2 <= N <= 100`.
  - **Example:** Input: `N = 3` → Output: `* * * / * */  * `
- **Q:** (Recursive/arithmetic pattern, not pure nested-loop) "Print three times" — given N, print a palindromic sequence: count down from N to 1, then immediately count back up from 1 to N appended to the previous down-run, repeated/nested per the examples (`N=2` → `2 1 2 1 2`; `N=3` → `3 2 1 2 1 2 3 2 1 2 1 2 3`). Base case N=1 just prints `1`. Constraints: `1 <= N <= 10`.
  - **Example:** Input: `N = 2` → Output: `2 1 2 1 2`
  - **Example:** Input: `N = 3` → Output: `3 2 1 2 1 2 3 2 1 2 1 2 3`
  - Key pointer: this is naturally recursive — `pattern(n)` roughly expands to `n, pattern(n-1), n` where `pattern(1) = 1`; trace small cases by hand before coding.

---

## 5. Arrays — Basics

**Reference:**
- Arrays are objects: a method receives a copy of the reference (Java is always pass-by-value), so mutating elements affects the caller's array but reassigning the parameter does not.
- `arr.length` (no parens, it's a field, not a method — unlike `String.length()`/`List.size()`).
- Reverse in-place: two pointers from both ends, swap and move inward.
- Rotation by k: `k %= n` first, then reverse-whole + reverse-two-halves trick, O(n) time O(1) space.
- Common O(1)-space tricks: use array itself as a hash (place value v at index v-1) for "missing/duplicate" problems; XOR for "find the unique element" problems.
- Compare boxed types (`Integer[]`) with `.equals()`, not `==` (autoboxing caches only -128..127).

- **Q:** Insert a value Y at 1-based position X in an array, shifting elements right.
  - **Example:** Input: `A = [1, 2, 4, 5]`, `X = 3`, `Y = 3` → Output: `[1, 2, 3, 4, 5]`
- **Q:** Find max and min of an array in a single pass.
  - **Example:** Input: `[3, 9, -2, 7]` → Output: `max = 9, min = -2`
- **Q:** Compute sum of all elements in an array.
  - **Example:** Input: `[1, 2, 3, 4]` → Output: `10`
- **Q:** Given a `final` (read-only) array A and integer B, return a new array where each element is `A[i]+B` without modifying A.
  - **Example:** Input: `A = [1, 2, 3]`, `B = 10` → Output: `[11, 12, 13]` (A stays `[1, 2, 3]`)
- **Q:** Print only the negative elements, preserving relative order.
  - **Example:** Input: `[3, -1, 4, -5, -2]` → Output: `-1 -5 -2` (printed)
- **Q:** Find the absolute difference between the count of even and odd elements.
  - **Example:** Input: `[1, 2, 3, 4, 6]` → Output: `1` (3 evens, 2 odds)
- **Q:** Split an array into two lines: odd elements and even elements, preserving order.
  - **Example:** Input: `[1, 2, 3, 4, 5, 6]` → Output: line 1 `1 3 5`, line 2 `2 4 6`
- **Q:** Remove the element at 1-based position X and print the resulting array.
  - **Example:** Input: `[10, 20, 30, 40]`, `X = 2` → Output: `[10, 30, 40]`
- **Q:** Return the product of all elements in an integer array (function-only).
  - **Example:** Input: `[2, 3, 4]` → Output: `24`
- **Q:** Return a new array containing the reverse of the input array.
  - **Example:** Input: `[1, 2, 3]` → Output: `[3, 2, 1]`
- **Q:** Rotate an array B times to the right (e.g. `[1,2,3,4]` rotated by 2 → `[3,4,1,2]`).
  - Key pointer: use `B %= n` first; reverse the whole array, then reverse the two parts.
  - **Example:** Input: `A = [1, 2, 3, 4, 5]`, `B = 2` → Output: `[4, 5, 1, 2, 3]`
- **Q:** Find the sum of an array's max and min elements.
  - **Example:** Input: `[4, -2, 7, 1]` → Output: `5` (7 + (-2))
- **Q:** Count occurrences of value B in an array (linear search).
  - **Example:** Input: `A = [2, 5, 2, 2, 8]`, `B = 2` → Output: `3`
- **Q:** Find the second largest element, or -1 if none exists (careful with duplicate max values).
  - **Example:** Input: `[3, 7, 7, 5]` → Output: `5`
- **Q:** What is the output of this code?
  ```java
  static void fun(int[] arr) { arr[3] = 98; return; }
  public static void main(String[] args) {
      int[] arr = {10,20,30,40,50};
      fun(arr);
      System.out.println(arr[3]);
  }
  ```
  - Key pointer: the method gets a copy of the reference to the same array — output is 98, not 40.
  - **Example:** Input: `arr = {10, 20, 30, 40, 50}`, then `fun(arr)` → Output: `98`
- **Q:** You can increase any single array element by 1 per second; find minimum time to make all elements equal.
  - Key pointer: answer = sum(max - A[i]) for all i.
  - **Example:** Input: `A = [3, 1, 2]` → Output: `3` (0 + 2 + 1)
- **Q:** Return the max product from any pair A[i]*A[j] (i≠j), array may contain negatives.
  - Key pointer: must also consider the two most-negative elements, not just the two largest positives.
  - **Example:** Input: `A = [-10, -9, 1, 3]` → Output: `90` (-10 × -9)
- **Q:** Given array A, return count of elements that have at least one strictly greater element.
  - Key pointer: N minus the count of elements equal to the max.
  - **Example:** Input: `A = [1, 2, 2, 3]` → Output: `3`
- **Q:** Given array A and B, is there a pair (i,j) with A[i]+A[j]==B? (O(n) via HashSet.)
  - **Example:** Input: `A = [1, 4, 6, 9]`, `B = 10` → Output: `true` (1 + 9)
- **Q:** Reverse array A within inclusive range [B,C] (two-pointer swap).
  - **Example:** Input: `A = [1, 2, 3, 4, 5]`, `B = 2`, `C = 4` (1-based) → Output: `[1, 4, 3, 2, 5]`
- **Q:** Does any pair of *consecutive* elements in an array repeat? (Non-adjacent duplicates don't count.)
  - **Example:** Input: `[1, 2, 2, 3]` → Output: `true`
- **Q:** Given array A, return B[i] = cube of A[i].
  - **Example:** Input: `A = [1, -2, 3]` → Output: `[1, -8, 27]`
- **Q:** Return a new array where each element is the frequency count of A[i] in the original array.
  - Key pointer: compare boxed `Integer`/object elements with `.equals()`, not `==`.
  - **Example:** Input: `A = [2, 5, 2, 7]` → Output: `[2, 1, 2, 1]`
- **Q:** N beggars in a row; Q donation events each add amount P to all beggars in range [L,R]. Compute final amount per beggar efficiently.
  - Key pointer: difference array — add P at L, subtract P at R+1, prefix-sum at the end.
  - **Example:** Input: `N = 5`, events `(L=1, R=3, P=10)`, `(L=2, R=5, P=5)` → Output: `[10, 15, 15, 5, 5]`
- **Q:** Find max of |A[i]-A[j]| + |i-j| over all pairs i,j.
  - Key pointer: split by removing absolute values into two cases — (A[i]+i)-(A[j]+j) and (A[i]-i)-(A[j]-j) — track running max/min of each.
  - **Example:** Input: `A = [1, 3, 6]` → Output: `7` (i=0, j=2: |1-6| + |0-2| = 5 + 2)
- **Q:** Given a number as an array of digits (MSD first), return the array representing number+1.
  - Key pointer: leading zeros allowed in input but never in output.
  - **Example:** Input: `[1, 2, 9]` → Output: `[1, 3, 0]` (129 + 1 = 130)
- **Q:** Given a binary string, flip at most one contiguous subrange to maximize count of 1s; return lexicographically smallest valid [L,R], or empty if no flip helps.
  - **Example:** Input: `"010"` (0-based indices) → Output: `[0, 0]` (flipping index 0 gives `"110"`, which has the max of 2 ones and is the lexicographically smallest valid range)
- **Q:** Given array A and integer B, find minimum swaps to bring all elements ≤B together (swaps between any two elements).
  - Key pointer: sliding window of size k=count(≤B); the answer is the minimum number of "bad" elements (>B) in any window of that size.
  - **Example:** Input: `A = [1, 5, 2, 6, 3]`, `B = 3` → Output: `1` (swap 5 with 3)
- **Q:** Given array A (permutation-like with B left-rotation counts), for each count return A rotated that many times, as rows of a result matrix.
  - **Example:** Input: `A = [1, 2, 3]`, `B = [0, 1, 2]` (left rotations) → Output: rows `[1, 2, 3]`, `[2, 3, 1]`, `[3, 1, 2]`
- **Q:** Given a non-negative integer array, arrange elements (as strings) to form the largest concatenated number.
  - Key pointer: sort with comparator `(a+b) vs (b+a)` as strings — not numeric/lexicographic order.
  - **Example:** Input: `[3, 30, 34, 5, 9]` → Output: `"9534330"`
- **Q:** Given array A, find the maximum product of any three elements.
  - Key pointer: consider both the three largest values AND the two smallest (most negative) × the largest.
  - **Example:** Input: `A = [-10, -10, 5, 2]` → Output: `500` (-10 × -10 × 5)
- **Q:** Given array A, find the majority element (appears > N/2 times).
  - Key pointer: Boyer-Moore voting algorithm.
  - **Example:** Input: `[2, 2, 1, 2]` → Output: `2`
- **Q:** Given a read-only array, find an element occurring > N/3 times, in O(1) extra space (-1 if none).
  - Key pointer: generalized Boyer-Moore with up to 2 candidates, since >N/3 can have at most 2 such elements.
  - **Example:** Input: `[1, 2, 1, 3, 1, 4]` (N = 6) → Output: `1` (appears 3 times, which is > 2)
- **Q:** Find the first missing positive integer in an unsorted array, in O(n) time, O(1) space.
  - Key pointer: use the array itself as a hashmap — place v at index v-1 by swapping, then scan for the first mismatch.
  - **Example:** Input: `[3, 4, -1, 1]` → Output: `2`
- **Q:** Given a histogram of bar heights, compute total trapped rainwater.
  - Key pointer: two-pointer with running leftMax/rightMax avoids extra prefix/suffix arrays.
  - **Example:** Input: `[0, 1, 0, 2]` → Output: `1` (1 unit trapped above index 2)
- **Q:** Implement "next permutation" in-place (rearrange to next lexicographically greater; wrap to ascending if none).
  - **Example:** Input: `[1, 3, 2]` → Output: `[2, 1, 3]`
- **Q:** Count total occurrences of digit '1' across all integers from 0 to A.
  - **Example:** Input: `A = 12` → Output: `5` (1, 10, 11 contributes 2, 12)
- **Q:** Given array of ints, find a "Noble Integer" p such that exactly p elements are strictly greater than p; return 1/-1.
  - **Example:** Input: `A = [3, 2, 1, 3]` → Output: `1` (p = 2, and exactly 2 elements, both 3s, are greater than 2)
- **Q:** Sort an array with values 0/1/2 in-place (Dutch National Flag / Sort Colors), no library sort.
  - Key pointer: three pointers (low, mid, high), single O(N) pass.
  - **Example:** Input: `[2, 0, 2, 1, 1, 0]` → Output: `[0, 0, 1, 1, 2, 2]`
- **Q:** Determine whether an array can be rearranged into an arithmetic progression.
  - **Example:** Input: `[3, 1, 5, 7]` → Output: `true` (sorted: 1, 3, 5, 7 with common difference 2)
- **Q:** Given array A, find max sum of a strictly increasing contiguous subarray.
  - Key pointer: reset running sum whenever current element isn't strictly greater than previous.
  - **Example:** Input: `[1, 2, 3, 2, 5]` → Output: `7` (subarray `[2, 5]`; `[1, 2, 3]` gives 6)
- **Q:** Given array A and integer B, find max K such that no subarray of size K has sum > B.
  - Key pointer: binary search on K with a sliding-window/greedy feasibility check.
  - **Example:** Input: `A = [1, 2, 3, 4]`, `B = 5` → Output: `1` (size-2 subarray `[2, 3]` = 5 is fine, but `[3, 4]` = 7 > 5 for K = 2)
- **Q:** Given array of glass volumes and jug capacity B, pour from either end of the queue; find max glasses fully filled.
  - Key pointer: two-pointer/greedy, pick whichever end's required pour is smaller.
  - **Example:** Input: glass volumes `[2, 4, 3]`, `B = 5` → Output: `2` (take 2 from left, then 3 from right; 4 does not fit)
- **Q:** A cars parked in a row; for each car find number of ways to rent a contiguous subarray including it.
  - Key pointer: `(i+1) * (A-i)` — choices for left boundary × choices for right boundary.
  - **Example:** Input: `A = 4` cars, car index `i = 1` (0-based) → Output: `6` (2 × 3)
- **Q:** Given array, find count of indices such that removing that element makes sum of even-indexed and odd-indexed elements equal.
  - Key pointer: removing shifts parity of subsequent elements; use prefix even/odd sums for O(1) per index.
  - **Example:** Input: `[2, 1, 6, 4]` → Output: `1` (removing index 1 gives `[2, 6, 4]`: 2 + 4 = 6 = 6)

---
- **Q:** Is It Identity Matrix? Given an N x N square integer matrix A (2 <= N <= 1000) whose entries are 0 or 1, return 1 if A is an identity matrix (every main-diagonal element A[i][i] equals 1 and every other element equals 0), else return 0.
  - Key pointer: scan all cells once; count cells that match the identity rule (diagonal == 1, off-diagonal == 0) and compare with N*N.
  - **Example:** Input: `A = [[1,0],[0,1]]` → Output: `1`; `A = [[0,0,1],[0,1,0],[1,0,0]]` → Output: `0`
- **Q:** Matrix Transpose. Given a 2D integer array A (1 <= rows, cols <= 1000, 1 <= A[i][j] <= 1000), return its transpose, where row i and column j are swapped (result[j][i] = A[i][j]).
  - Key pointer: the result has dimensions cols x rows; assign result[j][i] = A[i][j].
  - **Example:** Input: `A = [[1,2,3],[4,5,6],[7,8,9]]` → Output: `[[1,4,7],[2,5,8],[3,6,9]]`
- **Q:** Matrix Multiplication. Given integer matrices A (M x N) and B (N x P), with 1 <= M, N, P <= 100 and -100 <= A[i][j], B[i][j] <= 100, return the M x P matrix C = AB, where C[i][j] = sum over k of A[i][k] * B[k][j].
  - Key pointer: triple loop over i (rows of A), j (cols of B), k (shared dimension N), accumulating A[i][k] * B[k][j] into C[i][j].
  - **Example:** Input: `A = [[1,2],[3,4],[7,8]]`, `B = [[5,6],[7,8]]` → Output: `[[19,22],[43,50],[91,106]]`
- **Q:** Row & Column Sums. Given an N x M matrix A (1 <= N, M <= 1000, 1 <= A[i][j] <= 1000), return an array of size N + M: the first N elements are the sums of each row, and the next M elements are the sums of each column.
  - Key pointer: one pass over the matrix accumulating into rowSum[i] and colSum[j] simultaneously.
  - **Example:** Input: `A = [[1,2],[4,5],[8,9]]` → Output: `[3, 9, 17, 13, 16]` (rows 3, 9, 17; columns 13, 16)
- **Q:** Matrix Scalar Product. Given an N x M matrix A (1 <= N, M <= 1000, 1 <= A[i][j] <= 1000) and an integer B (1 <= B <= 1000), return the matrix obtained by multiplying every element of A by B.
  - Key pointer: element-wise multiplication; build a new matrix of the same shape (no division or transposition needed).
  - **Example:** Input: `A = [[1,2,3],[4,5,6],[7,8,9]]`, `B = 2` → Output: `[[2,4,6],[8,10,12],[14,16,18]]`
- **Q:** Main Diagonal Sum. Given an N x N integer matrix A (1 <= N <= 1000, -1000 <= A[i][j] <= 1000), return the sum of the main diagonal elements A[i][i].
  - Key pointer: a single loop over i from 0 to N-1 adding A[i][i]; O(N) time.
  - **Example:** Input: `A = [[1,-2,-3],[-4,5,-6],[-7,-8,9]]` → Output: `15` (1 + 5 + 9)
- **Q:** All Diagonal Sum. Given a 2D array A of dimension N x N (1 <= N <= 1000, 1 <= A[i][j] <= 10^6), return an array arr where arr[i] is the sum of the i-th anti-diagonal: the first diagonal is A[0][0], the second is A[0][1] + A[1][0], the third is A[0][2] + A[1][1] + A[2][0], and so on through the 2N-1 diagonals.
  - Key pointer: every cell (r, c) belongs to diagonal r + c, so add A[r][c] into arr[r + c] in one double loop.
  - **Example:** Input: `A = [[70,60,11],[60,19,28],[71,10,79]]` → Output: `[70, 120, 101, 38, 79]`
- **Q:** Odd Negative Inc. Given an integer array A of size N (1 <= N <= 10^5, -10^9 <= A[i] <= 10^9), return the odd negative integers of A in increasing order.
  - Key pointer: filter elements that are negative and odd (in Java, check `x % 2 != 0` since -3 % 2 == -1), then sort ascending.
  - **Example:** Input: `A = [15,-14,-17,8,8,-15,-1,33,-12,4,-9]` → Output: `[-17, -15, -9, -1]`; `A = [1,-1,-5,2,-6,-7,8,-3]` → Output: `[-7, -5, -3, -1]`
- **Q:** Count Of More Than One. Given an integer array A of size N (1 <= N <= 10^3, 1 <= A[i] <= 10^6), return the number of array elements (counted with multiplicity) whose value occurs more than once in A.
  - Key pointer: build a frequency map first, then sum the frequencies of all values whose count is at least 2.
  - **Example:** Input: `A = [7,1,7,5,8,9,4,4,5,2,1,4,10,7]` → Output: `10` (7 x3, 1 x2, 5 x2, 4 x3)
- **Q:** Range Sum Query. Given an integer array A of length N (1 <= N, M <= 10^5, 1 <= A[i] <= 10^9, 0 <= L <= R < N) and a 2D array B of M rows, each row [L, R] (0-indexed), return for each query the sum A[L] + A[L+1] + ... + A[R].
  - Key pointer: build a prefix-sum array pre[i+1] = pre[i] + A[i] once, then answer each query in O(1) as pre[R+1] - pre[L]; use long for sums.
  - **Example:** Input: `A = [1,2,3,4,5]`, `B = [[0,3],[1,2]]` → Output: `[10, 5]`; `A = [2,2,2]`, `B = [[0,0],[1,2]]` → Output: `[2, 4]`
- **Q:** Given an N×N matrix A, return its anti-diagonals as a (2N-1)×N matrix: row d holds all elements with i + j = d, placed in column position i (remaining cells filled with 0).
  - Key pointer: for each cell (i,j) write `res[i+j][pos] = A[i][j]`, where `pos = i - max(0, d - n + 1)` for d = i + j.
  - **Example:** Input: `[[1,2,3],[4,5,6],[7,8,9]]` → Output: `[[1,0,0],[2,4,0],[3,5,7],[6,8,0],[9,0,0]]`
- **Q:** Rotate an N×N matrix A by 90 degrees clockwise, in place (return the rotated matrix).
  - Key pointer: rotate by layers, or transpose the matrix and then reverse each row (O(N²) time, O(1) extra space).
  - **Example:** Input: `[[1,2],[3,4]]` → Output: `[[3,1],[4,2]]`; Input: `[[1,2,3],[4,5,6],[7,8,9]]` → Output: `[[7,4,1],[8,5,2],[9,6,3]]`
- **Q:** Given an integer A, generate an A×A matrix filled with the values 1 to A² in spiral order (clockwise from the top-left) and return it.
  - Key pointer: maintain top/bottom/left/right boundaries and shrink them after each side is filled.
  - **Example:** Input: `A = 2` → Output: `[[1,2],[4,3]]`; Input: `A = 5` → Output: `[[1,2,3,4,5],[16,17,18,19,6],[15,24,25,20,7],[14,23,22,21,8],[13,12,11,10,9]]`
- **Q:** Given two N×M integer matrices A and B of equal dimensions, return 1 if they are equal (A[i][j] == B[i][j] for all i, j) and 0 otherwise.
  - Key pointer: compare dimensions first, then compare every cell; exit early on the first mismatch.
  - **Example:** Input: `A = [[1,2,3],[4,5,6],[7,8,9]]`, `B = [[1,2,3],[4,5,6],[7,8,9]]` → Output: `1`; with `B = [[1,2,3],[7,8,9],[4,5,6]]` → Output: `0`
- **Q:** Given two N×M integer matrices A and B of the same size, return the matrix C where C[i][j] = A[i][j] + B[i][j].
  - Key pointer: element-wise addition in a nested loop, building a new N×M result.
  - **Example:** Input: `A = [[1,2,3],[4,5,6],[7,8,9]]`, `B = [[9,8,7],[6,5,4],[3,2,1]]` → Output: `[[10,10,10],[10,10,10],[10,10,10]]`
- **Q:** Given two N×M integer matrices A and B of the same size (values up to 10^9 in magnitude), return the matrix A - B (element-wise subtraction, same order as A and B).
  - Key pointer: `res[i][j] = A[i][j] - B[i][j]`; the result keeps the same N×M shape and can contain negatives.
  - **Example:** Input: `A = [[1,2,3],[4,5,6],[7,8,9]]`, `B = [[9,8,7],[6,5,4],[3,2,1]]` → Output: `[[-8,-6,-4],[-2,0,2],[4,6,8]]`
- **Q:** Given an N×M integer matrix A, for every cell with A[i][j] = 0, set its entire row i and entire column j to 0 (return the modified matrix).
  - Key pointer: first record which rows and columns contain a zero (boolean arrays), then zero them in a second pass so newly zeroed cells do not spread the zeros incorrectly.
  - **Example:** Input: `[[1,2,3,4],[5,6,7,0],[9,2,0,4]]` → Output: `[[1,2,0,0],[0,0,0,0],[0,0,0,0]]` (A[1][3] = 0 zeroes row 1 and column 3; A[2][2] = 0 zeroes row 2 and column 2)
- **Q:** Given an array A of N integers and integer B, you may set any single element of A to -1 in one operation. Find the minimum number of operations so that the maximum element of the resulting array equals B; return -1 if it is not possible.
  - Key pointer: the maximum can only be lowered, so if B is not in the array the answer is -1; otherwise every element greater than B must be set to -1, so the answer is that count.
  - **Example:** Input: `A = [2, 4, 3, 1, 5]`, `B = 3` → Output: `2` (set 5 and then 4 to -1, leaving max 3); Input: `A = [1, 4, 2]`, `B = 3` → Output: `-1`
- **Q:** Given N, M, Q and an N×M matrix A filled with 1..N·M in row-major order, process Q queries: type 1 C1 C2 swaps columns C1 and C2; type 2 R1 R2 swaps rows R1 and R2; type 3 X1 Y1 X2 Y2 prints A[X1][Y1] | A[X2][Y2]; type 4 X1 Y1 X2 Y2 prints A[X1][Y1] & A[X2][Y2]. Constraints: 1 ≤ N, M, Q ≤ 10^5. Print the answer of each type 3 or 4 query on its own line.
  - Key pointer: keep row and column permutation arrays (row index map and column index map) so swaps are O(1); each lookup then goes through the maps to the original cell.
  - **Example:** Input: `N=2, M=3, Q=4`, queries `1 2 3`, `3 1 2 2 2`, `2 1 2`, `4 1 2 2 3` → Output: `7` then `2` (after the column swap A = [[1,3,2],[4,6,5]]; OR of 3 and 6 is 7; after the row swap A = [[4,6,5],[1,3,2]]; AND of 6 and 2 is 2)
- **Q:** Given an integer array A of length N where every value satisfies 0 <= A[i] < N and all values are distinct, rearrange the array in place so that A[i] becomes A[A[i]] for every i. Use O(1) extra space.
  - Key pointer: encode each new value into the old slot with `A[i] += (A[A[i]] % N) * N`, then divide every element by N at the end.
  - **Example:** Input: `A = [1, 0]` → Output: `[0, 1]`; `A = [0, 2, 1, 3]` → Output: `[0, 1, 2, 3]`
- **Q:** You are given an array A of N integers. For each index i, compare A[i] with its adjacent left element A[i-1]. Multiply together all values A[i] that are strictly greater than their adjacent left element, and return the product modulo 1e9+7. Index 0 has no left neighbour and never counts. Constraints: 1 <= N <= 1e5, 1 <= A[i] <= 1e9.
  - Key pointer: a single pass with a running product, multiplying only when A[i] > A[i-1]; take mod at every step.
  - **Example:** Input: `A = [5]` → Output: `0` (no element exceeds its left neighbour); `A = [3, 5, 4, 7, 7]` → Output: `35` (5 and 7 qualify, 5*7=35)
- **Q:** Given an integer array A of size N, return the "pretty numbers" in their original relative order. A number is pretty if at least 2 numbers in the array are strictly less than it. Constraints: 1 <= N <= 1e5, 1 <= A[i] <= 1e9.
  - Key pointer: sort a copy; an element is pretty exactly when it is strictly greater than sorted[1] (the second smallest value, duplicates counted), since that means at least two values are smaller than it.
  - **Example:** Input: `A = [3, 3, 6, 3]` → Output: `[6]`; `A = [1, 2, 2, 4, 3]` → Output: `[4, 3]`
- **Q:** Given an integer array A of size N (1 <= N <= 10^5, 0 <= A[i] <= 10^3), for each index i (1-indexed) compute the product of the three largest integers in the prefix A[1..i]. Return array B where B[i] is that product, or -1 if i < 3.
  - Key pointer: keep the top three prefix values in three running variables (max1 >= max2 >= max3) updated in O(1) per element; B[i] = max1*max2*max3 once at least three elements have been seen.
  - **Example:** Input: A = [1, 2, 3, 4, 5] → Output: `[-1, -1, 6, 24, 60]`; Input: A = [10, 2, 13, 4] → Output: `[-1, -1, 260, 520]`
- **Q:** You are given an integer array A of length N (1 ≤ N ≤ 10^3, all distinct, 1 ≤ A[i] ≤ 10^6) and an integer B (1 ≤ B ≤ 10^6). You may remove any elements. Find the minimum number of removals so that the minimum of the remaining array is exactly B. If it is not possible, return -1.
  - Key pointer: B must itself be present in A (otherwise return -1); then every element smaller than B must be removed, so the answer is the count of elements strictly less than B.
  - **Example:** Input: A = [4, 6, 2, 8, 3], B = 3 → Output: `1` (remove 2; the minimum becomes 3). Input: A = [2, 5, 7, 9], B = 6 → Output: `-1` (6 is not in A).
- **Q:** Given a rectangular matrix A of size N × M (2 ≤ N, M ≤ 10^3, 1 ≤ A[i][j] ≤ 10^9), return its boundary elements in anti-clockwise direction, starting from the top-left element.
  - Key pointer: walk the outer ring with four shrinking bounds (top, bottom, left, right): go down the left column, across the bottom row to the right, up the right column, then back left along the top row, shrinking the bounds after each side.
  - **Example:** Input: A = [[11,12,13,14],[15,16,17,18],[19,20,21,22]] → Output: `[11, 15, 19, 20, 21, 22, 18, 14, 13, 12]`. Input: A = [[1,2,3],[4,5,6],[7,8,9]] → Output: `[1, 4, 7, 8, 9, 6, 3, 2]`.

## 6. Prefix Sum / Sliding Window / Two Pointers

**Reference:**
- Prefix sum: `pre[i] = pre[i-1] + A[i]`; range sum `[L,R] = pre[R] - pre[L-1]` — O(1) per query after O(N) build.
- Sliding window (fixed size k): maintain running sum, add new element, subtract the one leaving the window.
- Sliding window (variable size): expand right pointer; shrink left pointer while a constraint is violated.
- Two pointers on a sorted array: start at both ends, move the pointer that helps satisfy the target condition.
- Monotonic deque for window max/min: keep indices in increasing/decreasing value order, evict out-of-window indices from the front.
- Heap-based "k-th largest/smallest" patterns: min-heap of size k for k-th largest, max-heap of size k for k-th smallest.

- **Q:** State the prefix sum recurrence for array A of N integers.
  - Key pointer: `prefSum[i] = prefSum[i-1] + A[i]`.
  - **Example:** Input: `A = [2, 3, 5]` → Output: `prefSum = [2, 5, 10]`
- **Q:** Given a prefix sum array, recover the sum of range [L,R] of the original array.
  - Key pointer: `sum(L..R) = prefSum[R] - prefSum[L-1]`.
  - **Example:** Input: `prefSum = [2, 5, 10, 14]`, `L = 2`, `R = 3` (1-based) → Output: `8` (3 + 5)
- **Q:** Construct a prefix sum array in-place (no new array).
  - **Example:** Input: `A = [2, 3, 5]` → Output: `A = [2, 5, 10]`
- **Q:** Find the "equilibrium index" of an array — where left sum equals right sum (-1 if none; smallest if multiple).
  - **Example:** Input: `[1, 2, 3, 3]` (0-based) → Output: `2` (left sum 3, right sum 3)
- **Q:** Given array A and Q range queries, count how many even numbers fall in each range.
  - Key pointer: prefix-sum array of 0/1 "is-even" flags for O(1) per query.
  - **Example:** Input: `A = [1, 2, 3, 4, 6]`, query `[2, 4]` (1-based) → Output: `2` (elements 2, 3, 4 contain evens 2 and 4)
- **Q:** Given array A, find the product array where each element = product of all others, without division.
  - **Example:** Input: `[1, 2, 3, 4]` → Output: `[24, 12, 8, 6]`
- **Q:** Given array and Q range queries, count elements divisible by 7 (or other fixed number) per range.
  - **Example:** Input: `A = [7, 14, 5, 21, 8]`, query `[1, 4]` (1-based) → Output: `3` (7, 14, 21)
- **Q:** Given array A, find longest subarray of only "magic" elements (divisible by 2 or 3).
  - **Example:** Input: `[2, 3, 5, 6, 7, 9, 1]` → Output: `2` (subarray `[2, 3]`)
- **Q:** Count how many times subsequence "AG" appears in an uppercase string (not necessarily contiguous), mod 1e9+7.
  - Key pointer: track running count of 'A's seen; each 'G' adds current A-count to the answer.
  - **Example:** Input: `"AAGG"` → Output: `4` (2 A's × 2 G's)
- **Q:** Find all "leaders" in an array of N distinct integers — elements strictly greater than everything to their right.
  - **Example:** Input: `[16, 17, 4, 3, 5, 2]` → Output: `[17, 5, 2]`
- **Q:** Find size of smallest subarray containing both the array's max and min values.
  - **Example:** Input: `[3, 1, 4, 1, 5, 9, 2, 6]` → Output: `3` (subarray `[1, 5, 9]`)
- **Q:** Given stock prices array, with only one buy-sell transaction allowed, find max profit.
  - Key pointer: track running min price, compare to (price - minPrice).
  - **Example:** Input: `[7, 1, 5, 3, 6, 4]` → Output: `5` (buy at 1, sell at 6)
- **Q:** Same stock problem but *unlimited* transactions allowed — find max total profit.
  - Key pointer: sum every positive day-over-day price increase — no DP needed.
  - **Example:** Input: `[7, 1, 5, 3, 6, 4]` → Output: `7` (1→5 gives 4, 3→6 gives 3)
- **Q:** Count subarrays (substrings) that start with a specific character.
  - **Example:** Input: `s = "abcab"`, character `'a'` → Output: `7` (5 substrings starting at index 0, 2 starting at index 3)
- **Q:** Count "amazing substrings" — those starting with a vowel, mod 10003.
  - **Example:** Input: `"ABEC"` → Output: `6` (A: 4 substrings, E: 2 substrings)
- **Q:** Determine if an array can be split into even-length subarrays where first and last elements of each are even.
  - **Example:** Input: `[2, 2, 4, 6]` → Output: `true` (split into `[2, 2]` and `[4, 6]`)
- **Q:** Classic bulb/switch puzzle: bulb starts ON; even flips → ON, odd flips → OFF.
  - **Example:** Input: bulb flipped 3 times → Output: `OFF`
- **Q:** Wire connects N bulbs; toggling a switch flips it and all to its right; given initial states, find min switches to turn all on.
  - Key pointer: scan left-to-right tracking flip-count parity; press a switch whenever the effective current state is off.
  - **Example:** Input: states `[OFF, ON, OFF]` → Output: `3` (press switch 0, then 1, then 2)
- **Q:** Given array A and integer B, remove B elements total (each from either end) to maximize sum of removed elements.
  - Key pointer: sliding window — fix how many taken from front (0..B), rest from back, track max.
  - **Example:** Input: `A = [1, 5, 2, 9]`, `B = 2` → Output: `11` (take 2 and 9 from the back)
- **Q:** How many total subarrays does an array of size N have? → N*(N+1)/2.
  - **Example:** Input: `N = 4` → Output: `10`
- **Q:** Return the subarray from index B to C (inclusive).
  - **Example:** Input: `A = [10, 20, 30, 40, 50]`, `B = 1`, `C = 3` (0-based) → Output: `[20, 30, 40]`
- **Q:** Find max sum of a contiguous subarray not exceeding cap B.
  - Key pointer: sliding window, shrink from left whenever sum exceeds B.
  - **Example:** Input: `A = [1, 2, 3, 4]`, `B = 6` → Output: `6` (subarray `[1, 2, 3]`)
- **Q:** Find the sum of the sums of all subarrays of an array.
  - Key pointer: A[i] contributes `A[i] * (i+1) * (n-i)` to the total.
  - **Example:** Input: `[1, 2, 3]` → Output: `20` (1 + 3 + 6 + 2 + 5 + 3)
- **Q:** Generate and return all subarrays of a given array as a 2D array.
  - **Example:** Input: `[1, 2, 3]` → Output: `[[1], [1, 2], [1, 2, 3], [2], [2, 3], [3]]`
- **Q:** Given binary array A and B, find all indices that can be the center of a (2B+1)-length alternating (no two adjacent equal) subarray.
  - **Example:** Input: `A = [1, 0, 1, 0, 1, 1]`, `B = 1` (0-based) → Output: `[1, 2, 3]`
- **Q:** A subarray is "good" if (even length AND sum < B) OR (odd length AND sum > B). Count good subarrays.
  - **Example:** Input: `A = [1, 2, 3]`, `B = 3` → Output: `1` (only `[1, 2, 3]`, odd length with sum 6 > 3)
- **Q:** Count subarrays with sum strictly less than B.
  - **Example:** Input: `A = [1, 2, 3]`, `B = 5` → Output: `4` (`[1]`, `[2]`, `[3]`, `[1, 2]`)
- **Q:** Given array A, find max sum achievable after exactly B operations, each replacing one element with its negation (same element reusable).
  - Key pointer: greedily negate the smallest (most negative) each time via a min-heap; handle leftover odd B.
  - **Example:** Input: `A = [3, -1, 2]`, `B = 2` → Output: `4` (negate -1 and then back, or the same element twice)
- **Q:** An array is "special" if some index equals the median of elements before or after it — determine if given array is special.
  - **Example:** Input: `[1, 2, 3]` → Output: `false` (no index equals the median of its before-part or after-part)
- **Q:** Given N×M matrix (rows and columns sorted ascending) and integer B, find the B-th smallest element.
  - **Example:** Input: `[[1, 3], [2, 4]]`, `B = 3` → Output: `3`
- **Q:** N people in a queue (distinct priorities), each at most B places from correct sorted position — sort in O(N log B).
  - Key pointer: maintain a min-heap of size ~B+1.
  - **Example:** Input: `[3, 2, 1, 5, 4]`, `B = 2` → Output: `[1, 2, 3, 4, 5]`
- **Q:** Given a stream of integers, after each new number compute the running median.
  - Key pointer: two heaps — max-heap for lower half, min-heap for upper half, keep balanced.
  - **Example:** Input: stream `5, 2, 8, 1` → Output: `[5, 3.5, 5, 3.5]`
- **Q:** Given array of rope lengths, find min total cost to connect all into one rope (cost = sum of lengths joined).
  - Key pointer: always combine the two smallest via a min-heap (Huffman-style).
  - **Example:** Input: `[4, 3, 2, 6]` → Output: `29` (2+3=5, then 4+5=9, then 6+9=15; 5+9+15=29)
- **Q:** For each prefix of array B, find the A-th largest element in that prefix (-1 if fewer than A elements).
  - Key pointer: maintain a min-heap of size A.
  - **Example:** Input: `A = 2`, `B = [3, 1, 4]` → Output: `[-1, 1, 3]`
- **Q:** Given a list of 2D points and integer B, find the B points closest to the origin.
  - Key pointer: max-heap of size B.
  - **Example:** Input: points `[(3, 4), (1, 1), (-2, 2)]`, `B = 2` → Output: `[[1, 1], [-2, 2]]`
- **Q:** Given a sorted array A (may have duplicates) and B, count index pairs (i,j), i≠j, with A[i]+A[j]=B, mod 1e9+7.
  - Key pointer: use frequency counts + two pointers (not a plain hashmap) since duplicates matter.
  - **Example:** Input: `A = [1, 1, 2, 3, 3]`, `B = 4` → Output: `4` (two 1s × two 3s)
- **Q:** Given sorted distinct array A and B, count "rectangles" (length×breadth pairs from A) with area strictly < B.
  - **Example:** Input: `A = [1, 2, 3]`, `B = 5` → Output: `2` (pairs (1,2) and (1,3); (2,3) has area 6)
- **Q:** Find three integers whose sum is closest to a target B (3Sum Closest).
  - Key pointer: sort, fix one element, two pointers on the remainder.
  - **Example:** Input: `A = [-1, 2, 1, -4]`, `B = 1` → Output: `2` (-1 + 2 + 1)
- **Q:** Count all distinct pairs with absolute difference equal to B.
  - **Example:** Input: `A = [1, 5, 3, 4, 2]`, `B = 2` → Output: `3` (1-3, 3-5, 2-4)
- **Q:** Find all unique triplets summing to 0, no duplicate triplets (3Sum).
  - Key pointer: sort, fix one element, two pointers, skip duplicate values.
  - **Example:** Input: `[-1, 0, 1, 2, -1, -4]` → Output: `[[-1, -1, 2], [-1, 0, 1]]`
- **Q:** Container With Most Water — find two lines + x-axis forming max-area container.
  - Key pointer: two pointers from both ends, always move the shorter line inward.
  - **Example:** Input: `[1, 8, 6, 2, 5, 4, 8, 3, 7]` → Output: `49` (heights 8 and 7, width 7)

---
- **Q:** Given an array A of N integers and integer B (B ≤ N), find the index of the first element of the subarray of length B that has the least average. Return the 0-based index.
  - Key pointer: minimise the window sum instead of the average (same length), using a fixed-size sliding window; ties are not an issue because only the minimum sum matters.
  - **Example:** Input: `A = [3, 7, 90, 20, 10, 50, 40]`, `B = 3` → Output: `3` (subarray [20, 10, 50] has average 26.67, the least of all length-3 subarrays)
- **Q:** Given an array A of N integers, return the longest subarray containing only non-negative elements. If several have the same maximum length, return the one with the smallest starting index. It is guaranteed an answer exists.
  - Key pointer: scan once, tracking the start of the current run of non-negatives; update the answer only on strictly longer runs so the earliest start wins.
  - **Example:** Input: `A = [5, 6, -1, 7, 8]` → Output: `[5, 6]`; Input: `A = [1, 2, 3, 4, 5, 6]` → Output: `[1, 2, 3, 4, 5, 6]`
- **Q:** Given a binary string A (only '0' and '1'), you may swap one '0' with one '1' at most once (the two characters need not be adjacent). Return the length of the longest run of consecutive '1's that can be achieved.
  - Key pointer: for each '0' at position i, the candidate run is left[i-1] + right[i+1] + 1 where left/right are the lengths of consecutive 1s ending before i and starting after i, capped at the total number of 1s; if there is no '0' or no '1' the answer is the length of the string or 0.
  - **Example:** Input: `A = "111000"` → Output: `3`; Input: `A = "111011101"` → Output: `7`
- **Q:** Given an integer array A of N elements, count the triplets (i, j, k) with i < j < k and A[i] < A[j] < A[k].
  - Key pointer: fix the middle index j, count the smaller values to its left and the larger values to its right, and add their product; this is O(N²) and avoids checking all triplets.
  - **Example:** Input: `A = [1, 2, 4, 3]` → Output: `2` (triplets (1,2,4) and (1,2,3))
- **Q:** Given two integer arrays A (tree heights) and B (costs), both of length N ≥ 3, choose three trees at indices p < q < r with A[p] < A[q] < A[r] and return the minimum total cost B[p] + B[q] + B[r]; return -1 if no such triple exists.
  - Key pointer: fix the middle tree q, take the cheapest valid left tree (A[p] < A[q]) and the cheapest valid right tree (A[r] > A[q]) with prefix and suffix minimum scans, giving O(N) or O(N log N) overall.
  - **Example:** Input: `A = [1, 3, 5]`, `B = [1, 2, 3]` → Output: `6`; Input: `A = [1, 6, 4, 2, 6, 9]`, `B = [2, 5, 7, 3, 2, 7]` → Output: `7` (trees 0, 3, 4 with A = 1, 2, 6)
- **Q:** Given an array A of N integers and Q range queries [L, R] (0-based, inclusive), return for each query the sum of the elements at even indices (0-based) inside A[L..R].
  - Key pointer: prefix sums over even-indexed elements only (`pe[i] = pe[i-1] + (i even ? A[i] : 0)`), so each query is `pe[R] - pe[L-1]`.
  - **Example:** Input: `A = [1, 2, 3, 4, 5]`, queries `[[0, 2], [1, 4]]` → Output: `[4, 8]` (indices 0 and 2 give 1 + 3; indices 2 and 4 give 3 + 5)
- **Q:** You are given an integer array A of size N and a 2D array Q where each query [L, R] (1-indexed) asks for the number of prime numbers in the subarray A[L..R]. Return an integer array with one answer per query, in order. Constraints: 1 <= N <= 10^4, 1 <= A[i] <= 10^4, 1 <= L <= R <= N.
  - Key pointer: sieve primes up to max(A) once, build a prefix array of prime counts, then each query is `pref[R] - pref[L-1]` in O(1).
  - **Example:** Input: A = [1, 4, 5, 2], Q = [[2, 3], [3, 4], [1, 4]] → Output: [1, 2, 2] (subarray [4,5] has 1 prime, [5,2] has 2, [1,4,5,2] has 2)
- **Q:** Given an N×N integer matrix A, return the sum of the sums of all possible submatrices of A (every contiguous rectangle, including 1×1 cells). Constraints: 1 <= N <= 30, 0 <= A[i][j] <= 10.
  - Key pointer: each cell (i,j) (0-based) appears in (i+1)(j+1)(N-i)(N-j) submatrices, so the answer is the sum of A[i][j] times that count.
  - **Example:** Input: `A = [[1,1],[1,1]]` → Output: `16`; `A = [[1,2],[3,4]]` → Output: `40`
- **Q:** Given an N×M matrix A and Q queries, each query gives top-left (b,c) and bottom-right (d,e) as 1-based indexes; for each query return the sum of the submatrix mod 1e9+7. Constraints: 1 <= N,M <= 1000, -1e5 <= A[i][j] <= 1e5, 1 <= Q <= 1e5.
  - Key pointer: build a 2D prefix-sum table, then each query is pre[d][e] - pre[b-1][e] - pre[d][c-1] + pre[b-1][c-1]; take the result mod 1e9+7 with non-negative normalization.
  - **Example:** Input: `A = [[1,2,3],[4,5,6],[7,8,9]]`, queries `(1,1,2,2)` and `(2,2,3,3)` → Output: `[12, 28]`
- **Q:** Given an N×N matrix A and integer B (1 <= B <= N), find the maximum sum of any B×B square submatrix. Constraints: 1 <= N <= 1000, -100 <= A[i][j] <= 100.
  - Key pointer: prefix sums over the matrix give each B×B square sum in O(1); take the maximum over all top-left corners.
  - **Example:** Input: `A = [[1,1,1,1,1],[2,2,2,2,2],[3,8,6,7,3],[4,4,4,4,4],[5,5,5,5,5]]`, `B = 3` → Output: `48`; `A = [[2,2],[2,2]]`, `B = 2` → Output: `8`
- **Q:** Given a row-wise and column-wise sorted N×M matrix A, return the maximum sum over all non-empty submatrices. Values may be negative. Constraints: 1 <= N,M <= 1000, -1e9 <= A[i][j] <= 1e9.
  - Key pointer: because rows and columns are sorted, a best submatrix always ends at the bottom-right cell, so compute the sum of each such rectangle with suffix sums and take the maximum: O(N·M).
  - **Example:** Input: `A = [[-5,-4,-3],[-1,2,3],[2,2,4]]` → Output: `12` (the bottom two rows); `A = [[1,2,3],[4,5,6],[7,8,9]]` → Output: `45`
- **Q:** Given a string A, an integer B (max number of changes), and a single character C, find the maximum number of contiguous characters equal to C you can obtain in A after making at most B changes (a change replaces any character at any index with any character). Constraints: 1 <= len(A) <= 10000, 1 <= B <= 10000, len(C) = 1.
  - Key pointer: sliding window that keeps at most B non-C characters; the window length is the answer, grow the right end and shrink the left whenever the non-C count exceeds B.
  - **Example:** Input: A = "oyorooms", B = 1, C = "o" → Output: `4`; Input: A = "abacus", B = 2, C = "a" → Output: `4`

## 7. Hashing (HashMap / HashSet)

**Reference:**
- `HashMap<K,V>`: `put(k,v)`, `get(k)`, `getOrDefault(k,def)`, `containsKey(k)`, `merge(k,1,Integer::sum)` for frequency counting.
- `HashSet<T>`: `add`, `contains`, `remove` — all O(1) average; use for "seen before" checks.
- Zero/target-sum subarray pattern: HashMap<prefixSum, firstIndexOrCount> — if the same prefix sum repeats, the subarray between is zero-sum (or sums to a fixed difference for target-sum variants).
- Two-sum pattern: for each element x, check if `(target - x)` already exists in the map before inserting x.
- Custom objects as HashMap/HashSet keys require a correct, consistent `equals()`/`hashCode()` override.

- **Q:** Count unique (distinct) elements in an array using a `HashSet`.
  - **Example:** Input: `[3, 1, 3, 2]` → Output: `3`
- **Q:** Count contiguous subarrays summing to zero, mod 1e9+7.
  - Key pointer: prefix-sum HashMap<sum,count> — a zero-sum subarray exists between two indices sharing the same prefix sum.
  - **Example:** Input: `[1, -1, 1, -1]` → Output: `4` (`[1,-1]`, `[-1,1]`, `[1,-1]`, `[1,-1,1,-1]`)
- **Q:** Find all common elements between two arrays (with correct multiplicities) using hashing.
  - **Example:** Input: `A = [1, 2, 2, 3]`, `B = [2, 2, 4]` → Output: `[2, 2]`
- **Q:** What is a "colorful number"? Check whether all products of contiguous digit sub-sequences are distinct.
  - Key pointer: use a HashSet to detect repeated products.
  - **Example:** Input: `263` → Output: `true` (products 2, 6, 3, 12, 18, 36 are all distinct)
- **Q:** Count elements appearing with frequency exactly 1, using a frequency HashMap.
  - **Example:** Input: `[1, 2, 2, 3, 3, 3, 4]` → Output: `2` (values 1 and 4)
- **Q:** Find the length of the longest subarray summing to zero.
  - Key pointer: store the *first* occurrence of each prefix sum to maximize subarray length.
  - **Example:** Input: `[1, 2, -2, 4, -4]` → Output: `4` (subarray `[2, -2, 4, -4]`)
- **Q:** Given array A and window size B, efficiently return count of distinct numbers in every sliding window of size B.
  - Key pointer: maintain a frequency HashMap over the window.
  - **Example:** Input: `A = [1, 2, 1, 3, 4, 2, 3]`, `B = 4` → Output: `[3, 4, 4, 3]`
- **Q:** Count pairs (i,j), i≠j, with A[i]+A[j]=B / A[i]-A[j]=B.
  - **Example:** Input: `A = [1, 2, 3, 4, 5]`, `B = 5` (sum) → Output: `2` (1+4, 2+3); `B = 1` (difference) → Output: `4` (2-1, 3-2, 4-3, 5-4)
- **Q:** Check if any pair has a difference exactly equal to B.
  - **Example:** Input: `A = [5, 1, 9]`, `B = 4` → Output: `true` (5 - 1)
- **Q:** Find the first contiguous subarray (of positive integers) summing to B.
  - **Example:** Input: `A = [1, 2, 3, 4, 5]`, `B = 9` → Output: `[2, 3, 4]`
- **Q:** Count total subarrays summing to exactly B (prefix-sum + HashMap<sum,count>).
  - **Example:** Input: `A = [1, 1, 1]`, `B = 2` → Output: `2`
- **Q:** Given words and a custom alien-alphabet order, check if words are sorted per that order.
  - Key pointer: HashMap letter→rank, compare adjacent words.
  - **Example:** Input: order `"hlabcdefgijkmnopqrstuvwxyz"`, words `["hello", "leetcode"]` → Output: `true`
- **Q:** Validate a (possibly partial) 9×9 Sudoku board (no duplicate per row/col/box).
  - Key pointer: HashSets/boolean arrays per row, column, box.
  - **Example:** Input: row 0 = `5 3 5 . . . . . .` → Output: `false` (two 5s in row 0)
- **Q:** Given distinct-integer array A and B, count unique pairs whose XOR equals B.
  - Key pointer: for each x, check if `x^B` is in a seen-set.
  - **Example:** Input: `A = [1, 2, 3, 4]`, `B = 5` → Output: `1` (1 ^ 4 = 5)
- **Q:** Given array A and query array B, return the frequency of each query element within A.
  - **Example:** Input: `A = [1, 2, 2, 3]`, query `B = [2, 3, 5]` → Output: `[2, 1, 0]`
- **Q:** Given a conversation transcript and a banned-words list, find most frequent non-banned word (ties → lexicographically smallest).
  - **Example:** Input: text `"bob hit a ball the hit BALL flew far after it was hit"`, banned `["hit"]` → Output: `ball` (appears 2 times, case-insensitive)
- **Q:** Determine whether any non-empty subarray sums to exactly 0.
  - **Example:** Input: `[4, 2, -3, 1, 6]` → Output: `true` (2 + -3 + 1 = 0)

---
- **Q:** Given an integer array A of size N, find the first repeating element: among all values that occur more than once, return the one whose first occurrence has the smallest index. Return -1 if no value repeats. Constraints: 1 <= N <= 1e5, 1 <= A[i] <= 1e9.
  - Key pointer: record the first index of every value in a HashMap, then scan the repeated values and keep the one with the smallest first index.
  - **Example:** Input: `A = [10, 5, 3, 4, 3, 5, 6]` → Output: `5`; `A = [6, 10, 5, 4, 9, 120]` → Output: `-1`
- **Q:** (Coding) A class `Point` has `int x`, `int y` and a constructor `Point(int x, int y)`. Its `equals(Object obj)` currently returns `false` and its `hashCode()` currently returns `0`. Implement both methods so that two `Point`s with the same x and y are equal and a `HashSet<Point>` stores only one of them.
  - Key pointer: `equals` returns true for `this == obj`, returns false for null or a different class, and then compares x and y; `hashCode` derives from x and y (for example `31 * x + y`) so equal points get equal hashes.
  - **Example:** Input: `Set<Point> s = new HashSet<>(); s.add(new Point(1, 2)); s.add(new Point(1, 2)); s.size();` → Output: `1`.

## 8. Strings

**Reference:**
- Strings are immutable in Java — any "modification" creates a new String; use `StringBuilder` for repeated mutation (`.append()`, `.reverse()`, `.toString()`).
- ASCII tricks: `ch - 'a'` → 0-indexed letter position; `(char)('A' + i)` → letter from index; uppercase→lowercase is `+32`, vice versa `-32`.
- `charAt(i)`, `substring(i,j)` (j exclusive), `toCharArray()`, `s.equals()` not `==` for content comparison.
- Palindrome check: two pointers from both ends; palindrome-related DP/expand-around-center for substrings.
- Anagram check: sort both strings and compare, or compare 26-length frequency arrays — O(n) beats sorting.
- Sliding window on strings (longest substring without repeat, min window substring) uses a frequency array/map of the window.
- KMP's LPS (longest-prefix-suffix) array enables O(n+m) substring search instead of O(n*m) brute force.

- **Q:** Given T test cases, print the length of each string.
  - **Example:** Input: `T = 2`, strings `"abc"`, `"hello"` → Output: `3` then `5` (one per line)
- **Q:** Count occurrences of each character in a string of lowercase letters + digits; return max count.
  - **Example:** Input: `"aab1a"` → Output: `3` (the letter 'a' appears 3 times)
- **Q:** Find the leftmost/rightmost occurrence of a character (given its ASCII code) in a string.
  - **Example:** Input: `"banana"`, ASCII code `97` ('a') → Output: leftmost `1`, rightmost `5`
- **Q:** Convert a lowercase string to uppercase manually (no `.toUpperCase()`), via ASCII shift.
  - Key pointer: subtract 32 from a lowercase letter's ASCII value.
  - **Example:** Input: `"abc"` → Output: `"ABC"`
- **Q:** "Beesly String": a string of 'p','a','m' where you repeatedly remove one 'p'+'m' or one 'a'+'m'; can it be fully emptied?
  - Key pointer: possible iff `count('p') + count('a') == count('m')`.
  - **Example:** Input: `"pamm"` → Output: `true` (remove "pm" then "am")
- **Q:** Build a new string inserting each character's 1-based alphabet index after it (e.g. "azd" → "a1z26d4").
  - **Example:** Input: `"bc"` → Output: `"b2c3"`
- **Q:** Return a copy of a (read-only) string with the last character removed.
  - **Example:** Input: `"hello"` → Output: `"hell"`
- **Q:** Count vowels and consonants in a string.
  - **Example:** Input: `"hello world"` → Output: `vowels = 3`, `consonants = 7`
- **Q:** Given an uppercase string, return its lowercase form.
  - **Example:** Input: `"ABC"` → Output: `"abc"`
- **Q:** Given a string and range queries, count vowels in each substring range.
  - Key pointer: prefix-sum array of vowel counts for O(1) per query.
  - **Example:** Input: `"education"`, range `[0, 4]` (0-based) → Output: `3` (substring `"educa"` has e, u, a)
- **Q:** Manually implement `isalnum()` logic over a char array.
  - **Example:** Input: `"a-b"` → Output: `false` (the '-' is not alphanumeric)
- **Q:** Given string A and integer B (max character changes allowed), minimize distinct characters remaining.
  - Key pointer: greedily convert smallest-frequency character groups first.
  - **Example:** Input: `A = "aabbc"`, `B = 1` → Output: `2` (change the single 'c' to 'a')
- **Q:** Given string A, count occurrences of substring "bob", counting overlaps separately.
  - **Example:** Input: `"bobob"` → Output: `2`
- **Q:** Check if two equal-length lowercase strings are anagrams.
  - **Example:** Input: `"listen"`, `"silent"` → Output: `true`
- **Q:** Sum two binary strings (without converting to built-in integer, for very long strings).
  - **Example:** Input: `"11"`, `"1"` → Output: `"100"`
- **Q:** Reverse a string word by word, removing extra/leading/trailing spaces.
  - **Example:** Input: `"  the sky  is blue "` → Output: `"blue is sky the"`
- **Q:** Find the longest palindromic substring (ties → smallest starting index).
  - Key pointer: "expand around center" (odd and even centers), O(n²), no extra DP space.
  - **Example:** Input: `"babad"` → Output: `"bab"`
- **Q:** Reverse a lowercase string character by character.
  - **Example:** Input: `"abc"` → Output: `"cba"`
- **Q:** Given a string with only vowels/consonants, reverse only the vowels, leave consonants in place.
  - **Example:** Input: `"hello"` → Output: `"holle"`
- **Q:** Determine if a string can be rearranged into a palindrome by swapping characters any number of times.
  - Key pointer: possible iff at most one character has an odd frequency count.
  - **Example:** Input: `"aabbc"` → Output: `true` (rearrange to `"abcba"`)
- **Q:** Determine if a string can become a palindrome by changing *exactly one* character.
  - Key pointer: count mismatched pairs from both ends — answer "YES" only if exactly one mismatch (or odd-length string with one no-op middle change).
  - **Example:** Input: `"abca"` → Output: `YES` (change 'b' to 'c' to get `"acca"`)
- **Q:** Find the length of the longest substring without repeating characters, in O(N).
  - Key pointer: sliding window with a last-seen-index array.
  - **Example:** Input: `"abcabcbb"` → Output: `3` (`"abc"`)
- **Q:** Count how many permutations of string A appear as a substring in string B.
  - Key pointer: fixed-size sliding window with character-frequency comparison.
  - **Example:** Input: `A = "ab"`, `B = "eidbaooo"` → Output: `1` (`"ba"` at index 3)
- **Q:** Find the minimum-length window in A containing all characters of B (with multiplicities) — "Minimum Window Substring".
  - **Example:** Input: `A = "ADOBECODEBANC"`, `B = "ABC"` → Output: `"BANC"`
- **Q:** Group an array of strings into anagram groups, preserving original index order within each group.
  - Key pointer: use a canonical key (sorted chars / frequency signature) as a hashmap key.
  - **Example:** Input: `["eat", "tea", "tan", "ate", "nat", "bat"]` → Output: `[["eat", "tea", "ate"], ["tan", "nat"], ["bat"]]`
- **Q:** Given a string of digits and '?' characters, count ways to replace each '?' with a digit such that the result has no leading zero.
  - Key pointer: first character can't become '0' if it's a '?' — handle that case separately.
  - **Example:** Input: `"?0"` → Output: `9` (first '?' can be 1–9)
- **Q:** Find the longest common prefix of an array of strings.
  - **Example:** Input: `["flower", "flow", "flight"]` → Output: `"fl"`
- **Q:** Given a locked chest's letters A and a key's letters B, determine if B can be constructed entirely from A's letters.
  - **Example:** Input: `A = "ab"`, `B = "aab"` → Output: `false` (needs two 'a's, only one available)
- **Q:** Given a string of '[' and ']' (not necessarily balanced), find min bracket reversals to balance it, -1 if impossible.
  - Key pointer: impossible if length is odd; else `ceil(unmatched '[' /2) + ceil(unmatched ']' /2)`.
  - **Example:** Input: `"[]]["` → Output: `2`
- **Q:** Count substrings matching a text/pattern string B (substring count) — classic use of KMP's LPS array for O(|A|+|B|).
  - **Example:** Input: `A = "abababa"`, `B = "aba"` → Output: `3` (overlapping at indices 0, 2, 4)
- **Q:** Given two strings A and B, determine whether A is a subsequence of B.
  - **Example:** Input: `A = "ace"`, `B = "abcde"` → Output: `true`
- **Q:** Find the lexicographically minimum subsequence of size ≥2 from a string.
  - **Example:** Input: `"cba"` → Output: `"ba"`

---
- **Q:** Diverse Characters. Given a string A of length N (1 <= N <= 10^5) consisting only of letters ['a'-'z', 'A'-'Z'] and digits ['0'-'9'], return the count of characters belonging to the maximum-occurring character type (alphabet or digit), not the most frequent individual character.
  - Key pointer: count letters and digits separately (two counters, each char classified by Character.isLetter / isDigit), then return the larger counter.
  - **Example:** Input: `A = "HelloUser1"` → Output: `9` (9 letters vs 1 digit); `A = "M1234"` → Output: `4` (4 digits vs 1 letter)
- **Q:** You are given a binary string A of length N (N up to 10^5) where '0' is tails and '1' is heads, representing a series of coin tosses. Return the length of the longest streak of consecutive heads ('1's). Constraints: 1 <= N <= 10^5, A contains only '0' and '1'.
  - Key pointer: one pass with a current run counter that resets to 0 on '0' and a running maximum.
  - **Example:** Input: A = "101110" → Output: 3 (the run "111"); Input: A = "110101" → Output: 2
- **Q:** Given a string A of size N (mixed upper and lowercase letters), apply in order: (1) concatenate A with itself, (2) delete all uppercase letters, (3) replace each vowel (a, e, i, o, u) with '#'. Return the resultant string. Constraints: 1 <= N <= 10^5.
  - Key pointer: build the doubled string once, drop uppercase letters while scanning, and map lowercase vowels to '#' in the same pass (the vowel check only sees characters that survived step 2).
  - **Example:** Input: A = "aeiOUz" → Output: "###z###z"; Input: A = "AbcaZeoB" → Output: "bc###bc###"
- **Q:** Which String method compares two strings for equality in a case-insensitive manner? Options: `equals()`; `equalsIgnoreCase()`; `compare()`; `compareIgnoreCase()`.
  - Key pointer: `equalsIgnoreCase()` returns true when the strings match ignoring letter case; `equals()` is case-sensitive, and `compareToIgnoreCase()` (not `compareIgnoreCase()`) is the case-insensitive ordering method.
  - **Example:** Input: `"Java".equalsIgnoreCase("JAVA")` → Output: `true`; `"Java".equals("JAVA")` → Output: `false`.

## 9. Bit Manipulation

**Reference:**
- Check bit i: `(n >> i) & 1`. Set bit i: `n | (1 << i)`. Unset bit i: `n & ~(1 << i)`. Toggle bit i: `n ^ (1 << i)`.
- Check odd: `n & 1`. Check power of 2: `n > 0 && (n & (n-1)) == 0`.
- Brian Kernighan's trick: `n & (n-1)` clears the lowest set bit — repeat to count set bits.
- XOR properties: `a^a=0`, `a^0=a`, XOR is commutative/associative → classic for "find the unique element among duplicates."
- Use `>>>` (unsigned right shift) when working with the sign bit (e.g. reversing bits of an unsigned 32-bit int).
- `Integer.bitCount(n)`, `Integer.toBinaryString(n)`, `Integer.numberOfTrailingZeros(n)` are built-in helpers.

- **Q:** Convert binary ↔ decimal.
  - **Example:** Input: `"1011"` (binary) → Output: `11`
- **Q:** Given a and b, compute bitwise OR, XOR, AND.
  - **Example:** Input: `a = 5 (101), b = 3 (011)` → Output: `OR = 7, XOR = 6, AND = 1`
- **Q:** Convert a number from base B to decimal, and decimal to base B.
  - **Example:** Input: `"12"` in base 3 → Output: `5` (1×3 + 2)
- **Q:** If `a & 1 == 1`, what can you conclude? → a is odd.
  - **Example:** Input: `a = 7` (111) → Output: `7 & 1 = 1`, so a is odd
- **Q:** What are `a&a`, `a|a`, `a^a`? → a, a, 0.
  - **Example:** Input: `a = 6` → Output: `6, 6, 0`
- **Q:** What does `a | 1` do to bit 0? → always forces it to 1.
  - **Example:** Input: `a = 4` (100) → Output: `5` (101)
- **Q:** What does `a ^ 1` do to bit 0? → always toggles it.
  - **Example:** Input: `a = 5` (101) → Output: `4` (100)
- **Q:** Check if the B-th bit (0-indexed, LSB=0) of A is set.
  - **Example:** Input: `A = 10` (1010), `B = 1` → Output: `1` (bit 1 is set)
- **Q:** Count the number of set bits in an integer.
  - Key pointer: Brian Kernighan's trick — repeatedly `A &= (A-1)`, count iterations.
  - **Example:** Input: `A = 11` (1011) → Output: `3`
- **Q:** Unset the A-th and B-th bits of a number.
  - **Example:** Input: `N = 15` (1111), `A = 0`, `B = 2` → Output: `10` (1010)
- **Q:** If the B-th bit of A is set, unset it; else leave unchanged.
  - **Example:** Input: `A = 13` (1101), `B = 2` → Output: `9` (1001)
- **Q:** Toggle the B-th bit of A.
  - **Example:** Input: `A = 5` (101), `B = 1` → Output: `7` (111)
- **Q:** Unset the rightmost B bits of A.
  - **Example:** Input: `A = 29` (11101), `B = 3` → Output: `24` (11000)
- **Q:** Given array where every element appears twice except one, find the unique element in O(1) space.
  - Key pointer: XOR all elements.
  - **Example:** Input: `A = [4, 1, 2, 1, 2]` → Output: `4`
- **Q:** Given array where every element appears exactly three times except one, find that element.
  - Key pointer: count bits at each of 32 positions mod 3; the mismatched bit belongs to the unique number.
  - **Example:** Input: `A = [2, 2, 3, 2]` → Output: `3`
- **Q:** Given array where every element appears twice except *two*, find those two unique integers.
  - Key pointer: XOR all to get x1^x2, use a set bit in that XOR to split the array into two groups, then XOR each group.
  - **Example:** Input: `A = [1, 2, 1, 3, 2, 5]` → Output: `[3, 5]`
- **Q:** Find integers A and B's `(A XOR X) + (B XOR X)` minimized over all X.
  - **Example:** Input: `A = 2` (10), `B = 3` (11) → Output: `1` (achieved at X = 2: `0 + 1`)
- **Q:** Given array A, split element B into C+D (C+D=B) or merge P,Q into P^Q; can the array reduce to a single 0?
  - **Example:** Input: `A = [1, 1]` → Output: `Yes` (merge `1^1 = 0`)
- **Q:** Given binary array B length A, count subarrays whose bitwise OR of all elements is 1.
  - **Example:** Input: `B = [0, 1, 0]` → Output: `4` (`[1]`, `[0,1]`, `[1,0]`, `[0,1,0]`)
- **Q:** Alex's score starts at 0; each turn either double it or +1; min "+1" moves to reach exactly score A.
  - Key pointer: equals the popcount of A (the number of set bits).
  - **Example:** Input: `A = 5` → Output: `2` (0 →+1→ 1 →×2→ 2 →×2→ 4 →+1→ 5)
- **Q:** A "magic number" is a power of 5 or sum of unique powers of 5; find the A-th magic number.
  - Key pointer: map A's binary representation directly to which powers of 5 to sum.
  - **Example:** Input: `A = 3` → Output: `6` (sequence is 1, 5, 6, 25, ...; 6 = 5⁰ + 5¹)
- **Q:** Find max value of `A[i] & A[j]` over all pairs.
  - Key pointer: build answer bit by bit from highest down, greedily check if ≥2 numbers share the candidate pattern.
  - **Example:** Input: `A = [3, 5, 6]` → Output: `4` (`5 & 6 = 4`)
- **Q:** Given A, find X (largest < A) and Y (smallest > A) such that XOR-sum equals arithmetic sum with A; find X^Y.
  - Key pointer: XOR equals sum only when the two numbers share no set bits. X = the complement of A within A's bit length; Y = the smallest power of two greater than A.
  - **Example:** Input: `A = 5` (101) → Output: `10` (X = 2, Y = 8, `2 ^ 8 = 10`)
- **Q:** Find the pair with minimum XOR value in an array.
  - Key pointer: sort first — the minimum-XOR pair is always adjacent after sorting.
  - **Example:** Input: `A = [9, 5, 3]` → Output: `6` (pair 3, 5: `3 ^ 5 = 6`)
- **Q:** Define subarray "value" as bitwise OR of its elements; find sum of values of all subarrays, mod 1e9+7.
  - Key pointer: per-bit, track nearest previous index where that bit joined the running OR — O(N·30).
  - **Example:** Input: `A = [1, 2]` → Output: `6` (subarrays `[1]=1`, `[2]=2`, `[1,2]=3`)
- **Q:** Reverse the bits of a 32-bit unsigned integer, return decimal value.
  - **Example:** Input: `1` → Output: `2147483648` (bit 0 moves to bit 31)
- **Q:** Construct a binary number of A ones followed by B zeros, return decimal value.
  - **Example:** Input: `A = 2`, `B = 3` → Output: `24` (`11000`)
- **Q:** Unset rightmost C bits of A, then restore rightmost B bits to original values.
  - **Example:** Input: `A = 13` (1101), `B = 2`, `C = 3` → Output: `9` (`1101` → unset rightmost 3 → `1000` → restore rightmost 2 bits `01` → `1001`)
- **Q:** Check if a number (given as string) is divisible by 8, without converting fully to integer.
  - Key pointer: divisible by 8 iff the last 3 digits (as a number) are divisible by 8.
  - **Example:** Input: `"1234"` → Output: `No` (`234 / 8 = 29.25`)
- **Q:** Divide two integers without `*`, `/`, `%`; return floor, handle INT_MAX overflow.
  - Key pointer: bit-shifting (doubling) to subtract the largest multiple of the divisor at each step.
  - **Example:** Input: `A = 10`, `B = 3` → Output: `3`
- **Q:** Define f(X,Y) = Hamming distance between X,Y. Sum f(A[i],A[j]) over all pairs i≤j, mod 1e9+7.
  - Key pointer: per bit, count c = numbers with that bit set; contribution is c*(N-c).
  - **Example:** Input: `A = [1, 3]` → Output: `1` (pairs `(1,1)=0`, `(1,3)=1`, `(3,3)=0`)
- **Q:** Given integer A, find its bitwise complement (flip bits only up to its MSB, not full 32-bit).
  - Key pointer: find smallest `2^k - 1 ≥ A`, XOR with A.
  - **Example:** Input: `A = 5` (101) → Output: `2` (010)
- **Q:** Find X with exactly B set bits minimizing `A XOR X`.
  - Key pointer: greedily avoid flipping A's bits that are already 1.
  - **Example:** Input: `A = 5` (101), `B = 2` → Output: `X = 5` (`A XOR X = 0`)

---
- **Q:** Given an array A of N integers (1 ≤ N ≤ 4·10^4, 1 ≤ A[i] ≤ 10^9) and Q queries (1 ≤ Q ≤ 100), each query gives a bit index B[i] (0 ≤ B[i] < 32). For each query, count the unordered pairs (i, j), i < j, whose XOR has bit B[i] set (equal to 1). Return an array with one answer per query.
  - Key pointer: per bit position, count how many elements have that bit set (c1) and unset (c0); a pair's XOR has the bit set exactly when the two elements differ in that bit, so the answer is `c1 * c0`.
  - **Example:** Input: `A = [1, 2, 3]`, `B = [0, 1]` → Output: `[2, 2]` (bit 0: 1 and 3 have it, 2 does not, so c1·c0 = 2·1 = 2; bit 1: 2 and 3 have it, 1 does not, so c1·c0 = 2·1 = 2)

## 10. Recursion

**Reference:**
- Every recursive function needs a base case (termination) and a recursive case that moves measurably toward it.
- Recursion depth = call-stack usage; Java's default stack can overflow around ~10,000–50,000 deep calls (`StackOverflowError`).
- Tracing recursion: write out the call tree for a small input by hand before coding — catches off-by-one errors (e.g. Josephus-style recurrences).
- Memoization converts exponential naive recursion (e.g. plain Fibonacci) into linear by caching `(state → result)` in an array/HashMap.
- Backtracking = recursion + "undo the choice" after exploring, typically building up a path/subset and removing the last choice before trying the next.

- **Q:** Compute the Nth Fibonacci number recursively (no memoization).
  - **Example:** Input: `N = 6` (with F(0)=0, F(1)=1) → Output: `8`
- **Q:** Compute factorial of N recursively.
  - **Example:** Input: `N = 5` → Output: `120`
- **Q:** Check if a string is a palindrome using recursive two-pointer comparison.
  - **Example:** Input: `"abca"` → Output: `false`
- **Q:** Recursively print 1..N and N..1, space-separated.
  - **Example:** Input: `N = 3` → Output: `1 2 3 3 2 1`
- **Q:** Compute sum of digits of a number recursively.
  - **Example:** Input: `1234` → Output: `10`
- **Q:** What is the time complexity of fast exponentiation: `fun(x,n){ if n==0 return 1; if n%2==0 return fun(x*x,n/2); else return x*fun(x*x,(n-1)/2); }`?
  - Key pointer: O(log n) — each call halves n.
  - **Example:** Input: `x = 2`, `n = 5` → Output: `32` (`fun(2,5) = 2·fun(4,2) = 2·fun(16,1) = 2·16·fun(256,0) = 32`)
- **Q:** For mutually recursive `bar(x,y)` (adds x, y times) and `foo(x,y)` (calls bar y times), what's foo's complexity?
  - Key pointer: O(y²) — nested linear recursion, not O(y).
  - **Example:** Input: `x = 2`, `y = 3` → Output: `9` recursive steps (3 calls to `bar`, each doing 3 steps)
- **Q:** Recursively print characters of a string in reverse.
  - **Example:** Input: `"abc"` → Output: `cba`
- **Q:** What is a "magic number"? Recursively reduce a number to its digit sum repeatedly to check if it becomes 1.
  - Key pointer: equivalent to checking if digital root equals 1; digital root = `1 + (n-1)%9`.
  - **Example:** Input: `n = 91` → Output: `true` (9+1 = 10 → 1+0 = 1)
- **Q:** "Kth symbol in grammar": row 1 is "0"; each row replaces 0→"01", 1→"10". Find the Bth symbol of row A without building the row.
  - Key pointer: recursively look at the parent bit at position B/2 in row A-1, flip if B is odd.
  - **Example:** Input: `A = 4`, `B = 5` → Output: `1` (row 4 = `01101001`)
- **Q:** Josephus problem: A people in a circle, every Bth eliminated, find position of the last survivor, using recursion.
  - **Example:** Input: `A = 5`, `B = 2` → Output: `3`
- **Q:** What is the output of:
  ```java
  int recursiveFunction(int arr[], int length) {
      int x;
      if (length == 1) return arr[0];
      else {
          x = recursiveFunction(arr, length - 1);
          if (x > arr[length - 1]) return x;
          else return arr[length - 1];
      }
  }
  ```
  called with `arr = {53,45,12,5,20}, length=5`?
  - Key pointer: this recursively finds the max — output is 53.
  - **Example:** Input: `arr = {3, 9, 4}`, `length = 3` → Output: `9`
- **Q:** Given `helper(n,k){ if(n==1) return 0; return (helper(n-1,k)+k)%n; }` and `function(n,k) = helper(n,k)+1`, what does `function(5,2)` print?
  - Key pointer: this is the Josephus recurrence — trace bottom-up carefully (common off-by-one trap).
  - **Example:** Input: `n = 5`, `k = 2` → Output: `3` (helper: 0, 0, 2, 0, 2 for n = 1..5)
- **Q:** Given array A, find all non-empty subsequences; sum (max−min) over all, mod 1e9+7.
  - Key pointer: sort first — each element's contribution as max/min can be computed combinatorially.
  - **Example:** Input: `A = [1, 2, 3]` → Output: `6` (pairs give 1 + 2 + 1 = 4, the full triple gives 2)
- **Q:** Determine if any subsequence of A sums exactly to B (small N ≤ 20 → meet-in-the-middle / subset-sum DP).
  - **Example:** Input: `A = [3, 34, 4, 12, 5, 2]`, `B = 9` → Output: `Yes` (4 + 5)
- **Q:** Find the longest "odd-even" alternating-parity subsequence.
  - **Example:** Input: `A = [1, 2, 3, 4]` → Output: `4` (odd, even, odd, even)

---
- **Q:** What is printed by `System.out.println(fun(2, 10));` for this method?
  ```java
  static int fun(int x, int n) {
      if (n == 0) return 1;
      else if (n % 2 == 0) return fun(x * x, n / 2);
      else return x * fun(x * x, (n - 1) / 2);
  }
  ```
  Options: `1023` / `2048` / `1024` / `None of these`.
  - Key pointer: this is fast exponentiation, so it returns x^n. fun(2,10) → fun(4,5) → 4·fun(16,2) → fun(256,1) → 256·fun(65536,0) = 256, giving 4 × 256 = 1024.
  - **Example:** Input: fun(2, 10) → Output: 1024
- **Q:** What is printed by `System.out.println(foo(3, 5));` given these methods?
  ```java
  static int bar(int x, int y) {
      if (y == 0) return 0;
      return x + bar(x, y - 1);
  }
  static int foo(int x, int y) {
      if (y == 0) return 1;
      return bar(x, foo(x, y - 1));
  }
  ```
  Options: `243` / `15` / `18` / `125`.
  - Key pointer: bar(x,y) = x·y by unrolling the addition, so foo(x,y) = bar(x, foo(x,y-1)) = x·foo(x,y-1), which gives foo(x,y) = x^y; here 3^5.
  - **Example:** Input: foo(3, 5) → Output: 243
- **Q:** Given `int foo(int x) { if (x <= 2) return x; return foo(x-1) + foo(x-2) + foo(x-3); }` (main prints `foo(5)`), what value is printed?
  - Key pointer: foo(0)=0, foo(1)=1, foo(2)=2, then compute bottom-up: foo(3)=3, foo(4)=6, foo(5)=11.
  - **Example:** Input: `foo(5)` → Output: `11` (MCQ options: 11, 15, 12, 10, None of these)

## 11. Binary Search

**Reference:**
- Precondition: array must be sorted (or "sorted enough" — e.g. rotated, bitonic) for binary search to apply.
- Template: `lo=0, hi=n-1; while(lo<=hi){ mid=lo+(hi-lo)/2; ... }` — use `lo+(hi-lo)/2` to avoid overflow, not `(lo+hi)/2`.
- "Binary search on the answer": when asked to minimize/maximize a feasible value (capacity, days, distance), binary search over the answer's range and write a greedy/simulatable `canAchieve(mid)` check.
- Finding first/last occurrence of a target: standard binary search but keep narrowing even after finding a match (move `hi=mid-1` or `lo=mid+1` instead of returning immediately).
- Rotated sorted array: at each step exactly one half (left or right of mid) is properly sorted — check that half first to decide direction.

- **Q:** Search a target in a rotated sorted array (no duplicates), O(log N).
  - Key pointer: at each step, determine which half is sorted, then decide which half to search.
  - **Example:** Input: `A = [4, 5, 6, 7, 0, 1, 2]`, `target = 0` → Output: `4`
- **Q:** Find the leftmost and rightmost index of a target in a sorted array, O(log n) (binary search twice).
  - **Example:** Input: `A = [1, 2, 2, 2, 3]`, `target = 2` → Output: `[1, 3]`
- **Q:** Search for a target in an N×M matrix where rows are sorted and each row's first element ≥ previous row's last.
  - Key pointer: treat as a flattened 1D sorted array, `row = mid/M, col = mid%M`.
  - **Example:** Input: `M = [[1, 3, 5], [7, 9, 11]]`, `target = 9` → Output: `true` (row 1, col 1)
- **Q:** Given a sorted ascending array with some positives missing, find the B-th missing positive integer.
  - Key pointer: binary search for index where `A[i]-(i+1)` first reaches/exceeds B.
  - **Example:** Input: `A = [2, 3, 4, 7, 11]`, `B = 5` → Output: `9` (missing: 1, 5, 6, 8, 9)
- **Q:** Ship packages within B days with minimum capacity (packages shipped in order, cumulative weight ≤ capacity per day).
  - Key pointer: binary search on capacity, feasibility check via greedy day-count simulation.
  - **Example:** Input: `weights = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]`, `B = 5` → Output: `15`
- **Q:** Painters problem: A painters at speed B painting N boards (lengths C[i]) in contiguous ranges — minimize time.
  - Key pointer: binary search on the answer, greedy feasibility check counting painters needed.
  - **Example:** Input: `A = 2` painters, `B = 5`, `C = [1, 10]` → Output: `50` (painter 1 takes board 1, painter 2 takes board 2: `10 × 5 = 50`)
- **Q:** Aggressive cows: N stalls, place B cows to maximize the minimum distance between any two.
  - Key pointer: sort positions, binary search on answer with greedy "can place" check.
  - **Example:** Input: `stalls = [1, 2, 4, 8, 9]`, `B = 3` → Output: `3` (cows at 1, 4, 8)
- **Q:** Allocate books: N books (pages A[i]) to B students in contiguous ranges, minimize the max pages any student gets.
  - Key pointer: binary search on the answer between max(A[i]) and sum(A).
  - **Example:** Input: `pages = [12, 34, 67, 90]`, `B = 2` → Output: `113` (`[12, 34, 67]` and `[90]`)
- **Q:** Find a given element in a bitonic array (strictly increasing then decreasing) in O(log N).
  - Key pointer: binary search for the peak first, then binary search both halves.
  - **Example:** Input: `A = [1, 3, 8, 12, 4, 2]`, `target = 3` → Output: `1`
- **Q:** Find the single non-duplicate in a sorted array where every other element appears exactly twice (adjacent), O(log N).
  - Key pointer: use parity of midpoint index with its neighbor to decide direction.
  - **Example:** Input: `A = [1, 1, 2, 3, 3, 4, 4, 8, 8]` → Output: `2`
- **Q:** Compute floor(sqrt(A)) without using the standard sqrt function, O(log A).
  - Key pointer: watch overflow — use `long` for `mid*mid`.
  - **Example:** Input: `A = 17` → Output: `4`
- **Q:** Find a "peak" element (not smaller than its neighbors) in an array with no equal adjacent elements, O(log N).
  - Key pointer: binary search comparing A[mid] to A[mid+1], move toward the larger side.
  - **Example:** Input: `A = [1, 3, 2]` → Output: `1` (value 3)
- **Q:** Find the ceiling of a value C in a sorted array B (smallest value ≥ C), or -1.
  - **Example:** Input: `B = [1, 3, 5, 7]`, `C = 4` → Output: `5`
- **Q:** Given a sorted array and target, return its index, or the index where it should be inserted.
  - **Example:** Input: `A = [1, 3, 5, 6]`, `target = 2` → Output: `1`
- **Q:** Candy distribution over M minutes to children in a chosen segment [L,R]; answer Q queries of "how many children have ≥C candies".
  - Key pointer: difference array for candy accumulation, sort, binary search per query.
  - **Example:** Input: `N = 3` children, `M = 2` minutes, each minute the segment `[1, 2]` gets 1 candy each, query `C = 2` → Output: `2` (candies `[2, 2, 0]`)

- **Q:** Search a target in a rotated sorted array that may contain duplicates, and return whether it exists.
  - Key pointer: when `A[lo] == A[mid] == A[hi]` you cannot tell which half is sorted, so shrink both ends by one; the worst case degrades to O(N), which cannot be avoided.
  - **Example:** Input: `A = [2, 5, 6, 0, 0, 1, 2]`, `target = 0` → Output: `true`; with `target = 3` → Output: `false`
- **Q:** Find the minimum element of a rotated sorted array with distinct values in O(log N), and say how many times it was rotated.
  - Key pointer: compare `A[mid]` with `A[hi]`: if `A[mid]` is larger the minimum lies right of mid, otherwise at mid or to its left; the index of the minimum is the rotation count.
  - **Example:** Input: `A = [4, 5, 6, 7, 0, 1, 2]` → Output: `0` (at index 4, rotated 4 times); `A = [11, 13, 15, 17]` → Output: `11` (rotated 0 times)
- **Q:** Find the median of two sorted arrays of sizes N and M in O(log(min(N, M))).
  - Key pointer: binary search the cut position in the smaller array so that every element on the left side is ≤ every element on the right side; treat an empty side as ±infinity.
  - **Example:** Input: `A = [1, 3]`, `B = [2]` → Output: `2`; `A = [1, 2]`, `B = [3, 4]` → Output: `2.5`
- **Q:** Find the K-th smallest element of an N×N matrix whose rows and columns are both sorted ascending (K ≤ N²), without flattening it.
  - Key pointer: binary search on the value range `[M[0][0], M[N-1][N-1]]`; count the elements ≤ mid with a staircase walk in O(N); the answer is the smallest value whose count is ≥ K.
  - **Example:** Input: `M = [[1,5,9],[10,11,13],[12,13,15]]`, `K = 8` → Output: `13`
- **Q:** Given an array A of positive integers and a threshold T, find the smallest divisor d such that the sum of `ceil(A[i] / d)` is at most T.
  - Key pointer: the sum is non-increasing in d, so binary search d in `[1, max(A)]`; compute the ceiling as `(a + d - 1) / d` using `long`.
  - **Example:** Input: `A = [1, 2, 5, 9]`, `T = 6` → Output: `5` (d = 5 gives 1+1+1+2 = 5; d = 4 gives 7)
- **Q:** `bloomDay[i]` is the day flower i blooms. A bouquet needs K adjacent bloomed flowers and uses them up; find the earliest day on which M bouquets can be made, or -1 if impossible.
  - Key pointer: return -1 at once if `M × K > N`; otherwise binary search the day in `[min, max]` with a feasibility scan that counts runs of K bloomed flowers.
  - **Example:** Input: `bloomDay = [1, 10, 3, 10, 2]`, `M = 3`, `K = 1` → Output: `3`; `bloomDay = [7,7,7,7,12,7,7]`, `M = 2`, `K = 3` → Output: `12`; `bloomDay = [1, 10, 3, 10, 2]`, `M = 3`, `K = 2` → Output: `-1`
- **Q:** Given a sorted array of lowercase letters (treated as circular) and a target letter, return the smallest letter strictly greater than the target, wrapping to the first letter if none is greater.
  - Key pointer: upper-bound search; if the result index reaches N, wrap to index 0.
  - **Example:** Input: `letters = ['c', 'f', 'j']`, `target = 'a'` → Output: `'c'`; `target = 'c'` → Output: `'f'`; `target = 'j'` → Output: `'c'`
- **Q:** Search a target in a sorted array of unknown length, where reading beyond the end yields a huge sentinel value.
  - Key pointer: exponential search: double the upper index (1, 2, 4, 8, ...) until `A[hi] >= target`, then binary search inside `[hi/2, hi]`; the cost is O(log p) where p is the target's position.
  - **Example:** Input: `A = [2, 3, 5, 7, 11, 13, 17, 19, 23, ...]`, `target = 13` → Output: `5`
- **Q:** Find the K-th smallest value in an N×M multiplication table (cell `(i, j)` holds `i × j`, 1-based) without building it.
  - Key pointer: binary search the value x; the number of cells ≤ x is the sum over rows i of `min(x / i, M)`.
  - **Example:** Input: `N = 3`, `M = 3`, `K = 5` → Output: `3` (sorted values 1, 2, 2, 3, 3, 4, 6, 6, 9)
- **Q:** Bus i takes `time[i]` minutes per trip and runs trips back to back, independently of the others. Find the minimum time in which the buses together complete at least T trips.
  - Key pointer: binary search the time t in `[1, min(time) × T]`; the trips completed by time t are the sum of `t / time[i]`; use `long`.
  - **Example:** Input: `time = [1, 2, 3]`, `T = 5` → Output: `3` (3 + 1 + 1 trips)
- **Q:** Given integers N and M, return the N-th root of M if it is an integer, otherwise -1.
  - Key pointer: binary search the root in `[1, M]`; compute the power with an early exit once the product exceeds M, to avoid overflow.
  - **Example:** Input: `N = 3`, `M = 27` → Output: `3`; `N = 4`, `M = 69` → Output: `-1`
- **Q:** Given a sorted array A and integers K and X, return the K elements closest to X in ascending order (on a tie prefer the smaller value).
  - Key pointer: binary search the left edge of the window in `[0, N-K]`: if `X - A[mid] > A[mid+K] - X` move right, otherwise left.
  - **Example:** Input: `A = [1, 2, 3, 4, 5]`, `K = 4`, `X = 3` → Output: `[1, 2, 3, 4]`; with `X = -1` → Output: `[1, 2, 3, 4]`
---
- **Q:** Given an N×M matrix A whose rows and columns are both sorted in non-decreasing order, and an integer B, return the position of B encoded as `i*1009 + j` using 1-based row i and column j. If B occurs several times return the smallest such code; return -1 if absent. Expected time is linear. Constraints: 1 <= N,M <= 1000, -1e5 <= A[i][j], B <= 1e5.
  - Key pointer: start at the top-right corner; if the cell equals B record it and move left, if it is greater move left, else move down (staircase search).
  - **Example:** Input: `A = [[1,2,3],[4,5,6],[7,8,9]]`, `B = 2` → Output: `1011` (row 1, column 2); `A = [[1,2],[3,3]]`, `B = 3` → Output: `2019` (smallest code, row 2 column 1)
- **Q:** Given an N×N binary matrix A where each row is sorted (0s then 1s), return the 0-based index of the row with the maximum number of 1s. If two rows tie, return the lower index. Expected time O(rows + cols). Constraints: 1 <= N <= 1000, A[i][j] in {0,1}.
  - Key pointer: staircase walk from the top-right corner: move left while the cell is 1 and record the row, then move down.
  - **Example:** Input: `A = [[0,1,1],[0,0,1],[0,1,1]]` → Output: `0`; `A = [[0,0,0,0],[0,0,0,1],[0,0,1,1],[0,1,1,1]]` → Output: `3`
- **Q:** A conveyor belt has N packages (1 <= N <= 10^4). Package i has weight A[i] (1 <= A[i] <= 1000) and all packages must be shipped within B days (1 <= B <= N), in the given order. Each day the ship is loaded from the belt with packages in order; the total weight loaded may not exceed the ship's capacity, and if the remaining space is at least the next package's weight, that package must be loaded. Find the minimum ship capacity that lets all packages ship within B days, and return the maximum number of packages shipped on any single day with that capacity.
  - Key pointer: binary search the capacity (lo = max(A), hi = sum(A)) with a greedy day-count check; then rerun the greedy simulation at the minimum capacity and track the largest per-day package count.
  - **Example:** Input: `A = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]`, `B = 5` → Output: `5` (capacity 15: day 1 carries [1..5] = 5 packages, then [6,7], [8], [9], [10]). Second example: `A = [1, 2, 3, 1, 1]`, `B = 4` → Output: `2` (capacity 3: days carry [1,2], [3], [1,1]).
- **Q:** There are N piles of mangoes (N ≤ 10^5, 1 ≤ A[i] ≤ 10^9) and B hours (N ≤ B ≤ 10^9). Choose an eating speed k (mangoes per hour). Each hour you pick one pile: if it has at least k mangoes you eat k of them, otherwise you eat the whole pile and stop eating for that hour. Find the smallest feasible k that finishes all piles within B hours, and return (largest pile size − k), where the chosen k must satisfy k ≤ largest pile size.
  - Key pointer: the time needed for speed k is the sum of ceil(A[i] / k), which is non-increasing in k, so binary search the smallest k in [1, max(A)] whose total time is at most B; the answer is max(A) − k.
  - **Example:** Input: A = [3, 5, 8, 11], B = 8 → Output: `7` (k = 4 needs 1+2+2+3 = 8 hours; k = 3 needs 10 hours; largest pile 11 − 4 = 7).

## 12. Sorting

**Reference:**
- `Arrays.sort(arr)` for primitives uses dual-pivot QuickSort (O(n log n) avg, no stability guarantee); `Arrays.sort(Object[])`/`Collections.sort(list)` uses TimSort (stable, O(n log n)).
- Custom comparator: `Arrays.sort(arr, (a,b) -> a-b)` for ascending (careful with overflow on large values — prefer `Integer.compare(a,b)`).
- Dutch National Flag (3-way partition, e.g. sort 0/1/2): three pointers low/mid/high, single O(n) pass, no extra sort needed.
- "Largest number from array" pattern: custom string comparator `(a,b) -> (b+a).compareTo(a+b)`.
- QuickSort worst case O(n²) on already-sorted input with a naive pivot — randomize pivot choice to avoid this.

- **Q:** Implement QuickSort with a randomized pivot and three-way (Dutch-flag) partitioning.
  - **Example:** Input: `[3, 1, 2, 3, 0]` → Output: `[0, 1, 2, 3, 3]`
- **Q:** Arrange an array into a "wave" pattern (`a1≥a2≤a3≥a4...`), lexicographically smallest.
  - Key pointer: sort, then swap adjacent pairs at even indices.
  - **Example:** Input: `[1, 2, 3, 4]` → Output: `[2, 1, 4, 3]`
- **Q:** Sort an array by number of distinct factors of each element (ascending), ties → smaller value first.
  - **Example:** Input: `[4, 2, 3, 6]` → Output: `[2, 3, 4, 6]` (divisor counts 2, 2, 3, 4)
- **Q:** Sort an array by the tens-digit value of each element, ties → larger value first.
  - **Example:** Input: `[21, 15, 27, 12]` → Output: `[15, 12, 27, 21]`
- **Q:** Given array A and integer B (length) and C (sum), determine if a contiguous subarray of exactly length B with sum C exists.
  - **Example:** Input: `A = [1, 2, 3, 4]`, `B = 2`, `C = 5` → Output: `Yes` (subarray `[2, 3]`)

---
- **Q:** Given three 2-digit integers A, B and C (10 <= A, B, C <= 99), concatenate them in some order to form a number. Return the minimum value that can be obtained.
  - Key pointer: all three values have the same width (2 digits), so sort their string forms lexicographically and concatenate; trying all 6 permutations gives the same answer.
  - **Example:** Input: A = 10, B = 20, C = 30 → Output: 102030; Input: A = 55, B = 43, C = 47 → Output: 434755
- **Q:** Given an array A of N integers (1 <= N <= 10^5, 1 <= A[i] <= 10^9), sort it in increasing order of the tens digit of each number, where a number with no tens digit counts as 0. If two numbers share the same tens digit, the larger number comes first. Use a comparator, not a plain sort.
  - Key pointer: the comparator key is `(x / 10) % 10`; on ties compare the values in descending order, i.e. `Integer.compare(b, a)`.
  - **Example:** Input: A = [15, 11, 7, 19] → Output: [7, 19, 15, 11]; Input: A = [2, 24, 22, 19] → Output: [2, 19, 24, 22]
- **Q:** Given a sorted, non-overlapping list of intervals and a new interval [start, end], insert the new interval and merge any intervals that overlap it. Return the resulting list of intervals.
  - Key pointer: copy intervals that end before the new one starts, merge all that overlap by taking min start and max end, then append the rest.
  - **Example:** Input: intervals `[1,3],[6,9]`, new interval `[2,5]` → Output: `[1,5],[6,9]`; new interval `[2,6]` → Output: `[1,9]`
- **Q:** Given a collection of intervals (possibly unsorted), merge all overlapping intervals and return the merged list sorted by start. Constraints: 1 <= number of intervals <= 100000.
  - Key pointer: sort by start, then extend the last merged interval while the next start is <= its end.
  - **Example:** Input: `[1,3],[2,6],[8,10],[15,18]` → Output: `[1,6],[8,10],[15,18]`
- **Q:** Given a lowercase string A of length N (1 ≤ N ≤ 10^5), rearrange its letters in non-increasing order of weight, where weight = frequency of the character in A + character_ID (a=0, b=1, ..., z=25). Equal-weight characters are ordered alphabetically. Return the sorted string.
  - Key pointer: count frequencies, compute weight = freq + (c - 'a') for each letter present, sort the distinct letters by weight descending (ties alphabetical ascending), then emit each letter freq times.
  - **Example:** Input: A = "puppy" → Output: `yuppp` (weights y=25, u=21, p=18). Input: A = "bottle" → Output: `ttoleb` (weights t=21, o=15, l=12, e=5, b=2).
- **Q:** Count inversions in an array (pairs `i<j` with `a[i]>a[j]`) in O(n log n).
  - Key pointer: merge sort; while merging, when an element of the right half is taken before the remaining left elements, add the number of left elements still waiting.
  - **Example:** Input: `[2, 4, 1, 3, 5]` → Output: `3` (pairs (2,1), (4,1), (4,3))
- **Q:** Find the K-th largest element without fully sorting (quickselect).
  - Key pointer: partition around a random pivot and recurse into only the side that contains index `n-k`; average O(n), worst O(n²). A min-heap of size K is the O(n log K) alternative.
  - **Example:** Input: `[3, 2, 1, 5, 6, 4]`, `K = 2` → Output: `5`
- **Q:** Sort the characters of a string by decreasing frequency.
  - Key pointer: count frequencies, then sort the distinct characters by count (or bucket them by count to stay O(n)).
  - **Example:** Input: `"tree"` → Output: `"eert"` (`e` first; `t` and `r` may be in either order)
- **Q:** Relative sort: order `arr1` by the order of `arr2`; elements not in `arr2` go at the end in ascending order.
  - Key pointer: count occurrences in a map or array, emit by `arr2` order, then emit the leftovers sorted.
  - **Example:** Input: `arr1 = [2,3,1,3,2,4,6,7,9,2,19]`, `arr2 = [2,1,4,3,9,6]` → Output: `[2,2,2,1,4,3,3,9,6,7,19]`
- **Q:** Minimum number of meeting rooms needed for a list of meeting intervals.
  - Key pointer: sort start times and end times separately and sweep with two pointers (or keep a min-heap of end times); the maximum overlap is the answer.
  - **Example:** Input: `[[0,30],[5,10],[15,20]]` → Output: `2`
- **Q:** H-Index: the largest `h` such that the researcher has at least `h` papers with at least `h` citations each.
  - Key pointer: sort descending and find the last position where `citations[i] >= i+1`; or use a counting array capped at `n` for O(n).
  - **Example:** Input: `[3, 0, 6, 1, 5]` → Output: `3`
- **Q:** Merge two sorted arrays in place, where `nums1` has trailing empty space of size `n`.
  - Key pointer: fill `nums1` from the back with three pointers so no unread element is overwritten.
  - **Example:** Input: `nums1 = [1,2,3,0,0,0]`, `m = 3`, `nums2 = [2,5,6]`, `n = 3` → Output: `[1,2,2,3,5,6]`
- **Q:** Minimum swaps needed to sort an array of distinct integers.
  - Key pointer: pair each value with its index, sort to find each element's target position, then count cycles; a cycle of length L needs L-1 swaps.
  - **Example:** Input: `[4, 3, 2, 1]` → Output: `2` (swap 4↔1 and 3↔2)

## 13. Linked Lists

**Reference:**
- Node definition: `class Node { int val; Node next; Node(int v){val=v;} }`.
- Use a **dummy head** node (`Node dummy = new Node(0); dummy.next = head;`) to simplify edge cases (deleting/inserting at head).
- Slow/fast pointer (Floyd's): `slow` moves 1 step, `fast` moves 2 — finds the middle, or (if they meet) detects a cycle.
- Reversal template: track `prev=null, curr=head`; loop `next=curr.next; curr.next=prev; prev=curr; curr=next;`.
- Nodes are reference types — reassigning a local variable inside a helper doesn't change the caller's pointer; you must mutate `.next` fields or return the new head.
- Merging two sorted lists / merge sort on a list are both O(n log n)-friendly without extra array space.

- **Q:** Print all values of a singly linked list, space-separated.
  - **Example:** Input: `1->2->3->null` → Output: `1 2 3`
- **Q:** Check whether a node with a given value exists in the list.
  - **Example:** Input: `list = 1->2->3->null, value = 2` → Output: `true`
- **Q:** Insert a new node with value B at 0-indexed position C (head if C=0, tail if C exceeds length).
  - **Example:** Input: `list = 1->2->3->null, B = 9, C = 1` → Output: `1->9->2->3->null`
- **Q:** Delete the B-th node (0-indexed) from a list.
  - **Example:** Input: `list = 10->20->30->null, B = 1` → Output: `10->30->null`
- **Q:** Print a linked list in reverse order without modifying its structure.
  - Key pointer: copy values into an array/ArrayList and iterate backward, rather than physically reversing pointers.
  - **Example:** Input: `1->2->3->null` → Output: `3 2 1`
- **Q:** Return the value of the B-th node (0-indexed).
  - **Example:** Input: `list = 5->7->9->null, B = 2` → Output: `9`
- **Q:** Check whether list values are in non-decreasing order.
  - **Example:** Input: `1->2->2->5->null` → Output: `true`
- **Q:** Check if two linked lists (possibly different lengths) are identical.
  - **Example:** Input: `1->2->3->null` and `1->2->null` → Output: `false`
- **Q:** Reverse a singly linked list in-place in one pass (classic 3-pointer: prev/curr/next).
  - **Example:** Input: `1->2->3->null` → Output: `3->2->1->null`
- **Q:** Find the middle node of a singly linked list (slow/fast pointers); for even N, which of the two middles to return (convention-dependent).
  - **Example:** Input: `1->2->3->4->5->null` → Output: `3` (odd N has one middle; for `1->2->3->4->null` the second middle, `3`, is returned under the usual fast-pointer convention)
- **Q:** Reverse a sub-portion of a linked list from position B to C (1-indexed), in-place, one pass.
  - **Example:** Input: `list = 1->2->3->4->5->null, B = 2, C = 4` → Output: `1->4->3->2->5->null`
- **Q:** Remove the B-th node from the end of a list, O(1) extra space.
  - Key pointer: two pointers separated by B nodes; a dummy head simplifies edge cases.
  - **Example:** Input: `list = 1->2->3->4->5->null, B = 2` → Output: `1->2->3->5->null`
- **Q:** Merge two sorted linked lists into one sorted list.
  - Key pointer: use a dummy head + tail pointer.
  - **Example:** Input: `1->3->5->null` and `2->4->null` → Output: `1->2->3->4->5->null`
- **Q:** Reorder a list `A0→A1→...→An` into `A0→An→A1→An-1→...`.
  - Key pointer: find middle, reverse second half, merge alternately.
  - **Example:** Input: `1->2->3->4->null` → Output: `1->4->2->3->null`
- **Q:** Detect and remove a cycle in a linked list (restore to a proper null-terminated list).
  - Key pointer: Floyd's cycle detection, then a second pass to find the cycle's start node.
  - **Example:** Input: `1->2->3->4` where `4.next` points back to node 2 → Output: `1->2->3->4->null`
- **Q:** Find the intersection node of two singly linked lists (no cycles), O(n) time, O(1) space.
  - Key pointer: two pointers that each switch lists upon reaching null — they meet at the intersection (or both null).
  - **Example:** Input: `A = 1->2->3->4->null` and `B = 9->3->4->null` (shared tail starting at node 3) → Output: `node with value 3`
- **Q:** Determine if a linked list is a palindrome.
  - Key pointer: find middle, reverse second half, compare, ideally restore.
  - **Example:** Input: `1->2->1->null` → Output: `true`
- **Q:** Add two numbers represented as linked lists with digits in reverse order; return the sum similarly.
  - Key pointer: track carry across nodes; don't forget a trailing carry needing a new node.
  - **Example:** Input: `2->4->3->null` and `5->6->4->null` (342 + 465) → Output: `7->0->8->null`
- **Q:** Swap every pair of adjacent nodes (change nodes, not values), O(1) extra space.
  - **Example:** Input: `1->2->3->4->5->null` → Output: `2->1->4->3->5->null`
- **Q:** Design an LRU Cache with O(1) `get`/`set`.
  - Key pointer: HashMap (key→node) + doubly linked list for recency order.
  - **Example:** Input: capacity 2; `put(1,1), put(2,2), get(1), put(3,3), get(2)` → Output: `1, -1`
- **Q:** Deep-copy a linked list where each node has a `random` pointer (can point anywhere or null).
  - Key pointer: interleave cloned nodes into the original list, wire up `random` via `cur.next.random = cur.random.next`, then de-interleave.
  - **Example:** Input: list `1->2->3->null` with random(1)=3, random(2)=1, random(3)=null → Output: a new list `1'->2'->3'->null` with random(1')=3', random(2')=1', random(3')=null
- **Q:** Flatten a linked list where each node has `right` (next in main list) and `down` (sorted sub-list) pointers.
  - Key pointer: recursively/iteratively merge current list with the one below it, bottom-up.
  - **Example:** Input: main list `5 -> 10` where `5.down = 7->8` and `10.down = 20` → Output: `5->7->8->10->20->null`
- **Q:** Change every node's value to the nearest multiple of B ≥ current value, using later nodes in the list.
  - Key pointer: monotonic stack scanned right to left.
  - **Example:** Input: `3->7->12->null`, B = 5 → Output: `5->10->15->null`

---
- **Q:** Given a singly linked list A (1 <= length <= 10^5, 1 <= node value <= 10^5) and an integer B (1 <= B <= 10^5), change each node's value to the next nearest multiple of B that appears in the list after that node. A node whose value is already a multiple of B stays unchanged. If no multiple of B appears after a node, that node stays unchanged. Return the head of the changed list.
  - Key pointer: traverse from the tail backwards, remembering the most recent (nearest-to-the-right) multiple of B seen; each non-multiple node takes that value if one exists, otherwise it keeps its value.
  - **Example:** Input: `1 -> 3 -> 5 -> 3`, `B = 5` → Output: `5 -> 5 -> 5 -> 3`. Second example: `3 -> 2 -> 6`, `B = 3` → Output: `3 -> 6 -> 6`.
- **Q:** Given a singly linked list A, swap the first node with the last node (swap the two nodes, not just their values) and return the new head. The list may have 1 or 2 nodes.
  - Key pointer: this is NOT a full reversal — only the two end nodes exchange places and every interior node keeps its position and order. Handle the 1-node case (no change) and the 2-node case (head/tail are adjacent, so the pointer rewiring differs).
  - **Example:** Input: `1 -> 2 -> 3 -> 4` → Output: `4 -> 2 -> 3 -> 1`. Input: `1 -> 2` → Output: `2 -> 1`. Input: `7` → Output: `7`.

## 14. Stacks, Queues, Deque

**Reference:**
- `Deque<Integer> stack = new ArrayDeque<>();` — preferred over legacy `Stack` class; use `push()`/`pop()`/`peek()`.
- `Queue<Integer> q = new LinkedList<>();` or `ArrayDeque` — use `offer()`/`poll()`/`peek()`.
- Balanced-parentheses pattern: push opening brackets, on a closing bracket check the stack top matches, pop.
- Monotonic stack: maintain increasing or decreasing order while pushing; pop whenever the new element breaks that order — core technique for "next greater/smaller element", histogram, and stock-span problems.
- Deque for sliding window max/min: keep indices with values in monotonic order, drop from the front when out of window range, drop from the back when a new value invalidates older smaller/larger ones.
- Two-stack trick implements a FIFO queue; two-queue trick implements a LIFO stack.

- **Q:** Evaluate a Reverse Polish Notation (postfix) expression given as an array of strings.
  - **Example:** Input: `["2","1","+","3","*"]` → Output: `9`
- **Q:** Check if a string of `{}()[]` is balanced.
  - **Example:** Input: `"{[()]}"` → Output: `true`
- **Q:** Repeatedly remove the first consecutive identical character pair until none remain.
  - Key pointer: stack — push unless it matches the top, else pop.
  - **Example:** Input: `"aabbca"` → Output: `"ca"` (remove `aa` → `bbca` → remove `bb` → `ca`)
- **Q:** Convert infix (`^`,`/`,`*`,`+`,`-`) to postfix.
  - Key pointer: `^` highest precedence, then `*`/`/`, then `+`/`-`; use an operator stack.
  - **Example:** Input: `a+b*c` → Output: `abc*+`
- **Q:** N players pass a ball; positive id = forward pass, 0 = back pass (to whoever passed to current holder). Find final holder.
  - Key pointer: model with a stack — push on forward passes, pop on back passes.
  - **Example:** Input: N = 3, passes = `[2, 3, 0]` (ball starts with player 1) → Output: `2`
- **Q:** Determine if an arithmetic expression string has redundant parentheses.
  - **Example:** Input: `((a+b))` → Output: `true`
- **Q:** Design a stack supporting `push`, `pop`, `top`, `getMin` all O(1).
  - Key pointer: maintain a parallel "min stack."
  - **Example:** Input: `push 3, push 5, getMin, push 2, push 1, getMin, pop, getMin` → Output: `3, 1, 2`
- **Q:** For each array element, find the nearest strictly-smaller element to its left (-1 if none).
  - Key pointer: monotonic increasing stack.
  - **Example:** Input: `[4, 5, 2, 10, 8]` → Output: `[-1, 4, -1, 2, 2]`
- **Q:** Largest Rectangle in Histogram.
  - Key pointer: monotonic increasing stack of indices; pop and compute area when a shorter bar is found.
  - **Example:** Input: `[2, 1, 5, 6, 2, 3]` → Output: `10`
- **Q:** Find the Next Greater Element for every array element (-1 if none).
  - Key pointer: monotonic decreasing stack, process right to left (or left to right with pending stack).
  - **Example:** Input: `[4, 5, 2, 25]` → Output: `[5, 25, 25, -1]`
- **Q:** Implement a FIFO queue using only stack operations.
  - Key pointer: two stacks — enqueue stack and dequeue stack, transfer only when dequeue stack is empty.
  - **Example:** Input: `enqueue 1, enqueue 2, dequeue, enqueue 3, dequeue, dequeue` → Output: `1, 2, 3`
- **Q:** Find the first A positive integers (ascending) whose digits consist only of 1, 2, 3.
  - Key pointer: BFS/queue approach, appending 1/2/3 to previously generated numbers.
  - **Example:** Input: A = 5 → Output: `1, 2, 3, 11, 12`
- **Q:** A "Perfect Number" uses only digits 1,2, has even digit count, and is a palindrome; find the A-th one.
  - **Example:** Input: A = 4 → Output: `1221` (sequence: 11, 22, 1111, 1221, ...)
- **Q:** Reverse the first B elements of an array using an auxiliary queue.
  - **Example:** Input: `[1,2,3,4,5], B = 3` → Output: `[3,2,1,4,5]`
- **Q:** CPU tasks in a queue; each cycle perform the front task if it matches required order, else move it to back — find min cycles.
  - **Example:** Input: queue = `[1, 2, 3]`, required order = `[2, 1, 3]` → Output: `5` (cycle 1 moves task 1 to back, cycle 2 runs 2, cycle 3 moves 3 to back, cycle 4 runs 1, cycle 5 runs 3)
- **Q:** Given a letter sequence, after each letter output the first letter so far occurring exactly once (or "#" if none).
  - Key pointer: character counts + deque of candidate unique characters, popping stale candidates from the front.
  - **Example:** Input: `"aabc"` → Output: `a#bb`
- **Q:** Sliding Window Maximum — max value in every window of size B.
  - Key pointer: deque of indices in decreasing value order, remove out-of-window indices.
  - **Example:** Input: `[1,3,-1,-3,5,3,6,7], B = 3` → Output: `[3,3,5,5,6,7]`
- **Q:** For every window of size B, compute sum of (min+max) of that window, mod 1e9+7.
  - Key pointer: compute sliding-window min and max independently, each with its own monotonic deque.
  - **Example:** Input: `[1,2,3], B = 2` → Output: `8` (windows [1,2] gives 1+2=3, [2,3] gives 2+3=5)

---
- **Q:** Given an integer array A of size N (1 <= N <= 10^5, 1 <= A[i] <= 10^9), for each index i define LeftSpecialValue as the largest index j < i with A[j] > A[i] (0 if none), and RightSpecialValue as the smallest index j > i with A[j] > A[i] (0 if none). The special product of i is LeftSpecialValue * RightSpecialValue. Return the maximum special product over all indices, modulo 10^9 + 7.
  - Key pointer: compute the nearest strictly greater element on the left and on the right for every index with two monotonic stacks, then take the maximum of left[i] * right[i] (use long arithmetic).
  - **Example:** Input: `A = [1, 5, 2, 3, 2]` → Output: `3` (index 2 has left index 1 and right index 3, product 1 * 3). Second example: `A = [8, 2, 7, 4, 9, 10]` → Output: `8` (index 3 has left index 2 and right index 4, product 2 * 4).
- **Q:** There are N poles (2 <= N <= 10^5) with distinct heights A[i] (1 <= A[i] <= 10^9). Two poles i < j can be connected if every pole strictly between them has height smaller than min(A[i], A[j]). Return the total number of such pairs of poles.
  - Key pointer: monotonic decreasing stack; for each new pole j, every popped pole forms one valid pair with j, and if a taller pole remains on the stack it forms one more valid pair with j.
  - **Example:** Input: `A = [4, 3, 6, 1, 10]` → Output: `6` (adjacent pairs (4,3), (3,6), (6,1), (1,10), plus (4,6) and (6,10)). Second example: `A = [1, 2, 4, 3, 5]` → Output: `5`.

## 15. Trees (Binary Trees & BST)

**Reference:**
- Node definition: `class Node { int val; Node left, right; Node(int v){val=v;} }`.
- Traversals: Preorder (root-left-right), Inorder (left-root-right — gives sorted order for a BST), Postorder (left-right-root), Level-order (BFS with a queue).
- Height/diameter/subtree-sum problems are naturally post-order (need children's results before the parent's).
- BST property: left subtree < node < right subtree — enables O(log n) search/insert/delete on a balanced tree, and makes inorder traversal always sorted.
- LCA (general tree): recurse both sides, if both sides return non-null the current node is the LCA. LCA (BST): walk down from root, go left/right based on whether both targets are smaller/larger than current node.
- Morris Traversal: inorder traversal in O(1) extra space using temporary "threaded" links instead of a stack/recursion.
- Horizontal distance (HD) = `root HD(0)`, left child `HD-1`, right child `HD+1` — key to vertical/top/bottom view problems.

- **Q:** Count nodes in a binary tree.
  - **Example:** Input: `[1,2,3,4,5]` (level-order, heap layout = `1(2(4,5),3)`) → Output: `5`
- **Q:** Find the height of a binary tree.
  - **Example:** Input: `1(2(4,5),3)` → Output: `3`
- **Q:** Compute the sum of all node values.
  - **Example:** Input: `1(2(4,5),3)` → Output: `15`
- **Q:** Find the maximum value among all nodes.
  - **Example:** Input: `3(9,1)` → Output: `9`
- **Q:** Check if two binary trees are identical.
  - **Example:** Input: `1(2,3)` and `1(2,_)` → Output: `false`
- **Q:** Check if a binary tree is symmetric (mirror of itself).
  - **Example:** Input: `1(2(_,3),2(3,_))` → Output: `true`
- **Q:** Return the inorder, preorder, and postorder traversals of a binary tree (iteratively, with a stack).
  - **Example:** Input: `1(2(4,5),3)` → Output: inorder `4 2 5 1 3`; preorder `1 2 4 5 3`; postorder `4 5 2 3 1`
- **Q:** Return the level-order traversal (grouped by level, BFS).
  - **Example:** Input: `1(2(4,5),3)` → Output: `[[1],[2,3],[4,5]]`
- **Q:** Return the left view / right view / top view / bottom view of a binary tree.
  - Key pointer: use horizontal distance (HD) via BFS; top view keeps the *first* node seen per HD, bottom view keeps the *last*.
  - **Example:** Input: `1(2(4,5),3(_,6))`, top view → Output: `4 2 1 3 6`
- **Q:** Return the zigzag (spiral) level-order traversal.
  - **Example:** Input: `1(2(4,5),3)` → Output: `[[1],[3,2],[4,5]]`
- **Q:** Return the vertical-order traversal grouped by HD.
  - Key pointer: among same-HD nodes, the one with lesser depth comes first.
  - **Example:** Input: `1(2(4,5),3(_,6))` → Output: `[[4],[2],[1,5],[3],[6]]`
- **Q:** Construct a binary tree from preorder+inorder (or inorder+postorder) traversal arrays, no duplicate values.
  - **Example:** Input: preorder `[1,2,4,5,3]`, inorder `[4,2,5,1,3]` → Output: `1(2(4,5),3)`, i.e. level-order `[1,2,3,4,5]`
- **Q:** Find the difference between sum at odd levels and sum at even levels (root = level 1).
  - **Example:** Input: `1(2(4,5),3(_,6))` → Output: `11` (odd-level sum 1+15=16 minus even-level sum 5)
- **Q:** Return the boundary traversal (anti-clockwise, no duplicate nodes).
  - **Example:** Input: `1(2(4,5),3(_,6))` → Output: `1 2 4 5 6 3`
- **Q:** Determine if a binary tree is a "sum-tree" (every node's value = sum of all nodes in its subtrees).
  - **Example:** Input: `26(10(4,6),3(_,3))` → Output: `true` (leaves count as sum-trees by convention)
- **Q:** Determine if a tree can be split into two equal-sum trees by removing one edge.
  - Key pointer: check if any subtree sum S satisfies `total - S == S`.
  - **Example:** Input: `1(2,3)` → Output: `true` (removing the edge to 3 gives subtrees summing to 3 and 3)
- **Q:** Find the LCA of two nodes in a general (not necessarily BST) binary tree.
  - **Example:** Input: `1(2(4,5),3)`, nodes 4 and 5 → Output: `2`
- **Q:** Populate each node's `next` pointer to its next-right neighbor at the same level (perfect binary tree assumed).
  - **Example:** Input: `1(2(4,5),3(6,7))` → Output: `next(4)=5, next(5)=6, next(6)=7, next(2)=3, next(1)=next(3)=next(7)=null`
- **Q:** Compute the diameter of a binary tree (longest path between any two nodes, in edges).
  - Key pointer: diameter at a node = height(left)+height(right); compute via post-order.
  - **Example:** Input: `1(2(4,5),3)` → Output: `3` (path 4-2-1-3)
- **Q:** In a BST, determine if two different nodes sum to a target B.
  - **Example:** Input: `5(3(2,4),7(6,8))`, B = 9 → Output: `true` (3+6)
- **Q:** Check whether a value exists in a BST.
  - **Example:** Input: `5(3(2,4),7(6,8))`, value = 4 → Output: `true`
- **Q:** Validate whether a binary tree is a valid BST.
  - **Example:** Input: `5(1,4(3,6))` → Output: `false` (4 is in the right subtree of 5 but is smaller)
- **Q:** Convert a sorted array into a height-balanced BST.
  - Key pointer: repeatedly pick the middle element as root.
  - **Example:** Input: `[1,2,3]` → Output: `2(1,3)`
- **Q:** Two nodes in a BST were swapped by mistake — identify them, ideally in O(1) extra space.
  - Key pointer: Morris inorder traversal to detect the two out-of-order nodes without recursion/extra array.
  - **Example:** Input: `3(1,2)` (correct tree is `2(1,3)`) → Output: `2 and 3`
- **Q:** Given the preorder traversal of a binary tree, determine if it could be a BST where every internal node has exactly one child.
  - **Example:** Input: preorder `[5,3,6]` → Output: `false` (6 must be under 3, but 6 > 5 cannot be in 5's left subtree)
- **Q:** Count nodes in a BST whose value lies within range [B,C].
  - **Example:** Input: `5(3(2,4),7(6,8))`, B = 3, C = 6 → Output: `4` (nodes 3, 4, 5, 6)
- **Q:** Find the Bth smallest element in a BST.
  - Key pointer: inorder traversal yields sorted order.
  - **Example:** Input: `5(3(2,4),7(6,8))`, B = 3 → Output: `4`
- **Q:** Find the LCA of two nodes in a BST (values guaranteed to exist).
  - Key pointer: the first node (top-down) whose value lies between the two targets.
  - **Example:** Input: `5(3(2,4),7(6,8))`, nodes 2 and 4 → Output: `3`
- **Q:** Find the distance (edges) between two BST nodes given their keys.
  - Key pointer: `distance(B,C) = distance(LCA,B) + distance(LCA,C)`.
  - **Example:** Input: `5(3(2,4),7(6,8))`, B = 2, C = 8 → Output: `4` (path 2-3-5-7-8)
- **Q:** Find the sum of all values common to two BSTs, mod 1e9+7, in one pass each.
  - **Example:** Input: BST1 `3(1,4)`, BST2 `4(3,5)` → Output: `7` (common values 3 and 4)
- **Q:** Transform a BST into a "Greater Sum Tree" where each node = original value + sum of all greater node values.
  - Key pointer: reverse in-order (right-root-left) traversal with a running sum.
  - **Example:** Input: `2(1,3)` → Output: `5(6,3)`
- **Q:** Given the root of a tree, find the magical value for each query B[i] — the largest BST element ≤ B[i].
  - Key pointer: go right when current ≤ target (candidate), go left when current > target.
  - **Example:** Input: BST `5(3(2,4),7(6,8))`, queries `[5, 4, 9]` → Output: `[5, 4, 8]`
- **Q:** Determine if a binary tree is "awesome" (complete binary tree — fully filled except possibly the last level, left-justified).
  - **Example:** Input: `1(2(4,5),3(6,_))` → Output: `true`
- **Q:** Find the sum of left leaves of a binary tree.
  - Key pointer: a left leaf must have no children AND be the left child of its parent.
  - **Example:** Input: `1(2(4,5),3(_,6))` → Output: `4` (only 4 is a left leaf)
- **Q:** Count nodes whose value is strictly greater than all of their ancestors.
  - **Example:** Input: `3(1(4,_),5(_,2))` → Output: `3` (nodes 3, 4, 5)
- **Q:** Invert a binary tree (swap left/right children recursively).
  - **Example:** Input: `1(2(4,5),3)` → Output: `1(3,2(5,4))`
- **Q:** Find the lowest common ancestor of ALL the deepest nodes in a tree.
  - **Example:** Input: `1(2(4,_),3(_,5(6,7)))` → Output: `5` (deepest nodes are 6 and 7)
- **Q:** Given two trees where you may swap a node's left/right children, find min swaps to make them identical (-1 if impossible).
  - **Example:** Input: A = `1(2(4,_),3)`, B = `1(3,2(_,4))` → Output: `2` (swap at root, then swap at node 2)
- **Q:** Given a tree where node values represent productivity, find the max sum of productivity across any single level.
  - **Example:** Input: `1(2(4,5),3(_,6))` → Output: `15` (level sums 1, 5, 15)
- **Q:** For each query (L,X) on a tree rooted at 1, find smallest node value at depth ≡ L (mod maxDepth+1) that is ≥ X.
  - Key pointer: group values by `depth mod (maxDepth+1)` into sorted lists, binary search per query.
  - **Example:** Input: tree `1(2(4,5),3(_,6))`, query (L=1, X=3) → Output: `3` (depth-1 nodes are 2 and 3)

---
- **Q:** Given the root A and the root B of two binary trees (1 <= number of nodes <= 10^5, values 1 <= v <= 10^9, all values distinct). In one operation you may swap the left and right child pointers of any single node of tree A (tree B cannot be changed). Return the minimum number of operations needed to make A structurally identical to B with matching node values, or -1 if it is impossible.
  - Key pointer: swaps never change which node is the parent of which, so first check that each node has the same set of children in A and B (otherwise -1); then each node whose left/right children are in the opposite order from B needs exactly one swap, and those swaps are independent.
  - **Example:** Input: `A = 1(2(5,_),3)`, `B = 1(3,2(_,5))` → Output: `2` (swap at root and at node 2). Second example: `A = 1(3(5,_),2)`, `B = 1(3,2(_,5))` → Output: `-1` (node 5 hangs under 3 in A but under 2 in B, and swaps cannot move it).
- **Q:** Given the root of a binary search tree with distinct values (1 ≤ N ≤ 100, 0 ≤ Node.val ≤ 100), transform it into a "Maximum Sum Tree": every node's new value equals its original value plus the maximum value in its left subtree plus the maximum value in its right subtree (a missing subtree contributes 0). Return the root of the transformed tree. In the level-order input format, -1 marks a null child.
  - Key pointer: post-order recursion that returns the subtree maximum; for a BST the maximum of a subtree is its rightmost node, and each node's new value uses the children's subtree maxima computed first.
  - **Example:** Input: A = [8, 3, 9, 2, 6, -1, 10] → Output: `[24, 11, 19, 2, 6, -1, 10]` (node 8: 8+6+10; node 3: 3+2+6; node 9: 9+0+10). Input: A = [2, 1, 5] → Output: `[8, 1, 5]`.

## 16. Tries

**Reference:**
- Node: `class TrieNode { TrieNode[] children = new TrieNode[26]; boolean isEnd; }` (or a HashMap<Character,TrieNode> for sparse alphabets).
- Insert/search both run in O(word length), independent of how many words are stored — much faster than scanning all words.
- Per-node counters (`passCount`, `endCount`) enable prefix-count queries ("how many words start with this prefix") in O(prefix length).
- Shortest unique prefix: the prefix ending at the first node where `passCount == 1`.

- **Q:** Given a dictionary and a query array, check for each query whether it exists in the dictionary (binary 0/1 array).
  - Key pointer: build a Trie (or HashSet) for O(word length) lookups instead of O(n·m) linear search.
  - **Example:** Input: dictionary `["cat","dog"]`, queries `["cat","cow","dog"]` → Output: `[1,0,1]`
- **Q:** Given N words (no word a prefix of another), find the shortest unique prefix of each.
  - Key pointer: Trie with a per-node count of passing words; shortest unique prefix ends at the first node with count==1.
  - **Example:** Input: `["zebra","dove","dog","duck"]` → Output: `["z","dov","dog","du"]`
- **Q:** Design a contact-finder: add a name, and count contacts starting with a given prefix.
  - Key pointer: Trie with a counter per node, incremented on insert.
  - **Example:** Input: add `"alice"`, add `"alan"`, count prefix `"al"` → Output: `2`

- **Q:** Implement a Trie with `insert`, `search` and `startsWith`.
  - Key pointer: one node per character with a children array/map and an `isEnd` flag; `search` needs `isEnd`, `startsWith` does not.
  - **Example:** `insert("apple")`, `search("apple")` → `true`, `search("app")` → `false`, `startsWith("app")` → `true`, `insert("app")`, `search("app")` → `true`
- **Q:** Word Search II: find all dictionary words that can be traced in a letter grid (adjacent cells, no cell reused within a word).
  - Key pointer: build a Trie of the words and run one DFS from each cell, walking the Trie in step; prune a Trie branch once its words are found, which beats running a separate DFS per word.
  - **Example:** Input: board `[[o,a,a,n],[e,t,a,e],[i,h,k,r],[i,f,l,v]]`, words `["oath","pea","eat","rain"]` → Output: `["oath","eat"]`
- **Q:** Longest common prefix of N strings, using a Trie.
  - Key pointer: insert all words, then walk from the root while the current node has exactly one child and is not the end of a word.
  - **Example:** Input: `["flower","flow","flight"]` → Output: `"fl"`; Input: `["dog","racecar","car"]` → Output: `""`
- **Q:** Search-box autocomplete: after each typed character, return up to 3 lexicographically smallest products that match the current prefix.
  - Key pointer: sort the products and keep at most 3 per Trie node, or binary-search the sorted array for each prefix.
  - **Example:** Input: products `["mobile","mouse","moneypot","monitor","mousepad"]`, typed `"mouse"` → Output (last three steps): `["mouse","mousepad"]` each; the first two steps give `["mobile","moneypot","monitor"]`
- **Q:** Replace each word in a sentence with the shortest dictionary root that is its prefix.
  - Key pointer: insert the roots into a Trie; for each word walk until the first `isEnd` node, and keep the word unchanged if none is found.
  - **Example:** Input: dictionary `["cat","bat","rat"]`, sentence `"the cattle was rattled by the battery"` → Output: `"the cat was rat by the bat"`
- **Q:** Maximum XOR of any two numbers in an array.
  - Key pointer: insert each number as a 31-bit binary string into a Trie; for each number walk the opposite bit at every level when that branch exists, which gives O(31·n).
  - **Example:** Input: `[3, 10, 5, 25, 2, 8]` → Output: `28` (5 XOR 25)
- **Q:** Count the distinct non-empty substrings of a string.
  - Key pointer: insert every suffix into a Trie; the number of nodes (excluding the root) equals the number of distinct substrings. O(n²) time and space.
  - **Example:** Input: `"abab"` → Output: `7` (a, b, ab, ba, aba, bab, abab)
- **Q:** Delete a word from a Trie without breaking other words.
  - Key pointer: recurse to the end node, clear `isEnd`, then on the way back remove a node only if it has no children and is not the end of another word.
  - **Example:** After `insert("app")` and `insert("apple")`, `delete("apple")` → `search("app")` is still `true` and `startsWith("appl")` is `false`
---

## 17. Greedy Algorithms

**Reference:**
- A greedy choice is valid only when the problem has "optimal substructure" + "greedy-choice property" — making the locally-best choice never precludes a globally optimal solution. If elements must be kept whole (0/1 knapsack), greedy by ratio alone is NOT valid — that needs DP.
- Classic pattern: sort by some key (finish time, ratio, deadline) first, then scan once making the obvious choice each step.
- Exchange-argument is the standard proof technique: show any optimal solution can be transformed into the greedy one without making it worse.
- When "greedy doesn't obviously work," suspect it actually needs DP or binary-search-on-answer instead.

- **Q:** Fractional Knapsack — items can be broken, maximize value for a capacity (returned as floor(value×100)).
  - Key pointer: sort by value/weight ratio descending; this greedy is valid only because items are fractional (unlike 0/1).
  - **Example:** Input: `W=50, items (value,weight) = (60,10),(100,20),(120,30)` → Output: `24000` (take all of the first two, 2/3 of the third: 60+100+80=240.00, ×100)
- **Q:** Activity Selection — max number of non-overlapping activities.
  - Key pointer: sort by finish time, greedily pick each activity whose start ≥ last finish.
  - **Example:** Input: `[(1,3),(2,5),(4,6)]` (start,finish) → Output: `2` (pick (1,3) and (4,6))
- **Q:** N jobs (start, finish, profit) — Weighted Job Scheduling for max total profit.
  - Key pointer: sort by finish time, DP with binary search for the latest non-conflicting job.
  - **Example:** Input: `[(1,3,50),(2,5,20),(4,6,100)]` (start,finish,profit) → Output: `150` (pick (1,3,50) and (4,6,100))
- **Q:** Split candies of two types among A people (each gets one type, ≥1 candy); maximize the minimum received, X.
  - Key pointer: binary search on X, feasibility via `B/X + C/X ≥ A`.
  - **Example:** Input: `A=2, B=5, C=7` → Output: `5` (one person gets the 5 candies, the other gets the 7; min received = 5)
- **Q:** Minimum total adjacent hops to make all occupied seats in a row contiguous.
  - Key pointer: shift by index, minimize sum of absolute differences to the median.
  - **Example:** Input: `seats at positions [0,2,3,7]` → Output: `4` (shifted targets 1,2,3,4 cost 1+0+0+3)
- **Q:** A passengers buy tickets in order from B ships (price = current vacant seats); find max and min total revenue.
  - Key pointer: maximize via always selling from the fullest ship (max-heap); minimize via emptiest non-empty ship.
  - **Example:** Input: `ships vacant seats=[3,1], passengers=2` → Output: `max=5, min=4` (max: 3 then 2; min: 1 then 3)
- **Q:** Currency system with coins 5^0, 5^1, ... — min coins to make exact amount A.
  - **Example:** Input: `A=131` → Output: `3` (125 + 5 + 1)
- **Q:** N children with weights, pair ≤2 per ride under weight cap B, minimize rides.
  - Key pointer: sort, two-pointer pairing lightest with heaviest that still fits.
  - **Example:** Input: `weights=[3,5,3,4], B=7` → Output: `3` (rides: [5], [3,4], [3])
- **Q:** Minimum cost to remove all elements, where cost per removal = sum of elements currently present.
  - Key pointer: sort, always remove the current largest first.
  - **Example:** Input: `[3,1,2]` → Output: `10` (remove 3 costs 6, remove 2 costs 3, remove 1 costs 1)

---
- **Q:** N balls sit on the X-axis at positions A[i] (3 <= N <= 10^5, 1 <= A[i] <= 10^9). A ball is an "endpoint ball" if it has the smallest or largest position. Each turn you pick an endpoint ball and move it to an unoccupied position so it is no longer an endpoint. The game ends when no move is possible, i.e. the balls occupy consecutive positions. Return [minimum number of moves, maximum number of moves] the game could last.
  - Key pointer: reason about the sorted positions and the gaps between them; a move is only possible at an endpoint, so the min and max counts come from the best and worst choice of which endpoint to move and where it lands.
  - **Example:** Input: A = [1, 2, 3] → Output: `[0, 0]` (already consecutive); Input: A = [1, 3, 5, 7] → Output: `[2, 2]`
- **Q:** You are given an array A of N stone weights (1 ≤ N ≤ 10^4, 1 ≤ A[i] ≤ 10^6). Each turn, take the two heaviest stones x and y (x ≤ y) and smash them: if x == y both are destroyed; if x != y the stone of weight x is destroyed and the stone of weight y gets new weight y - x. Repeat until at most one stone is left. Return the weight of the last remaining stone, or 0 if no stones are left.
  - Key pointer: keep the stones in a max-heap; pop the two heaviest each turn and push back |y - x| only when it is non-zero. O(N log N).
  - **Example:** Input: A = [1, 2, 3, 4, 5] → Output: `1` (5,4 → 1; 3,2 → 1; 1,1 destroyed; one stone of weight 1 remains). Input: A = [3, 5, 7, 1, 4, 2, 8, 6] → Output: `0`.
- **Q:** Jump Game: each element is the maximum jump length from that index; can you reach the last index?
  - Key pointer: track the farthest reachable index while scanning; if the current index exceeds it, return false.
  - **Example:** Input: `[2,3,1,1,4]` → Output: `true`; Input: `[3,2,1,0,4]` → Output: `false`
- **Q:** Jump Game II: minimum number of jumps to reach the last index (it is always reachable).
  - Key pointer: BFS by levels in disguise: keep the end of the current jump range and the farthest reach; take a jump when the scan reaches the range end.
  - **Example:** Input: `[2,3,1,1,4]` → Output: `2`
- **Q:** Gas Station on a circular route: return the starting station index that completes the circuit, or -1.
  - Key pointer: if total gas >= total cost an answer exists; reset the start to the next index whenever the running tank goes negative.
  - **Example:** Input: gas `[1,2,3,4,5]`, cost `[3,4,5,1,2]` → Output: `3`
- **Q:** Minimum number of intervals to remove so the rest do not overlap.
  - Key pointer: sort by end time and keep an interval whenever its start is >= the last kept end; removals = total − kept.
  - **Example:** Input: `[[1,2],[2,3],[3,4],[1,3]]` → Output: `1`
- **Q:** Minimum number of railway platforms needed given arrival and departure times.
  - Key pointer: sort both arrays and sweep: an arrival before the earliest pending departure needs a new platform.
  - **Example:** Input: arr `[900,940,950,1100,1500,1800]`, dep `[910,1200,1120,1130,1900,2000]` → Output: `3`
- **Q:** Assign cookies: each child needs a minimum cookie size; each cookie goes to one child. Maximize content children.
  - Key pointer: sort both lists and give the smallest sufficient cookie to the least greedy unsatisfied child.
  - **Example:** Input: g `[1,2,3]`, s `[1,1]` → Output: `1`; Input: g `[1,2]`, s `[1,2,3]` → Output: `2`
- **Q:** Partition a string into as many parts as possible so each letter appears in at most one part; return the part sizes.
  - Key pointer: record each letter's last index, extend the current part's end to the maximum last index seen, and cut when the scan reaches it.
  - **Example:** Input: `"ababcbacadefegdehijhklij"` → Output: `[9, 7, 8]`
- **Q:** Candy: children in a line each get at least one candy, and a child with a higher rating than a neighbour must get more than that neighbour. Minimum total candies?
  - Key pointer: two passes: left-to-right to satisfy the left neighbour, right-to-left to satisfy the right one, taking the max at each index.
  - **Example:** Input: `[1,0,2]` → Output: `5`; Input: `[1,2,2]` → Output: `4`
- **Q:** Task Scheduler: identical tasks need at least `n` intervals between repeats. Minimum total time to finish all tasks.
  - Key pointer: the most frequent task dictates the frame: `(maxFreq-1)*(n+1) + countOfTasksWithMaxFreq`, and the answer is never less than the task count.
  - **Example:** Input: tasks `[A,A,A,B,B,B]`, `n = 2` → Output: `8`

## 18. Dynamic Programming

**Reference:**
- DP applies when a problem has overlapping subproblems + optimal substructure. Steps: define state, write recurrence, identify base case(s), decide top-down (memo) vs bottom-up (tabulation).
- 0/1 Knapsack: iterate capacity from HIGH to LOW in the 1D array (each item used once). Unbounded Knapsack: iterate capacity LOW to HIGH (item reusable). This direction is the single most common bug source.
- String DP (LCS, Edit Distance, palindrome problems) typically uses a 2D table `dp[i][j]` over prefixes/substrings of the two strings.
- Grid DP (Unique Paths, Min Path Sum) fills `dp[i][j]` from top-left, combining `dp[i-1][j]` and `dp[i][j-1]`.
- LIS in O(n log n): maintain a "tails" array of smallest tail value for each achievable subsequence length, binary search to place each new element.
- Interval DP (Matrix Chain Multiplication, Palindrome Partitioning): `dp[i][j]` computed from smaller sub-intervals, iterate by increasing interval length.

- **Q:** Compute the A-th Fibonacci number iteratively, O(N).
  - **Example:** Input: `A=10` → Output: `55` (F0=0, F1=1)
- **Q:** Climbing stairs — count distinct ways to reach the top (1 or 2 steps at a time), mod 1e9+7.
  - Key pointer: Fibonacci in disguise.
  - **Example:** Input: `n=3` → Output: `3` (1+1+1, 1+2, 2+1)
- **Q:** Staircase with per-step cost; minimum cost to reach top (dp[i]=cost[i]+min(dp[i-1],dp[i-2])).
  - **Example:** Input: `cost=[10,15,20]` → Output: `15` (start on step 1, pay 15, then jump to the top)
- **Q:** Minimum count of numbers whose squares sum to A.
  - Key pointer: variation of coin-change/perfect-squares DP.
  - **Example:** Input: `A=12` → Output: `3` (4+4+4)
- **Q:** Count ways to light some of A lights with no two consecutive on, mod 1e9+7.
  - Key pointer: Fibonacci-like recurrence.
  - **Example:** Input: `A=3` → Output: `5` (sets {}, {1}, {2}, {3}, {1,3}; the empty set is counted)
- **Q:** Rod Cutting — max value from cutting a rod using given piece prices (unbounded knapsack pattern).
  - **Example:** Input: `rod length=4, prices=[1,5,8,9]` (price of length 1..4) → Output: `10` (cut into 2+2 for 5+5)
- **Q:** In a 2×N grid, choose numbers to maximize sum with no two chosen cells adjacent (incl. diagonally).
  - **Example:** Input: `[[1,2,3],[4,5,6]]` → Output: `10` (pick 4 in column 1 and 6 in column 3)
- **Q:** Unique Paths with obstacles in an N×M grid (right/down moves only).
  - **Example:** Input: `[[0,0,0],[0,1,0],[0,0,0]]` (1 = obstacle) → Output: `2`
- **Q:** Minimum Path Sum from top-left to bottom-right (right/down moves only).
  - **Example:** Input: `[[1,3,1],[1,5,1],[4,2,1]]` → Output: `7` (1→3→1→1→1)
- **Q:** Matrix Chain Multiplication — min scalar multiplications for a chain of matrices.
  - Key pointer: interval DP, `dp[i][j] = min over k of dp[i][k]+dp[k+1][j]+cost`.
  - **Example:** Input: `dims=[1,2,3,4]` (matrices 1×2, 2×3, 3×4) → Output: `18` ((A1·A2)·A3 = 6 + 12)
- **Q:** 0-1 Knapsack vs Unbounded Knapsack — contrast the DP update direction (backwards vs forwards over capacity).
  - **Example:** Input: `one item (w=2, v=3), capacity=5` → Output: `0/1 → 3, unbounded → 6` (0/1 backwards loop uses it once; unbounded forwards loop reuses it twice)
- **Q:** Candy-packet shopping: maximize total sweetness within a nibble budget, packets reusable (unbounded knapsack).
  - **Example:** Input: `budget=5, packets (cost,sweetness)=(2,3),(3,4)` → Output: `7` (packets of cost 2 and 3)
- **Q:** Minimum cost to exactly satisfy every friend's eating capacity using reusable dishes (unbounded "coin change to exact amount").
  - **Example:** Input: `dish costs [1,3,4], target=6` → Output: `2` (3+3)
- **Q:** Longest Common Subsequence of two strings.
  - **Example:** Input: `"abcde", "ace"` → Output: `3` ("ace")
- **Q:** Longest Palindromic Subsequence.
  - Key pointer: equivalent to LCS of the string and its reverse.
  - **Example:** Input: `"bbbab"` → Output: `4` ("bbbb")
- **Q:** Edit Distance — min insert/delete/replace ops to convert string A to B.
  - **Example:** Input: `A="cat", B="cut"` → Output: `1` (replace 'a' with 'u')
- **Q:** Wildcard Matching (`?`, `*`), solvable in O(1) extra space with two pointers tracking the last `*`.
  - **Example:** Input: `s="aa", p="*"` → Output: `true`
- **Q:** Regex Matching (`.`, `*` — `*` applies to the preceding element).
  - **Example:** Input: `s="aa", p="a*"` → Output: `true`
- **Q:** Interleaving String — can C be formed by interleaving A and B preserving order?
  - **Example:** Input: `A="ab", B="cd", C="acbd"` → Output: `true` (a from A, c from B, b from A, d from B)
- **Q:** Palindrome Partitioning II — min cuts so every substring is a palindrome.
  - Key pointer: precompute an isPalindrome[i][j] table first.
  - **Example:** Input: `"aab"` → Output: `1` (cut into "aa" | "b")
- **Q:** Longest Increasing Subsequence.
  - Key pointer: O(n log n) via a "tails" array + binary search.
  - **Example:** Input: `[10,9,2,5,3,7,101,18]` → Output: `4` (e.g. 2,3,7,101)
- **Q:** Given array A and B,C,D find max of `A[i]*B + A[j]*C + A[k]*D` for i≤j≤k.
  - Key pointer: precompute running maxes left to right, combine.
  - **Example:** Input: `A=[1,2,3], B=1, C=2, D=3` → Output: `18` (i=j=k=2: 3+6+9)
- **Q:** N towers heights A; jump i→i+1 costs B·|diff| or i→i+2 costs C·|diff|; min total cost to reach tower N.
  - Key pointer: simple O(N) DP, `dp[i]=min(dp[i-1]+costA, dp[i-2]+costB)`.
  - **Example:** Input: `heights=[10,20,30], B=1, C=2` → Output: `20` (1→2→3 costs 10+10; 1→3 directly costs 40)

---
- **Q:** Given integer arrays A (values) and B (weights) of size N (1 <= N <= 10^3, 1 <= A[i], B[i] <= 10^3) and an integer C (1 <= C <= 10^3) as the knapsack capacity, choose a subset of items, each item used at most once and never split, with total weight <= C, to maximize total value. Return the maximum total value.
  - Key pointer: 1D dp over capacity; for each item iterate the capacity from C down to B[i] so the item is counted at most once: dp[w] = max(dp[w], dp[w - B[i]] + A[i]).
  - **Example:** Input: `A = [60, 100, 120]`, `B = [10, 20, 30]`, `C = 50` → Output: `220` (take items 2 and 3, weights 20 + 30 = 50, values 100 + 120).
- **Q:** Rishik can buy from N candy packets (1 <= N <= 700). Packet i contains A[i] candies costing C[i] nibbles, and each candy in packet i has sweetness B[i] (1 <= A[i], B[i], C[i] <= 1000). He has D nibbles (1 <= D <= 1000). He may buy any set of packets, each packet at most once and only as a whole packet, with total cost <= D. Return the maximum total sweetness he can get.
  - Key pointer: 0/1 knapsack where each packet is one item with weight C[i] and value A[i] * B[i] (total sweetness of the packet), capacity D; unlike the unbounded candy-packet variant, each packet can only be taken once.
  - **Example:** Input: `A = [1, 2, 3]`, `B = [2, 2, 10]`, `C = [2, 3, 9]`, `D = 8` → Output: `6` (take packets 1 and 2: cost 2 + 3 = 5, sweetness 2 + 4 = 6; packet 3 alone costs 9 > 8).
- **Q:** You are given an array A of N stair costs (2 ≤ N ≤ 1000, 0 ≤ A[i] ≤ 999) and an index B (0 ≤ B < N). You may start from stair 0 or stair 1 and, each move, climb one or two stairs; you pay the cost of each stair you land on. The B-th stair cannot be skipped (you may not jump over it). Find the minimum total cost to reach the top (the stair after index N-1).
  - Key pointer: DP with dp[i] = A[i] + min(dp[i-1], dp[i-2]), where any landing on i from i-2 is forbidden when i-1 == B (that jump would skip the B-th stair); the answer is min(dp[N-1], dp[N-2]), dropping dp[N-2] when B == N-1.
  - **Example:** Input: A = [1, 3, 2, 4, 5], B = 2 → Output: `7` (path 0 → 2 → 3 → top costs 1 + 2 + 4 = 7; stair 2 is not skipped).
- **Q:** House Robber: maximum sum from non-adjacent houses in a row.
  - Key pointer: `dp[i] = max(dp[i-1], dp[i-2] + a[i])`, reducible to two variables.
  - **Example:** Input: `[2,7,9,3,1]` → Output: `12` (2 + 9 + 1)
- **Q:** Coin Change: fewest coins to make an amount (coins reusable), or -1.
  - Key pointer: `dp[a] = min(dp[a-c] + 1)` over coins, initialised to infinity; unbounded loop direction (low to high).
  - **Example:** Input: coins `[1,2,5]`, amount `11` → Output: `3`; Input: coins `[2]`, amount `3` → Output: `-1`
- **Q:** Coin Change II: number of distinct combinations that make an amount.
  - Key pointer: loop coins in the OUTER loop and amounts inside, so each combination is counted once, not once per ordering.
  - **Example:** Input: amount `5`, coins `[1,2,5]` → Output: `4`
- **Q:** Partition Equal Subset Sum: can an array be split into two subsets with equal sums?
  - Key pointer: total must be even; then it is a 0/1 subset-sum for `total/2` with a boolean 1D array iterated high to low.
  - **Example:** Input: `[1,5,11,5]` → Output: `true`; Input: `[1,2,3,5]` → Output: `false`
- **Q:** Longest common substring (contiguous) of two strings.
  - Key pointer: `dp[i][j] = dp[i-1][j-1] + 1` when characters match, else 0; the answer is the table's maximum, not the last cell (that is the difference from LCS).
  - **Example:** Input: `"abcdxyz"`, `"xyzabcd"` → Output: `4` (`"abcd"`)
- **Q:** Maximum subarray sum (Kadane's algorithm).
  - Key pointer: `cur = max(a[i], cur + a[i])`, `best = max(best, cur)`; for all-negative input the answer is the largest element.
  - **Example:** Input: `[-2,1,-3,4,-1,2,1,-5,4]` → Output: `6`
- **Q:** Word Break: can a string be segmented into dictionary words?
  - Key pointer: `dp[i]` is true if some `j<i` has `dp[j]` and `s[j..i)` is in the set; put the dictionary in a HashSet.
  - **Example:** Input: `"leetcode"`, `["leet","code"]` → Output: `true`; Input: `"catsandog"`, `["cats","dog","sand","and","cat"]` → Output: `false`
- **Q:** Decode Ways: count the ways a digit string maps to letters (`1→A` … `26→Z`).
  - Key pointer: `dp[i]` adds `dp[i-1]` if the single digit is not `0` and adds `dp[i-2]` if the two-digit number is 10 to 26.
  - **Example:** Input: `"226"` → Output: `3`; Input: `"06"` → Output: `0`
- **Q:** Triangle: minimum path sum from top to bottom, moving to adjacent numbers on the row below.
  - Key pointer: work bottom-up with a single array of the last row's size, so no extra space beyond O(rows).
  - **Example:** Input: `[[2],[3,4],[6,5,7],[4,1,8,3]]` → Output: `11` (2+3+5+1)
- **Q:** Maximum product subarray.
  - Key pointer: track both the running max and running min, because a negative number swaps them.
  - **Example:** Input: `[2,3,-2,4]` → Output: `6`; Input: `[-2,0,-1]` → Output: `0`
- **Q:** Best time to buy and sell stock with a one-day cooldown after selling.
  - Key pointer: three states per day (hold, sold, rest) with transitions between them, O(n) and O(1) space.
  - **Example:** Input: prices `[1,2,3,0,2]` → Output: `3` (buy 1, sell 2, cooldown, buy 0, sell 2)
- **Q:** Maximal Square: area of the largest square of 1s in a binary matrix.
  - Key pointer: `dp[i][j] = 1 + min(top, left, top-left)` when the cell is 1; the answer is the largest side squared.
  - **Example:** Input: `[[1,0,1,0,0],[1,0,1,1,1],[1,1,1,1,1],[1,0,0,1,0]]` → Output: `4`
- **Q:** Target Sum: count the ways to put `+` or `-` before each number to reach a target.
  - Key pointer: reduce to subset-sum count: find subsets summing to `(total + target) / 2` (return 0 if that is negative or not an integer).
  - **Example:** Input: `[1,1,1,1,1]`, target `3` → Output: `5`

## 19. Backtracking

**Reference:**
- Template: choose → recurse → un-choose (backtrack). Always undo the mutation to shared state (list/visited-array) before trying the next option.
- For "avoid duplicate results" with duplicate input values: sort first, then skip a value if it equals the previous value *at the same recursion depth/level*.
- N-Queens style constraint tracking: use boolean arrays/sets for used columns and both diagonals (`row+col` for one diagonal direction, `row-col` for the other) instead of re-scanning the board each placement.
- Backtracking is exponential by nature — look for pruning (early termination when a partial solution can't possibly succeed) to keep it practical.

- **Q:** Return all subsets (power set) of a distinct-integer array, lexicographically ordered.
  - **Example:** Input: `[1,2,3]` → Output: `[[],[1],[1,2],[1,2,3],[1,3],[2],[2,3],[3]]`
- **Q:** Return all subsets of an array that *may* contain duplicates, without duplicate subsets.
  - Key pointer: sort first, skip a repeated value at the same recursion depth.
  - **Example:** Input: `[1,2,2]` → Output: `[[],[1],[1,2],[1,2,2],[2],[2,2]]`
- **Q:** N-Queens — return all distinct placements of N queens with no two attacking.
  - Key pointer: track used columns and both diagonals (row+col, row−col) as boolean arrays.
  - **Example:** Input: `N=4` → Output: 2 solutions, including `[".Q..","...Q","Q...","..Q."]`
- **Q:** Letter Combinations of a Phone Number (digit string 2-9 → letters, old keypad style).
  - **Example:** Input: `"23"` → Output: `["ad","ae","af","bd","be","bf","cd","ce","cf"]`
- **Q:** Print all paths from top-left to bottom-right of an A×B board, moving only down/right.
  - **Example:** Input: `A=2, B=2` → Output: `["DR","RD"]`

- **Q:** Generate all permutations of an array of distinct integers.
  - Key pointer: choose → recurse → un-choose with a `used[]` array (or swap-based in place).
  - **Example:** Input: `[1,2,3]` → Output: `[1,2,3],[1,3,2],[2,1,3],[2,3,1],[3,1,2],[3,2,1]`
- **Q:** Generate all unique permutations when the array has duplicates.
  - Key pointer: sort first; skip `nums[i]` if it equals `nums[i-1]` and `nums[i-1]` is not currently used.
  - **Example:** Input: `[1,1,2]` → Output: `[1,1,2],[1,2,1],[2,1,1]`
- **Q:** Combination Sum: find all unique combinations of candidates that sum to a target; each candidate can be reused.
  - Key pointer: recurse with a start index (pass the same index to allow reuse) so permutations of the same set are not repeated; prune when the remainder goes negative.
  - **Example:** Input: candidates `[2,3,6,7]`, target `7` → Output: `[2,2,3],[7]`
- **Q:** Combination Sum II: each candidate used at most once, input may contain duplicates, no duplicate combinations.
  - Key pointer: sort, recurse with `i+1`, and skip a value equal to the previous one at the same depth.
  - **Example:** Input: `[10,1,2,7,6,1,5]`, target `8` → Output: `[1,1,6],[1,2,5],[1,7],[2,6]`
- **Q:** Generate all valid combinations of N pairs of parentheses.
  - Key pointer: add `(` while `open < n`, add `)` while `close < open`; the count is the Catalan number.
  - **Example:** Input: `n = 3` → Output: `((())), (()()), (())(), ()(()), ()()()`
- **Q:** Palindrome Partitioning: return all ways to split a string so every part is a palindrome.
  - Key pointer: at each index try every prefix that is a palindrome, recurse on the rest; precompute a palindrome table to avoid re-checking.
  - **Example:** Input: `"aab"` → Output: `[["a","a","b"],["aa","b"]]`
- **Q:** Word Search: does a word exist in a grid by moving to adjacent cells without reusing a cell?
  - Key pointer: DFS from every cell, mark the cell visited before recursing and restore it afterwards.
  - **Example:** Input: board `[[A,B,C,E],[S,F,C,S],[A,D,E,E]]`, word `"ABCCED"` → Output: `true`; word `"ABCB"` → Output: `false`
- **Q:** Sudoku Solver: fill the empty cells so every row, column and 3×3 box contains 1–9 once.
  - Key pointer: track used digits per row, column and box with bitmasks and pick the empty cell with the fewest candidates first to prune hard.
  - **Example:** Input: a 9×9 board with `.` for empty cells → Output: the same board fully filled (a valid puzzle has exactly one solution)
- **Q:** Return all combinations of `k` numbers chosen from `1..n`.
  - Key pointer: recurse with a start index, stop when the partial list has size `k`, and prune when too few numbers remain to fill it.
  - **Example:** Input: `n = 4`, `k = 2` → Output: `[1,2],[1,3],[1,4],[2,3],[2,4],[3,4]`
- **Q:** Restore IP Addresses: return all valid IPv4 addresses that can be made by inserting dots into a digit string.
  - Key pointer: choose 1–3 digits per segment, reject leading zeros and values above 255, and stop after 4 segments with the string fully used.
  - **Example:** Input: `"25525511135"` → Output: `["255.255.11.135","255.255.111.35"]`
---

## 20. Graphs

**Reference:**
- Representations: adjacency list (`List<List<Integer>>` or `Map<Integer,List<Integer>>`) — preferred for sparse graphs; adjacency matrix for dense/small graphs.
- BFS = shortest path in an unweighted graph (queue-based, level by level); DFS = exploring as deep as possible first (recursion or explicit stack) — used for connectivity, cycle detection, topological sort.
- Cycle detection: directed graph → Kahn's algorithm (if topological sort can't include all nodes, there's a cycle) or DFS with a recursion-stack marker; undirected graph → Union-Find (a union between two already-connected nodes means a cycle) or DFS tracking parent.
- Dijkstra's algorithm: shortest path with non-negative weights, using a min-heap (`PriorityQueue<int[]>`) keyed by current distance — O((V+E) log V).
- Multi-source BFS: seed the queue with ALL starting nodes at once (e.g. all rotten oranges, all 1-cells) instead of running BFS once per source.
- Always track a `visited` set/array to avoid infinite loops in cyclic graphs.

- **Q:** Determine if a path exists from node 1 to node A in a directed graph (BFS/DFS reachability).
  - **Example:** Input: `edges 1→2, 2→3, 3→4; A=4` → Output: `true`
- **Q:** Deep-clone an undirected graph.
  - Key pointer: hashmap original→clone to handle cycles.
  - **Example:** Input: `1:[2,3], 2:[1], 3:[1]` → Output: a new graph (new node objects) with the same structure `1:[2,3], 2:[1], 3:[1]`
- **Q:** Detect a cycle in a directed graph (Kahn's algorithm / topological sort — unprocessed nodes imply a cycle).
  - **Example:** Input: `edges 1→2, 2→3, 3→1` → Output: `true`
- **Q:** Detect a cycle in an undirected graph (Union-Find with union-by-rank + path compression).
  - **Example:** Input: `edges (1,2), (2,3), (3,1)` → Output: `true` (union(3,1) finds 1 and 3 already connected)
- **Q:** Course Schedule — can all courses be finished given prerequisites? (cycle check via topological sort)
  - **Example:** Input: `numCourses=2, prerequisites=[[1,0]]` → Output: `true` (take 0, then 1)
- **Q:** Rotting Oranges — minimum minutes until no fresh orange remains (-1 if impossible).
  - Key pointer: multi-source BFS from all rotten oranges simultaneously.
  - **Example:** Input: `[[2,1,1],[1,1,0],[0,1,1]]` → Output: `4`
- **Q:** Number of Islands — count connected land regions in a binary grid (4-directional).
  - **Example:** Input: `[[1,1,0],[0,0,1],[1,0,0]]` → Output: `3` ({(0,0),(0,1)}, {(1,2)}, {(2,0)})
- **Q:** Same, with 8-directional (diagonal) connectivity — how does the count change?
  - Key pointer: diagonal cells merge islands, typically reducing the count.
  - **Example:** Input: `[[1,1,0],[0,0,1],[1,0,0]]` → Output: `2` ((1,2) joins (0,1) diagonally, so the count drops from 3 to 2)
- **Q:** Navigate a grid avoiding circular obstacles via 8-directional moves — reachability check.
  - **Example:** Input: `start (0,0), target (4,4), obstacle circle center (2,2) radius 1` → Output: `true` (path (0,0)→(0,1)→(0,2)→(0,3)→(1,4)→(2,4)→(3,4)→(4,4) avoids the circle)
- **Q:** Count connected 'X' shapes in a character matrix (non-diagonal) — same pattern as Number of Islands.
  - **Example:** Input: `X.X / .X. / X.X` → Output: `5` (no two X's are orthogonally adjacent)
- **Q:** Lexicographically smallest topological ordering of a DAG (empty array if a cycle exists).
  - Key pointer: Kahn's algorithm with a min-heap instead of a plain queue.
  - **Example:** Input: `n=4, edges 4→1, 3→2` → Output: `[3,2,4,1]`
- **Q:** Dijkstra's shortest path from a source to all other nodes in a weighted undirected graph (-1 if unreachable).
  - **Example:** Input: `n=4, source=1, edges (1,2,4),(1,3,1),(3,2,2),(2,4,1)` → Output: `[0,3,1,4]`
- **Q:** Minimum empty cells traveled by a ball that rolls until hitting a wall, from start to a stoppable destination.
  - Key pointer: BFS where each "move" rolls multiple cells in one direction until blocked.
  - **Example:** Input: `3×3 empty grid, start (0,0), destination (0,2)` → Output: `2`
- **Q:** Minimum knight moves on an A×B chessboard from source to destination (-1 if impossible).
  - Key pointer: BFS over the 8 knight-move offsets.
  - **Example:** Input: `8×8 board, source (0,0), destination (7,7)` → Output: `6`
- **Q:** For each cell in a binary matrix, find Manhattan distance to the nearest 1-cell.
  - Key pointer: multi-source BFS from all 1-cells.
  - **Example:** Input: `[[0,0,0],[0,1,0],[1,0,0]]` → Output: `[[2,1,2],[1,0,1],[0,1,2]]`
- **Q:** N towns connected in a unique tree-path structure; for query (B,C) determine if C is reachable from B without repeating an edge.
  - **Example:** Input: `N=3, edges 1-2, 2-3; query B=1, C=3` → Output: `YES` (the unique path 1-2-3 repeats no edge)

- **Q:** Word Ladder: shortest transformation length from `begin` to `end` changing one letter at a time, each word in the list.
  - Key pointer: BFS over words, treating two words as neighbours when they differ by one letter; wildcard buckets (`h*t`) avoid the O(n²) comparison.
  - **Example:** Input: begin `"hit"`, end `"cog"`, list `["hot","dot","dog","lot","log","cog"]` → Output: `5`
- **Q:** Is a graph bipartite?
  - Key pointer: BFS/DFS two-colouring; an edge between two same-coloured nodes means no. Handle every connected component.
  - **Example:** Input: `[[1,3],[0,2],[1,3],[0,2]]` → Output: `true`; Input: `[[1,2,3],[0,2],[0,1,3],[0,2]]` → Output: `false`
- **Q:** Number of Provinces from an adjacency matrix of connected cities.
  - Key pointer: count connected components with DFS or Union-Find.
  - **Example:** Input: `[[1,1,0],[1,1,0],[0,0,1]]` → Output: `2`
- **Q:** Redundant Connection: find the edge that, when removed, turns a graph into a tree.
  - Key pointer: Union-Find; the first edge whose endpoints are already connected is the cycle-closing edge.
  - **Example:** Input: `[[1,2],[1,3],[2,3]]` → Output: `[2,3]`
- **Q:** Network Delay Time: time for a signal from node K to reach all nodes in a weighted directed graph, or -1.
  - Key pointer: Dijkstra from K with a min-heap; the answer is the largest shortest distance, or -1 if any node is unreached.
  - **Example:** Input: times `[[2,1,1],[2,3,1],[3,4,1]]`, `n = 4`, `k = 2` → Output: `2`
- **Q:** Cheapest Flights Within K Stops.
  - Key pointer: Bellman-Ford limited to K+1 rounds (copy the distance array each round), or BFS/Dijkstra with a stop-count state.
  - **Example:** Input: `n=4`, flights `[[0,1,100],[1,2,100],[2,0,100],[1,3,600],[2,3,200]]`, src `0`, dst `3`, K `1` → Output: `700`
- **Q:** Minimum cost to connect all points on a plane (Manhattan distance), i.e. a Minimum Spanning Tree.
  - Key pointer: Kruskal with Union-Find on sorted edges, or Prim with a heap; Prim without a heap is O(V²), which suits dense graphs.
  - **Example:** Input: `[[0,0],[2,2],[3,10],[5,2],[7,0]]` → Output: `20`
- **Q:** Alien Dictionary: derive a letter order from a list of words sorted in an unknown alphabet.
  - Key pointer: compare adjacent words to find the first differing letters, build a directed graph, topologically sort it; a cycle, or a longer word before its own prefix, means invalid.
  - **Example:** Input: `["wrt","wrf","er","ett","rftt"]` → Output: `"wertf"`
- **Q:** Surrounded Regions: capture every `O` region that is not connected to the border.
  - Key pointer: start DFS/BFS from border `O`s and mark them safe, then flip every unmarked `O` to `X`.
  - **Example:** Input: `[[X,X,X,X],[X,O,O,X],[X,X,O,X],[X,O,X,X]]` → Output: `[[X,X,X,X],[X,X,X,X],[X,X,X,X],[X,O,X,X]]`
- **Q:** Shortest path in a binary matrix from top-left to bottom-right through 0-cells, with 8-directional moves.
  - Key pointer: BFS from the start; the first time the target is dequeued gives the length (counted in cells), or -1 if none.
  - **Example:** Input: `[[0,0,0],[1,1,0],[1,1,0]]` → Output: `4`
- **Q:** Accounts Merge: merge accounts that share at least one email.
  - Key pointer: Union-Find on emails (or DFS on an email graph), then group emails by root, sort and prefix with the name.
  - **Example:** Input: `[[John,a@x.com,b@x.com],[John,b@x.com,c@x.com],[Mary,m@x.com]]` → Output: `[[John,a@x.com,b@x.com,c@x.com],[Mary,m@x.com]]`
- **Q:** Critical connections (bridges) in a network.
  - Key pointer: Tarjan's low-link DFS: an edge `u→v` is a bridge when `low[v] > disc[u]`; O(V+E).
  - **Example:** Input: `n=4`, connections `[[0,1],[1,2],[2,0],[1,3]]` → Output: `[[1,3]]`
- **Q:** All paths from node 0 to node n-1 in a directed acyclic graph.
  - Key pointer: DFS with a path list (backtracking); no visited set is needed because the graph is acyclic.
  - **Example:** Input: `[[1,2],[3],[3],[]]` → Output: `[[0,1,3],[0,2,3]]`
---

## 21. Combinatorics / Math (Advanced)

**Reference:**
- nCr formula: `n! / (r! * (n-r)!)`. Pascal's triangle DP (`C[n][r] = C[n-1][r-1] + C[n-1][r]`) avoids factorials and works for any modulus.
- nCr mod p (p prime): precompute factorials and modular inverse factorials via Fermat's Little Theorem, then `nCr = fact[n] * invFact[r] * invFact[n-r] mod p`.
- Smallest Prime Factor (SPF) sieve: precompute once, then factorize any number up to max value in O(log value) — used for fast divisor-count/prime-factor problems.
- Number of divisors of n (given prime factorization `p1^e1 * p2^e2 * ...`): `(e1+1)*(e2+1)*...`.
- Excel-column-style base conversions are base-26 WITHOUT a zero digit — subtract 1 before each mod/divide step.

- **Q:** Compute nCr % m via Pascal's triangle/DP when m may not be prime.
  - **Example:** Input: `n=5, r=2, m=4` → Output: `2` (C(5,2)=10, 10 mod 4 = 2)
- **Q:** Compute nCr % p (p prime, p>n) via Fermat's Little Theorem-based modular inverses.
  - **Example:** Input: `n=5, r=2, p=7` → Output: `3` (10 mod 7 = 3)
- **Q:** Given a string with no repeated characters, find its lexicographic rank among all permutations.
  - Key pointer: for each position, count unvisited smaller characters × (remaining length)!.
  - **Example:** Input: `"bac"` → Output: `3` (1-indexed among abc, acb, bac, ...)
- **Q:** Same, but with possibly repeated characters — divide by factorial of repeated-character counts.
  - **Example:** Input: `"aba"` → Output: `2` (distinct permutations: aab, aba, baa)
- **Q:** Convert a positive integer to its Excel column title (1→"A", 27→"AA", 28→"AB").
  - Key pointer: not plain base-26 — subtract 1 before each `%26` step (no "zero" digit in this system).
  - **Example:** Input: `28` → Output: `"AB"`
- **Q:** Convert an Excel column title back to its column number.
  - **Example:** Input: `"AB"` → Output: `28`
- **Q:** Count the number of ways a positive integer A can be written as a sum of consecutive positive integers.
  - Key pointer: equals the number of odd divisors of A.
  - **Example:** Input: `A=15` → Output: `4` (15; 7+8; 4+5+6; 1+2+3+4+5)
- **Q:** Given two axis-aligned rectangles (8 integers), determine if they overlap, and separately compute their overlap area.
  - Key pointer: overlap width = `max(0, min(C,G)-max(A,E))`, similarly for height; multiply.
  - **Example:** Input: `rect1 (0,0)-(4,4), rect2 (2,2)-(6,6)` → Output: `overlap=yes, area=4`
- **Q:** Factorial-based prime-factor-signature grouping: count non-empty subsequences of B[i]=A[i]! sharing the same set of distinct prime factors, mod 1e9+7.
  - Key pointer: group by distinct-prime-factor "signature"; for group size k, add `2^k - 1`.
  - **Example:** Input: `A=[2,3,4]` → Output: `4` (B=[2,6,24]; signature {2} has 1 element → 1; signature {2,3} has 2 elements → 3)
- **Q:** Given an array, return an array of each element's divisor count.
  - Key pointer: sieve the smallest prime factor (SPF) up to max(A), then factorize quickly; apply `∏(exponent+1)`.
  - **Example:** Input: `A=[6,8,7]` → Output: `[4,4,2]`
- **Q:** Given array A and integer B, count pairs whose sum is divisible by B, mod 1e9+7.
  - Key pointer: group by `A[i]%B`, pair remainder r with `(B-r)%B`.
  - **Example:** Input: `A=[1,2,3,4,5], B=3` → Output: `4` ((1,2), (1,5), (2,4), (4,5))
- **Q:** Given an array, compute `sum(A[i] % A[j])` over all ordered pairs, mod 1e9+7.
  - **Example:** Input: `A=[3,5]` → Output: `5` (3%3=0, 3%5=3, 5%3=2, 5%5=0)

- **Q:** Return row R (0-indexed) of Pascal's triangle using O(R) extra space and no factorials.
  - Key pointer: build each entry from the previous one: `C(R, k+1) = C(R, k) × (R - k) / (k + 1)`; multiply before dividing and use `long`.
  - **Example:** Input: `R = 4` → Output: `[1, 4, 6, 4, 1]`; `R = 5` → Output: `[1, 5, 10, 10, 5, 1]`
- **Q:** Count the paths from the top-left to the bottom-right of an N×M grid moving only right or down, using a closed form in O(min(N, M)).
  - Key pointer: every path has `N-1` downs and `M-1` rights in some order, so the answer is `C(N+M-2, N-1)`; compute it iteratively to avoid overflow. (The obstacle version is a DP, see section 18.)
  - **Example:** Input: `N = 3`, `M = 7` → Output: `28`; `N = 3`, `M = 2` → Output: `3`
- **Q:** Count the valid parenthesis strings with N pairs, which is also the number of structurally distinct binary search trees with N nodes.
  - Key pointer: the Catalan number `C_N = C(2N, N) / (N + 1)`, or by recurrence `C_n = sum of C_i × C_(n-1-i)`.
  - **Example:** Input: `N = 3` → Output: `5`; `N = 4` → Output: `14`
- **Q:** Count the permutations of N items in which no item stays in its original position (derangements), mod 1e9+7.
  - Key pointer: `D(n) = (n - 1) × (D(n-1) + D(n-2))` with `D(0) = 1`, `D(1) = 0`.
  - **Example:** Input: `N = 4` → Output: `9`; `N = 5` → Output: `44`
- **Q:** Count the ways to write N as an ordered sum of K non-negative integers, and as an ordered sum of K positive integers.
  - Key pointer: stars and bars: non-negative is `C(N+K-1, K-1)`; for positive, subtract 1 from every part first, giving `C(N-1, K-1)`.
  - **Example:** Input: `N = 5`, `K = 3` → Output: `21` (non-negative) and `6` (positive)
- **Q:** Count the integers in `[1, N]` divisible by at least one of up to 4 given numbers, with N up to 10^18.
  - Key pointer: inclusion–exclusion over non-empty subsets with sign `(-1)^(size+1)` times `N / lcm(subset)`; stop extending a subset once its lcm exceeds N.
  - **Example:** Input: `N = 20`, `numbers = [2, 3]` → Output: `13` (10 + 6 - 3); `N = 100`, `numbers = [3, 5]` → Output: `47`
- **Q:** Compute Euler's totient φ(N), the number of integers in `[1, N]` coprime to N, in O(√N).
  - Key pointer: `φ(N) = N × ∏(1 - 1/p)` over the distinct primes p of N; compute it as `result -= result / p` to stay in integers.
  - **Example:** Input: `N = 12` → Output: `4` (1, 5, 7, 11); `N = 10` → Output: `4`; `N = 7` → Output: `6`
- **Q:** Count the distinct arrangements of a string that has repeated characters, mod 1e9+7.
  - Key pointer: `N! / (c1! × c2! × ...)` where ci are the character counts, using modular inverse factorials.
  - **Example:** Input: `"aabc"` → Output: `12`; `"aaa"` → Output: `1`
- **Q:** Given N and K, return the K-th permutation (1-indexed, lexicographic) of `1..N` without generating the others.
  - Key pointer: factorial number system: at each position the digit index is `(K-1) / (remaining-1)!`, then set `K = (K-1) % (remaining-1)! + 1`.
  - **Example:** Input: `N = 3`, `K = 3` → Output: `"213"`; `N = 4`, `K = 9` → Output: `"2314"`
- **Q:** Compute `C(n, r) mod p` for a small prime p (up to 10^6) when n and r can be as large as 10^18, far beyond p.
  - Key pointer: Lucas' theorem: write n and r in base p and multiply `C(n_i, r_i) mod p` over the digits, returning 0 if any `r_i > n_i`; precompute factorials mod p.
  - **Example:** Input: `n = 10`, `r = 3`, `p = 3` → Output: `0` (base-3 digits `101` and `010`); `n = 7`, `r = 2`, `p = 5` → Output: `1`
- **Q:** Count the ways to seat N distinct people around a round table when rotations count as the same arrangement, and when rotations and reflections both do (N ≥ 3).
  - Key pointer: `(N - 1)!` for rotations only; divide that by 2 when reflections are also identical.
  - **Example:** Input: `N = 4` → Output: `6` and `3`; `N = 5` → Output: `24` and `12`

---

## 22. Solution Templates

Patterns that solve many of the problems above. Learn the shape, then adapt it. The code assumes `java.util.*`, `java.util.function.*` and `java.util.stream.*`.

### Two pointers

**Use for:** sorted input, pairs or in-place filtering.

```java
// Sorted array: find two values that add up to target. O(n)
static int[] pairWithSum(int[] a, int target) {
    int lo = 0, hi = a.length - 1;
    while (lo < hi) {
        int sum = a[lo] + a[hi];
        if (sum == target) return new int[] {lo, hi};
        if (sum < target) lo++; else hi--;
    }
    return null;
}
```

### Sliding window, fixed size

**Use for:** "every subarray of length k".

```java
// Largest sum of k consecutive elements (1 <= k <= n). O(n)
static long maxWindowSum(int[] a, int k) {
    long window = 0, best = Long.MIN_VALUE;
    for (int i = 0; i < a.length; i++) {
        window += a[i];                        // add the new element
        if (i >= k) window -= a[i - k];        // drop the one that left
        if (i >= k - 1) best = Math.max(best, window);
    }
    return best;
}
```

### Sliding window, variable size

**Use for:** "longest or shortest substring that ...".

```java
// Longest substring with no repeated character. O(n)
static int longestUnique(String s) {
    Map<Character, Integer> count = new HashMap<>();
    int left = 0, best = 0;
    for (int right = 0; right < s.length(); right++) {
        char c = s.charAt(right);
        count.merge(c, 1, Integer::sum);                  // grow
        while (count.get(c) > 1) {                        // shrink until the window is valid
            count.merge(s.charAt(left++), -1, Integer::sum);
        }
        best = Math.max(best, right - left + 1);
    }
    return best;
}
```

### Prefix sum with a hash map

**Use for:** "count subarrays with sum k".

```java
// Number of subarrays whose sum is k; works with negative numbers. O(n)
static int countSubarrays(int[] a, long k) {
    Map<Long, Integer> seen = new HashMap<>();
    seen.put(0L, 1);                                  // the empty prefix
    long prefix = 0;
    int total = 0;
    for (int x : a) {
        prefix += x;
        total += seen.getOrDefault(prefix - k, 0);    // earlier prefixes that complete a sum of k
        seen.merge(prefix, 1, Integer::sum);
    }
    return total;
}
```

### Binary search: lower bound

**Use for:** first position of a value in sorted data.

```java
// First index with a[i] >= target, or a.length if none. O(log n)
static int lowerBound(int[] a, int target) {
    int lo = 0, hi = a.length;                 // search the half-open range [lo, hi)
    while (lo < hi) {
        int mid = lo + (hi - lo) / 2;
        if (a[mid] < target) lo = mid + 1; else hi = mid;
    }
    return lo;
}
```

### Binary search on the answer

**Use for:** "minimum capacity / speed / days such that ...".

```java
// Smallest value in [lo, hi] for which ok is true; ok must go false...false true...true
static long smallestTrue(long lo, long hi, LongPredicate ok) {
    while (lo < hi) {
        long mid = lo + (hi - lo) / 2;
        if (ok.test(mid)) hi = mid; else lo = mid + 1;
    }
    return lo;
}

// Example: smallest ship capacity that moves all packages within the given days
static long shipCapacity(int[] w, int days) {
    long max = Arrays.stream(w).max().getAsInt(), sum = Arrays.stream(w).asLongStream().sum();
    return smallestTrue(max, sum, cap -> {
        long used = 1, load = 0;
        for (int x : w) {
            if (load + x > cap) { used++; load = 0; }
            load += x;
        }
        return used <= days;
    });
}
```

### Monotonic stack

**Use for:** "next greater or smaller element", histogram areas.

```java
// Next greater element to the right (-1 if none). Each index is pushed and popped once: O(n)
static int[] nextGreater(int[] a) {
    int[] result = new int[a.length];
    Arrays.fill(result, -1);
    Deque<Integer> stack = new ArrayDeque<>();          // indices still waiting for an answer
    for (int i = 0; i < a.length; i++) {
        while (!stack.isEmpty() && a[stack.peek()] < a[i]) result[stack.pop()] = a[i];
        stack.push(i);
    }
    return result;
}
```

### Heap for top K

**Use for:** "k largest, smallest or most frequent".

```java
// K largest values: keep a min-heap of size k. O(n log k)
static int[] kLargest(int[] a, int k) {
    PriorityQueue<Integer> heap = new PriorityQueue<>();
    for (int x : a) {
        heap.offer(x);
        if (heap.size() > k) heap.poll();        // drop the smallest
    }
    return heap.stream().mapToInt(Integer::intValue).sorted().toArray();
}
```

### Linked list: reverse and middle

**Use for:** most linked-list questions.

```java
class ListNode { int val; ListNode next; ListNode(int v) { val = v; } }

static ListNode reverse(ListNode head) {
    ListNode prev = null;
    while (head != null) {
        ListNode next = head.next;
        head.next = prev;
        prev = head;
        head = next;
    }
    return prev;
}

static ListNode middle(ListNode head) {          // slow and fast pointers
    ListNode slow = head, fast = head;
    while (fast != null && fast.next != null) {
        slow = slow.next;
        fast = fast.next.next;
    }
    return slow;                                 // the second middle when the length is even
}
```

### Tree DFS and BFS

**Use for:** height and path questions (DFS), level questions (BFS).

```java
class TreeNode { int val; TreeNode left, right; TreeNode(int v) { val = v; } }

static int height(TreeNode n) {                  // DFS: answer the children first
    return n == null ? 0 : 1 + Math.max(height(n.left), height(n.right));
}

static List<List<Integer>> levels(TreeNode root) {       // BFS: one level per outer loop
    List<List<Integer>> result = new ArrayList<>();
    Deque<TreeNode> queue = new ArrayDeque<>();
    if (root != null) queue.add(root);
    while (!queue.isEmpty()) {
        List<Integer> level = new ArrayList<>();
        for (int i = queue.size(); i > 0; i--) {
            TreeNode n = queue.poll();
            level.add(n.val);
            if (n.left != null) queue.add(n.left);
            if (n.right != null) queue.add(n.right);
        }
        result.add(level);
    }
    return result;
}
```

### Grid BFS

**Use for:** fewest steps when every move costs the same.

```java
// Fewest steps from top-left to bottom-right through 0 cells, 4 directions; -1 if blocked
static int shortestPath(int[][] grid) {
    int rows = grid.length, cols = grid[0].length;
    if (grid[0][0] != 0) return -1;
    boolean[][] seen = new boolean[rows][cols];
    Deque<int[]> queue = new ArrayDeque<>();
    queue.add(new int[] {0, 0});
    seen[0][0] = true;
    int[][] moves = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
    for (int steps = 0; !queue.isEmpty(); steps++) {
        for (int i = queue.size(); i > 0; i--) {
            int[] cell = queue.poll();
            if (cell[0] == rows - 1 && cell[1] == cols - 1) return steps;
            for (int[] m : moves) {
                int r = cell[0] + m[0], c = cell[1] + m[1];
                if (r >= 0 && r < rows && c >= 0 && c < cols && !seen[r][c] && grid[r][c] == 0) {
                    seen[r][c] = true;              // mark when adding, not when removing
                    queue.add(new int[] {r, c});
                }
            }
        }
    }
    return -1;
}
```

### Topological sort

**Use for:** prerequisites, build order, cycle detection in a directed graph.

```java
// Order for a directed graph (Kahn). A result shorter than n means there is a cycle
static List<Integer> topologicalOrder(int n, int[][] edges) {       // edge {a, b}: a before b
    List<List<Integer>> next = new ArrayList<>();
    for (int i = 0; i < n; i++) next.add(new ArrayList<>());
    int[] indegree = new int[n];
    for (int[] e : edges) { next.get(e[0]).add(e[1]); indegree[e[1]]++; }

    Deque<Integer> ready = new ArrayDeque<>();
    for (int i = 0; i < n; i++) if (indegree[i] == 0) ready.add(i);

    List<Integer> order = new ArrayList<>();
    while (!ready.isEmpty()) {
        int node = ready.poll();
        order.add(node);
        for (int m : next.get(node)) if (--indegree[m] == 0) ready.add(m);
    }
    return order;
}
```

### Dijkstra

**Use for:** shortest path with non-negative weights.

```java
// Shortest distances with non-negative weights. O((V + E) log V)
static long[] dijkstra(List<List<int[]>> graph, int source) {     // graph.get(u) holds {v, weight}
    long[] dist = new long[graph.size()];
    Arrays.fill(dist, Long.MAX_VALUE);                            // MAX_VALUE means unreachable
    dist[source] = 0;
    PriorityQueue<long[]> heap = new PriorityQueue<>((a, b) -> Long.compare(a[0], b[0]));
    heap.add(new long[] {0, source});
    while (!heap.isEmpty()) {
        long[] top = heap.poll();
        int u = (int) top[1];
        if (top[0] > dist[u]) continue;                           // stale entry
        for (int[] edge : graph.get(u)) {
            long candidate = dist[u] + edge[1];
            if (candidate < dist[edge[0]]) {
                dist[edge[0]] = candidate;
                heap.add(new long[] {candidate, edge[0]});
            }
        }
    }
    return dist;
}
```

### Union-Find

**Use for:** connectivity, cycle detection in an undirected graph, Kruskal.

```java
class UnionFind {                          // near O(1) per operation
    private final int[] parent, size;
    int groups;

    UnionFind(int n) {
        parent = IntStream.range(0, n).toArray();
        size = new int[n];
        Arrays.fill(size, 1);
        groups = n;
    }

    int find(int x) {
        while (parent[x] != x) { parent[x] = parent[parent[x]]; x = parent[x]; }   // path halving
        return x;
    }

    boolean union(int a, int b) {                 // false if already connected (a cycle edge)
        int x = find(a), y = find(b);
        if (x == y) return false;
        if (size[x] < size[y]) { int t = x; x = y; y = t; }
        parent[y] = x;
        size[x] += size[y];
        groups--;
        return true;
    }
}
```

### Backtracking

**Use for:** generate all subsets, permutations or combinations.

```java
// All unique subsets, input may contain duplicates. Choose, recurse, un-choose
static List<List<Integer>> subsets(int[] input) {
    int[] a = input.clone();
    Arrays.sort(a);
    List<List<Integer>> result = new ArrayList<>();
    backtrack(a, 0, new ArrayList<>(), result);
    return result;
}

private static void backtrack(int[] a, int start, List<Integer> path, List<List<Integer>> result) {
    result.add(new ArrayList<>(path));                 // store a copy
    for (int i = start; i < a.length; i++) {
        if (i > start && a[i] == a[i - 1]) continue;   // same value at the same depth
        path.add(a[i]);
        backtrack(a, i + 1, path, result);
        path.remove(path.size() - 1);
    }
}
```

### Dynamic programming

**Use for:** overlapping subproblems: "count ways", "best value".

```java
// 1D: fewest coins (each coin reusable), -1 if impossible
static int coinChange(int[] coins, int amount) {
    int[] dp = new int[amount + 1];
    Arrays.fill(dp, amount + 1);                       // stands for "infinity"
    dp[0] = 0;
    for (int a = 1; a <= amount; a++)
        for (int c : coins)
            if (c <= a) dp[a] = Math.min(dp[a], dp[a - c] + 1);
    return dp[amount] > amount ? -1 : dp[amount];
}

// 0/1 knapsack: loop capacity downwards so each item is used at most once
static int knapsack(int[] weight, int[] value, int capacity) {
    int[] dp = new int[capacity + 1];
    for (int i = 0; i < weight.length; i++)
        for (int c = capacity; c >= weight[i]; c--)
            dp[c] = Math.max(dp[c], dp[c - weight[i]] + value[i]);
    return dp[capacity];
}

// 2D: longest common subsequence
static int lcs(String a, String b) {
    int[][] dp = new int[a.length() + 1][b.length() + 1];
    for (int i = 1; i <= a.length(); i++)
        for (int j = 1; j <= b.length(); j++)
            dp[i][j] = a.charAt(i - 1) == b.charAt(j - 1)
                    ? dp[i - 1][j - 1] + 1
                    : Math.max(dp[i - 1][j], dp[i][j - 1]);
    return dp[a.length()][b.length()];
}
```
