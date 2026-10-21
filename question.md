# Java / DSA Practice Question Bank

> Compiled from 830 screenshots in this folder (Scaler Academy coding-practice platform — "Introduction to Programming", "Intermediate DSA in Java", and "Backend LLD" tracks, plus a few practice tests). Screenshots were mostly progressive/duplicate frames of the same problem page; they've been deduplicated into one practice question per unique concept, grouped by topic. "Key pointer" notes are added only where there's a non-obvious trick, formula, or gotcha worth remembering. Sections 22–28 (OOP, Collections, Concurrency, JVM Memory Model, Exception Handling, Design Patterns, Spring Boot & Microservices) additionally draw on `Recap.docx`, a standalone Java/Spring reference guide. Section 29 collects brain teasers and classic puzzles.
>
> **Coverage note:** a later full re-scan of all 830 screenshots (9 of 10 batches completed) added ~100 questions that the first pass had missed, concentrated in 2D matrix problems, OOP class-design exercises, and concurrency MCQs. The first ~83 screenshots chronologically (batch 00, the earliest "Introduction to Programming" material) were not re-scanned, so that range may still hold a few uncaptured problems.

---

## 1. Basics — I/O, Loops, Digit Manipulation

**Reference:**
- Scanner I/O: `Scanner sc = new Scanner(System.in); int n = sc.nextInt(); String s = sc.next();`
- Extract last digit: `n % 10`; strip last digit: `n /= 10`; build reversed number: `rev = rev*10 + digit`.
- Digit count: `(int)(Math.log10(n)) + 1` (careful for n=0) or loop-divide.
- `static` fields/methods belong to the class, shared across all instances — unlike instance fields.
- Casting `(int)` on a double truncates toward zero (doesn't floor).
- Primitive types (8): `byte` (1 B, -128 to 127, default `0`, wrapper `Byte`); `short` (2 B, -32,768 to 32,767, default `0`, `Short`); `int` (4 B, -2³¹ to 2³¹-1 ≈ ±2.1 billion, default `0`, `Integer`); `long` (8 B, -2⁶³ to 2⁶³-1, default `0L`, `Long`); `float` (4 B, ~±3.4×10³⁸, ~7 decimal digits, default `0.0f`, `Float`); `double` (8 B, ~±1.8×10³⁰⁸, ~15 decimal digits, default `0.0`, `Double`); `char` (2 B, 0 to 65,535, Unicode UTF-16, default `'\u0000'`, `Character`); `boolean` (1 B per the reference, only `true` or `false`, default `false`, `Boolean`).
- Literal rules: integer literals default to `int` (`3_000_000_000` alone is a compile error); add `L` for `long` (`1_000_000_000L`); decimal literals default to `double` (`float f = 19.99;` does not compile, use `19.99f`); underscores in numeric literals are allowed since Java 7 for readability.
- Default values apply only to fields (instance and static): `int`/`long`/`double` fields start at `0`/`0L`/`0.0`, `boolean` fields at `false`, `char` at `'\u0000'`. Local variables get no default and must be assigned before use, or the compiler rejects the code.
- Reference types (`String`, arrays, `List<String>`, wrapper classes) store a reference (memory address) to an object on the Heap; their default is `null`. Calling a method on a `null` reference throws `NullPointerException`. `String` literals are interned in the String Pool; `int[] nums = {1, 2, 3}` is an array on the Heap.
- Wrapper classes (`Byte`, `Short`, `Integer`, `Long`, `Float`, `Double`, `Character`, `Boolean`) are reference types, so they can hold `null`, while primitives cannot. Unboxing a `null` wrapper (`int y = nullInteger;`) throws `NullPointerException`.
- Widening (implicit, no cast): `byte` → `short` → `int` → `long` → `float` → `double`; `char` widens to `int` and up. Widening never fails to compile, but `int`/`long` → `float` and `long` → `double` can lose precision (e.g. `float f = 123456789;` gives `1.23456792E8`), so the reference's "no data loss" holds only for the integer-to-integer and `float`-to-`double` steps.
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
- **Q:** Given an array of N integers, print the maximum and minimum elements.
  - **Example:** Input: `N = 5, A = [3, -1, 8, 0, 8]` → Output: `max = 8, min = -1`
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
- **Q:** How many times must you divide N by 2 to reach 1?
  - **Example:** Input: `N = 8` → Output: `3`
  - Key pointer: ceil(log2(N)).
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

- **Q:** Complexity of a loop incrementing `i+=2` from 1 to n? → O(n) (constant step size doesn't change the class).
  - **Example:** Input: `n = 10` → Output: `5 iterations (i = 1, 3, 5, 7, 9)`
- **Q:** Complexity of two sequential (non-nested) loops, O(N) and O(M)? → O(N+M), sequential loops add, not multiply.
  - **Example:** Input: `N = 3, M = 4` → Output: `7 steps (3 + 4)`
- **Q:** Complexity of a loop bounded by a fixed constant (e.g. 100), independent of n? → O(1).
  - **Example:** Input: `n = 1000` → Output: `100 iterations (independent of n)`
- **Q:** Complexity of a nested loop with inner bound depending linearly on outer index (triangular pattern)? → O(n²).
  - **Example:** Input: `n = 3` → Output: `6 inner iterations (1 + 2 + 3)`
- **Q:** Complexity of nested loop where outer multiplies `i*=2` up to n, inner runs n times? → O(n log n).
  - **Example:** Input: `n = 8` → Output: `32 total steps (4 outer × 8 inner)`
- **Q:** Complexity of nested loop where outer doubles `i` up to a *constant* bound, inner runs n times? → O(n), since the outer loop is O(1) regardless of n.
  - **Example:** Input: `n = 8` → Output: `40 total steps (5 outer × 8 inner)`
- **Q:** Complexity of a while loop halving a variable each iteration until 0? → O(log n).
  - **Example:** Input: `n = 16` → Output: `5 iterations (16, 8, 4, 2, 1)`
- **Q:** Complexity of a for-loop whose counter multiplies by 2 each iteration (termination condition)? → O(log n) — common trap of assuming O(n).
  - **Example:** Input: `n = 16` → Output: `4 iterations (i = 1, 2, 4, 8)`
- **Q:** What complexity class is O((3/2)^n)? → exponential (any base >1 raised to n is exponential).
  - **Example:** Input: `n = 10` → Output: `(3/2)^10 ≈ 57.7`
- **Q:** Complexity of a loop running while `i*i*i <= n`? → O(n^(1/3)) — cube-root analog of the sqrt pattern.
  - **Example:** Input: `n = 27` → Output: `3 iterations (i = 1, 2, 3)`
- **Q:** Complexity of three sequential (non-nested) O(N²) blocks run back to back? → still O(N²), sequential same-order blocks sum, not multiply.
  - **Example:** Input: `N = 3` → Output: `27 steps (3 × 9)`
- **Q:** Complexity of a loop where outer runs 2^N times and inner while loop runs up to i times? → O(N·2^N) — don't ignore the inner loop's contribution.
  - **Example:** Input: `N = 2` → Output: `6 inner steps (0 + 1 + 2 + 3)`
- **Q:** Complexity of `while(n>0){ n++; n-=2; }`? → O(n) (net change per iteration is -1); don't be misled into "infinite loop."
  - **Example:** Input: `n = 5` → Output: `5 iterations`
- **Q:** What is the time complexity of this snippet?
  ```java
  int j = 0;
  for(int i = 0; i < n; i++){ while(j <= i){ print(i+j); j++; } }
  ```
  - **Example:** Input: `n = 3` → Output: `3 prints (j goes from 0 to 3)`
  - Key pointer: `j` is never reset in the outer loop, so despite looking nested, `j` only ever grows to `n` total — overall O(n), not O(n²).
- **Q:** Time complexity of inserting n elements into an `ArrayList` then calling `Collections.sort()`? → O(n log n), sorting dominates.
  - **Example:** Input: `n = 1000` → Output: `about 10^4 operations (n log n)`
- **Q:** Time complexity of inserting n elements into a `HashSet` in a loop? → O(n) average-case (O(1) per insert via hashing).
  - **Example:** Input: `n = 5 inserts` → Output: `O(1) average each, O(5) total`
- **Q:** Time complexity of the iterative Euclidean GCD algorithm (using `%`/swap), n≥m? → Θ(log n).
  - **Example:** Input: `a = 48, b = 18` → Output: `3 steps (48 % 18 = 12, 18 % 12 = 6, 12 % 6 = 0)`

### Exact platform MCQs (verbatim code + options, from the screenshots)

These are reproduced exactly as they appeared on the practice platform (Scaler Days 13–52), including the on-screen wording and option ordering. Where the screenshot didn't visibly highlight the submitted/correct option, that's noted — the "Reasoning answer" is my own derivation, not something shown on screen; verify against the platform before trusting it blindly.

- **Q:** (Day 13) "What is the number of times we need to divide N by 2 till it reaches 1?" Options: `ceil(logN)` / `floor(logN)` / `logN` / `n/2`.
  - Reasoning answer: `ceil(logN)` (base 2).
- **Q:** (Day 13) Find the number of times this code runs, where N is a perfect square:
  ```java
  for i -> 1 to N
      if (i * i == N) return i
  ```
  Options: `N` / `N/2` / `sqrt(N)` / `logN`.
  - Reasoning answer: `sqrt(N)` — the loop exits once `i == sqrt(N)`.
- **Q:** (Day 14) Time complexity of:
  ```java
  for (int i = 1; i <= n; i += 2) { System.out.print(i); }
  ```
  Options: `O(n^3)` / `O(n^2)` / `O(n)` / `O(logn)`.
  - Reasoning answer: `O(n)`.
- **Q:** (Day 14) Time complexity of:
  ```java
  static void solve(int N, int M) {
      for (int i = 1; i <= N; i++) if (N % i == 0) System.out.println(i);
      for (int i = 1; i <= M; i++) if (M % i == 0) System.out.println(i);
  }
  ```
  Options: `O(N)` / `O(M)` / `O(N+M)` / `O(NM)`.
  - Reasoning answer: `O(N+M)` — two *sequential* loops, not nested.
- **Q:** (Day 14) Time complexity of:
  ```java
  static int func(int n) {
      int s = 0;
      for (int i = 1; i <= 100; i++) { s += i; }
      return s;
  }
  ```
  Options: `O(n)` / `O(n^2)` / `O(s)` / `O(1)`.
  - Reasoning answer: `O(1)` — the loop bound (100) is a constant, independent of `n`.
- **Q:** (Day 14) Time complexity of:
  ```java
  for (int i = 0; i < n; i++) {
      for (int j = 0; j <= i; j++) { System.out.print(i + j + " "); }
      System.out.println();
  }
  ```
  Options: `O(n^2)` / `O(n)` / `O(nlogn)` / `O(n^3)`.
  - Reasoning answer: `O(n^2)` — inner work sums to ~n²/2 across all rows.
- **Q:** (Day 14) Time complexity of:
  ```java
  for (int i = 1; i <= n; i *= 2) {
      for (int j = 1; j <= n; j++) { System.out.print(i + j + " "); }
      System.out.println();
  }
  ```
  Options: `O(n^2)` / `O(nlogn)` / `O(n)` / `O(1)`.
  - Reasoning answer: `O(nlogn)` — outer loop runs `log n` times, inner always runs `n` times.
- **Q:** (Day 14) Time complexity of:
  ```java
  int a = 0, i = N;
  while (i > 0) { a = a + i; i = i / 2; }
  ```
  Options: `O(N)` / `O(Sqrt(N))` / `O(N/2)` / `O(log N)`.
  - Reasoning answer: `O(log N)`.
- **Q:** (Day 14) Time complexity of (outer bound is a fixed 100, not `n`):
  ```java
  for (int i = 1; i <= 100; i *= 2) {
      for (int j = 1; j <= n; j++) { System.out.print(i + j + " "); }
      System.out.println();
  }
  ```
  Options: `O(n^2)` / `O(n)` / `O(nlogn)` / `O(1)`.
  - Reasoning answer: `O(n)` — the outer loop always runs a fixed ~7 times (log₂100), regardless of n.
- **Q:** (Day 14) Time complexity of (trace it carefully — classic trap):
  ```java
  static int func(int n) {
      int s = 0;
      for (int i = 0; i < n; i = i * 2) { s += i; }
      return s;
  }
  ```
  Options: `O(n)` / `O(n^(1/2))` / `O(logn)` / `O(∞)`.
  - Key pointer: `i` starts at **0**, and `0 * 2` stays `0` forever — the loop never terminates. The intended trap answer is likely `O(∞)` (infinite loop), not `O(logn)` — verify against the platform.
- **Q:** (Day 14) Time complexity of:
  ```java
  int func(int n) {
      int s = 0;
      for (int i = 1; i * i * i <= n; i++) { s = s + i; }
      return s;
  }
  ```
  Options: `O(n^(1/4))` / `O(n^(1/3))` / `O(n^(1/2))` / `O(n)`.
  - Reasoning answer: `O(n^(1/3))` — cube-root analog of the sqrt-loop pattern.
- **Q:** (Day 14) Time complexity of:
  ```java
  int ans = 0;
  for (int i = 0; i < n; i++) { ans += i * i; }
  return ans;
  ```
  Options: `O(nlogn)` / `O(n)` / `O(n^2)` / `O(1)` / `None of the above`.
  - Reasoning answer: `O(n)` — the `i*i` is O(1) work per iteration, the *result* being squared doesn't change the loop's cost.
- **Q:** (Day 14) Time complexity of:
  ```java
  for (int i = 1; i <= n; i++) {
      for (int j = 1; j <= Math.pow(3, i); j++) { print(i + j); }
  }
  ```
  Options: `O(n^2)` / `O(nlogn)` / `O(2^n)` / `O(3^n)`.
  - Reasoning answer: `O(3^n)` — the sum of a geometric series dominated by its last (largest) term, 3^n.
- **Q:** (Day 14) "If an algorithm has a time complexity of O(1), then the complexity of it is?" Options: `constant` / `polynomial` / `exponential` / `none of the mentioned`.
  - Reasoning answer: `constant`.
- **Q:** (Day 14) "If for an algorithm time complexity is given by O(log₂n) then complexity will:" Options: `constant` / `polynomial` / `exponential` / `none of the mentioned`.
  - Reasoning answer: `none of the mentioned` (logarithmic isn't offered as its own option).
- **Q:** (Day 14) "If an algorithm has a time complexity of O(n), then the complexity of it is?" Options: `constant` / `linear` / `exponential` / `none of the mentioned`.
  - Reasoning answer: `linear`.
- **Q:** (Day 14) "If for an algorithm time complexity is given by O((3/2)^n) then complexity will:" Options: `constant` / `quadratic` / `exponential` / `none of the mentioned`.
  - Reasoning answer: `exponential`.
- **Q:** (Day 15) Time complexity of:
  ```java
  int count = 0;
  while (N > 0) { count++; N /= 3; }
  ```
  Options: `O(N)` / `O(N*N)` / `O(NlogN)` / `O(log(N)) base 3` / `O(log(N)) base 2`.
  - Reasoning answer: `O(log(N)) base 3`.
- **Q:** (Day 15) Time complexity of:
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
- **Q:** (Day 15) Time complexity of (watch the `break`):
  ```java
  for (int i = 0; i < N; i++) {
      for (int j = i; j < N; j++) { break; }
  }
  ```
  Options: `O(N*N)` / `O(N*log(N))` / `O(N)` / `O(log(N))` / `None of the above`.
  - Reasoning answer: `O(N)` — the inner loop always breaks on its very first iteration.
- **Q:** (Day 15, "NESTED_CMPL2") Time complexity of:
  ```java
  int a = 0;
  for (int i = 0; i < N; i++) {
      for (int j = N; j > i; j--) { a += i + j; }
  }
  ```
  Options: `O(N)` / `O(N*log(N))` / `O(N*Sqrt(N))` / `O(N*N)`.
  - Reasoning answer: `O(N*N)`.
- **Q:** (Day 15, "NESTED_CMPL") Time complexity of two back-to-back blocks, one nested, one not:
  ```java
  int a = 0, b = 0;
  for (int i = 0; i < N; i++) { for (int j = 0; j < N; j++) { a += j; } }
  for (int k = 0; k < N; k++) { b += k; }
  ```
  Options: `O(N*N)` / `O(1)` / `O(N)` / `O(N*N*N)`.
  - Reasoning answer: `O(N*N)` — the nested O(N²) block dominates the sequential O(N) block.
- **Q:** (Day 15, "Time Complexity - M4") Time complexity of:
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
- **Q:** (Day 15) Time complexity of (classic "looks infinite, isn't" trap):
  ```java
  public void function(int n) {
      while (n > 0) { n++; n -= 2; }
  }
  ```
  Options: `Infinite loop` / `O(n)` / `O(nlogn)` / `O(logn)` / `None of the above`.
  - Reasoning answer: `O(n)` — net change per iteration is `-1`, so it does terminate; "Infinite loop" is the distractor.
- **Q:** (Day 15, "Time-Complexity-iii") Time complexity of (watch the inner loop's step direction):
  ```java
  for (int i = 0; i < n; i++) {
      for (int j = i - 1; j >= 0; j++) { ans += i + j; }
  }
  ```
  Options: `O(n)` / `O(n^2)` / `Code will run indefinitely` / `O(1)` / `None of the above`.
  - Key pointer: for `i >= 1`, `j` starts at `i-1 >= 0` and the loop *increments* `j` (`j++`) while the condition is `j >= 0` — `j` only grows, so the inner loop never ends. Reasoning answer: `Code will run indefinitely`.
- **Q:** (Day 15, "Time-Complexity-8") Time complexity of (check the inner condition at entry):
  ```java
  int sum = 0;
  for (int i = 0; i <= N; i++) {
      for (int j = i; j <= N && j > i; j++) { sum += i; }
  }
  ```
  Options: `O(N^2)` / `O(N)` / `O(NlogN)` / `None of these`.
  - Key pointer: the inner condition `j > i` is false the moment `j == i` (its starting value), so the inner loop body never executes even once. Reasoning answer: `O(N)`.
- **Q:** (Day 16, "Time Complexity - Arrays") "What is the time complexity for inserting/deleting at the beginning of the array?" Options: `O(1)` / `O(N)` / `O(logN)` / `O(N^2)`.
  - Reasoning answer: `O(N)` (all subsequent elements must shift).
- **Q:** (Day 17) "What is the time complexity of creating the prefix sum array of an array A of N integers?" Options: `O(1)` / `O(N)` / `O(N^2)` / `O(N^3)`.
  - Reasoning answer: `O(N)`.
- **Q:** (Day 19, "Time and Space Complexity - I") Time and space complexity of:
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
- **Q:** (Day 19, "Time and Space Complexity - II") Same goal as above (print sum of every subarray) but using a precomputed prefix array:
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
- **Q:** (Day 28, Sorting) Time complexity of:
  ```java
  ArrayList<Integer> v = new ArrayList<>();
  for (int i = 0; i < n; i++) v.add(i);
  Collections.sort(v);
  ```
  Options: `O(n)` / `O(nlogn)` / `O(1)` / `O(n^2)` / `None of the above`.
  - Reasoning answer: `O(nlogn)` — sorting dominates the O(n) build loop.
- **Q:** (Day 30, Hashing) Time complexity of:
  ```java
  HashSet<Integer> s = new HashSet<>();
  for (int j = 0; j < n; j++) s.add(j);
  ```
  Options: `O(n)` / `O(logn)` / `O(nlogn)` / `O(n^2)` / `None of the above`.
  - Reasoning answer: `O(n)` — HashSet insert is O(1) average.
- **Q:** (Day 33, Recursion) Time complexity of:
  ```java
  int function(int n) {
      if (n % 2 == 0) return 0;
      return function(n - 1) + function((int) Math.floor(n / 2.0));
  }
  ```
  Options: `O(n)` / `O(logn)` / `O(1)` / `None of these` / `O(n^2)`.
  - Key pointer: trace the recursion tree — one branch decreases by 1 each call, forcing roughly `n` levels before hitting an even number, so the dominant branch gives `O(n)`.
- **Q:** (Day 44/52, "GCD_CMPL") Given `n >= m, n > m`, what is the time complexity of this C++-style GCD function (Θ/Ω notation)?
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
- **Q:** (Degree contest, "Find Time Complexity - 15") What is the time complexity of:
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

Each entry below reproduces the exact constraints and sample input/output as shown on the practice platform (rows separated by `/` to save space — print each on its own line; `_` in a "page note" means the platform used it only to mark spaces visually, your actual output must use real space characters).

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
- **Q:** Star Pattern II — hollow inverted right triangle: row 1 is `N` stars; each row after has a `*` at the start, a `*` at the position mirroring the previous row's gap, and nothing else; narrows to a single `*`. Constraints: `1 <= N <= 1000`.
  - **Example:** Input: `N = 4` → Output: `****/*  /*  /* ` *(exact inner spacing confirmed for N=7: `*******/*     */*   /* /**/*`, which narrows irregularly — verify against the actual platform output before relying on exact spacing)*
- **Q:** Photo Frame Pattern — a hollow square: full row of `N` stars, then `(N-2)` middle rows of `*` + `(N-2)` spaces + `*`, then a full row of `N` stars again. Constraints: `3 <= N <= 100`.
  - **Example:** Input: `N = 4` → Output: `****/*  */*  */****`
- **Q:** Hollow Inverted Pyramid — mirrors the Hollow Pyramid but narrow-at-top: row `i` has `i` stars, `2*(N-i)` spaces, `i` stars (row N is fully solid). Constraints: `2 <= N <= 100`.
  - **Example:** Input: `N = 3` → Output: `*    */**  **/*****` (row 1: 1 star, 4 spaces, 1 star; row 2: 2 stars, 2 spaces, 2 stars; row 3: 5 stars solid)
- **Q:** Full Numeric Pyramid — row `i` (of N) occupies `2N-1` slots; it has `2i-1` numbers centered, rising from `i` at the edges to `2i-1` at the center then falling back to `i`, padded with `0` elsewhere, each number/zero followed by exactly one space. Constraints: `2 <= N <= 100`.
  - **Example:** Input: `N = 3` → Output: `0 0 1 0 0 /0 2 3 2 0 /3 4 5 4 3 ` *(derived from the N=5 pattern shown: row i has values i, i+1, ..., 2i-1, ..., i+1, i centered in 2N-1 slots)*
- **Q:** Full Pyramid of stars — row `i` has `(N-i)` leading spaces then `i` stars, each star followed by exactly one space. Constraints: `2 <= N <= 100`.
  - **Example:** Input: `N = 3` → Output: `  * / * * /* * * `
- **Q:** Hollow Inverted Half Pyramid — row `i` (1..N) has a `*` at position 1 and a `*` at position `(N-i+1)` further right (i.e. `(N-i+1)` spaces between the two stars on row 1, shrinking by one each row), ending in a single `*` on the last row. Constraints: `2 <= N <= 100`.
  - **Example:** Input: `N = 3` → Output: `*  */* */*` (row1: 2 spaces between; row2: 1 space between; row3: single star, no pair)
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
- Arrays are objects in Java — passed by reference to methods; mutating elements inside a method affects the caller's array.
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
- **Q:** Print array elements in reverse order.
  - **Example:** Input: `[1, 2, 3]` → Output: `3 2 1` (printed)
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
- **Q:** Time complexity of inserting/deleting at the beginning of an array? → O(N), all elements shift.
  - **Example:** Input: insert `0` at index 0 into `[1, 2, 3]` → Output: `[0, 1, 2, 3]` (all 3 existing elements shift right, O(N))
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
  - Key pointer: arrays are passed by reference in Java — output is 98, not 40.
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
- **Q:** Given array A, insert value Y at position X — and the mirror: remove element at position X.
  - **Example:** Insert `Y = 9` at `X = 2` into `[1, 2, 3]` → Output: `[1, 9, 2, 3]`; remove position `X = 2` from `[1, 9, 2, 3]` → Output: `[1, 2, 3]`
- **Q:** Given an array where every element appears twice except one, find the unique element.
  - Key pointer: XOR all elements — duplicates cancel, leaving the unique value (more efficient than nested-loop counting).
  - **Example:** Input: `[4, 1, 2, 1, 2]` → Output: `4`
- **Q:** Given array A and value B, count (unordered) index pairs (i,j) with A[i]+A[j]==B.
  - **Example:** Input: `A = [1, 2, 3, 4, 5]`, `B = 5` → Output: `2` (1+4, 2+3)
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
  - Key pointer: sliding window of size k=count(≤B); minimize swaps = maximize "bad" elements already inside some window of that size, then answer = that max.
  - **Example:** Input: `A = [1, 5, 2, 6, 3]`, `B = 3` → Output: `1` (swap 5 with 3)
- **Q:** Given a permutation of [0..N-1], find the minimum swaps to sort it ascending.
  - Key pointer: cycle decomposition — min swaps for a cycle of length k is (k-1).
  - **Example:** Input: `[3, 1, 2, 0]` → Output: `1` (one 2-cycle: positions 0 and 3)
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
- **Q:** Given an N×M integer matrix A, return a 1D array where element j is the sum of column j (column-wise sums).
  - Key pointer: accumulate `res[j] += A[i][j]` over all rows i, one pass over the matrix.
  - **Example:** Input: `[[1,2,3,4],[5,6,7,8],[9,2,3,4]]` → Output: `[15, 10, 13, 16]`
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
  - Key pointer: the maximum can only be lowered, so if any element is below B the answer is -1; otherwise repeatedly turn the current maximum into -1 (in sorted descending order) until the maximum equals B, counting the operations.
  - **Example:** Input: `A = [2, 4, 3, 1, 5]`, `B = 3` → Output: `2` (set 5 and then 4 to -1, leaving max 3); Input: `A = [1, 4, 2]`, `B = 3` → Output: `-1`
- **Q:** Given N, M, Q and an N×M matrix A filled with 1..N·M in row-major order, process Q queries: type 1 C1 C2 swaps columns C1 and C2; type 2 R1 R2 swaps rows R1 and R2; type 3 X1 Y1 X2 Y2 prints A[X1][Y1] | A[X2][Y2]; type 4 X1 Y1 X2 Y2 prints A[X1][Y1] & A[X2][Y2]. Constraints: 1 ≤ N, M, Q ≤ 10^5. Print the answer of each type 3 or 4 query on its own line.
  - Key pointer: keep row and column permutation arrays (row index map and column index map) so swaps are O(1); each lookup then goes through the maps to the original cell.
  - **Example:** Input: `N=2, M=3, Q=4`, queries `1 2 3`, `3 1 2 2 2`, `2 1 2`, `4 1 2 2 3` → Output: `7` then `2` (after the column swap A = [[1,3,2],[4,6,5]]; OR of 3 and 6 is 7; after the row swap A = [[4,6,5],[1,3,2]]; AND of 6 and 2 is 2)
- **Q:** Given an integer array A of length N where every value satisfies 0 <= A[i] < N and all values are distinct, rearrange the array in place so that A[i] becomes A[A[i]] for every i. Use O(1) extra space.
  - Key pointer: encode each new value into the old slot with `A[i] += (A[A[i]] % N) * N`, then divide every element by N at the end.
  - **Example:** Input: `A = [1, 0]` → Output: `[0, 1]`; `A = [0, 2, 1, 3]` → Output: `[0, 1, 2, 3]`
- **Q:** You are given an array A of N integers. For each index i, compare A[i] with its adjacent left element A[i-1]. Multiply together all values A[i] that are strictly greater than their adjacent left element, and return the product modulo 1e9+7. Index 0 has no left neighbour and never counts. Constraints: 1 <= N <= 1e5, 1 <= A[i] <= 1e9.
  - Key pointer: a single pass with a running product, multiplying only when A[i] > A[i-1]; take mod at every step.
  - **Example:** Input: `A = [5]` → Output: `0` (read from the screenshot; no element exceeds its left neighbour); `A = [3, 5, 4, 7, 7]` → Output: `35` (read from the screenshot; 5 and 7 qualify, 5*7=35)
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
- **Q:** Time complexity of building a prefix sum array? → O(N).
  - **Example:** Input: `A = [2, 3, 5]` → Output: `prefSum = [2, 5, 10]`, built in 3 steps, so O(N)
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
- **Q:** Complexity of printing sum of every subarray by recomputing from scratch? → O(N²) time, O(1) space.
  - **Example:** Input: `A = [1, 2, 3]` → Output (sums): `1, 3, 6, 2, 5, 3`
- **Q:** Same, but using a precomputed prefix-sum array? → still O(N²) time (iterating all subarrays), O(N) space.
  - **Example:** Input: `A = [1, 2, 3]` → Output (sums): `1, 3, 6, 2, 5, 3`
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
- **Q:** Given a histogram array (rainwater trapping) — see Arrays section above (duplicate problem, two-pointer solution).
  - **Example:** Input: `[0, 1, 0, 2]` → Output: `1`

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
  - **Example:** Input: `A = [[1,2,3],[4,5,6],[7,8,9]]`, queries `(1,1,2,2)` and `(2,2,3,3)` → Output: `[12, 28]` (derived from the statement, not shown on screen)
- **Q:** Given an N×N matrix A and integer B (1 <= B <= N), find the maximum sum of any B×B square submatrix. Constraints: 1 <= N <= 1000, -100 <= A[i][j] <= 100.
  - Key pointer: prefix sums over the matrix give each B×B square sum in O(1); take the maximum over all top-left corners.
  - **Example:** Input: `A = [[1,1,1,1,1],[2,2,2,2,2],[3,8,6,7,3],[4,4,4,4,4],[5,5,5,5,5]]`, `B = 3` → Output: `48`; `A = [[2,2],[2,2]]`, `B = 2` → Output: `8` (derived from the statement, not shown on screen)
- **Q:** Given a row-wise and column-wise sorted N×M matrix A, return the maximum sum over all non-empty submatrices. Values may be negative. Constraints: 1 <= N,M <= 1000, -1e9 <= A[i][j] <= 1e9.
  - Key pointer: start from the top-right corner and use a running column-sum scheme, or apply the O(N²·M) row-pair compression with Kadane on column sums; the matrix ordering allows pruning.
  - **Example:** Input: `A = [[-5,-4,-3],[-1,2,3],[2,2,4]]` → Output: `12` (submatrix `-1 2 3`); `A = [[1,2,3],[4,5,6],[7,8,9]]` → Output: `45`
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
- **Q:** Check in O(n) (via HashSet) if any pair sums to a target A.
  - **Example:** Input: array `[2, 7, 11, 15]`, target `9` → Output: `true` (2 + 7)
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
- **Q:** Find the first element to repeat (earliest index whose count exceeds 1); -1 if none.
  - **Example:** Input: `[1, 2, 3, 2, 1]` → Output: `3` (index of the second 2, the first repeat found)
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

- **Q:** Add two binary numbers given as strings.
  - **Example:** Input: `a = "11", b = "1"` → Output: `"100"`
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
  - Key pointer: equals the popcount of A (excluding leading bit).
  - **Example:** Input: `A = 5` → Output: `2` (0 →+1→ 1 →×2→ 2 →×2→ 4 →+1→ 5)
- **Q:** Boomer's food stash doubles daily starting at 1 unit; given net total received, find number of "well-behaved" days.
  - Key pointer: popcount of the total.
  - **Example:** Input: `total = 5` → Output: `2` (5 = 1 + 4, two set bits)
- **Q:** A "magic number" is a power of 5 or sum of unique powers of 5; find the A-th magic number.
  - Key pointer: map A's binary representation directly to which powers of 5 to sum.
  - **Example:** Input: `A = 3` → Output: `6` (sequence is 1, 5, 6, 25, ...; 6 = 5⁰ + 5¹)
- **Q:** Find max value of `A[i] & A[j]` over all pairs.
  - Key pointer: build answer bit by bit from highest down, greedily check if ≥2 numbers share the candidate pattern.
  - **Example:** Input: `A = [3, 5, 6]` → Output: `4` (`5 & 6 = 4`)
- **Q:** Given A, find X (largest < A) and Y (smallest > A) such that XOR-sum equals arithmetic sum with A; find X^Y.
  - Key pointer: X = flip A's lowest set bit to 0; Y = flip A's lowest unset bit to 1.
  - **Example:** Input: `A = 5` (101) → Output: `3` (X = 4, Y = 7, `4 ^ 7 = 3`)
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
- **Q:** Implement `pow(A,B) % C` via fast exponentiation, non-negative result guaranteed.
  - **Example:** Input: `A = 2`, `B = 10`, `C = 7` → Output: `2` (1024 mod 7)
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
- **Q:** Given an integer array, compute sum over all subarrays of (bitwise OR of elements in it), mod 1e9+7.
  - Key pointer: per bit position track last occurrence index to count subarrays containing that bit — avoid O(N·32) brute force confusion with a direct O(N) formula per bit.
  - **Example:** Input: `A = [1, 2]` → Output: `6`
- **Q:** Return all subsets (power set) of a set of distinct integers, each subset sorted, overall list lexicographically sorted.
  - **Example:** Input: `{1, 2}` → Output: `[], [1], [1, 2], [2]`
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
  - **Example:** Input: `foo(5)` → Output: `11` (derived from the code; the MCQ options were 11, 15, 12, 10, None of these)
- **Q:** Given `int bar(x,y){ if(y==0) return 0; return x + bar(x,y-1); }` and `int foo(x,y){ if(y==0) return 1; return bar(x, foo(x,y-1)); }`, what does `foo(3,5)` return? (Same code is shown in C++, Java, Python and C#.)
  - Key pointer: bar(x,y) = x*y and foo(x,y) = x*foo(x,y-1) with foo(x,0)=1, so foo(x,y) = x^y.
  - **Example:** Input: `foo(3,5)` → Output: `243` (derived from the code; no answer shown on screen)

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
- **Q:** Given array A and integer B, find the max K such that no subarray of size K has sum > B. (binary search on K)
  - **Example:** Input: `A = [1, 2, 3]`, `B = 3` → Output: `1` (size-2 sums are 3 and 5, and 5 > 3)
- **Q:** Candy distribution over M minutes to children in a chosen segment [L,R]; answer Q queries of "how many children have ≥C candies".
  - Key pointer: difference array for candy accumulation, sort, binary search per query.
  - **Example:** Input: `N = 3` children, `M = 2` minutes, each minute the segment `[1, 2]` gets 1 candy each, query `C = 2` → Output: `2` (candies `[2, 2, 0]`)

---
- **Q:** Given an N×M matrix A whose rows and columns are both sorted in non-decreasing order, and an integer B, return the position of B encoded as `i*1009 + j` using 1-based row i and column j. If B occurs several times return the smallest such code; return -1 if absent. Expected time is linear. Constraints: 1 <= N,M <= 1000, -1e5 <= A[i][j], B <= 1e5.
  - Key pointer: start at the top-right corner; if the cell equals B record it and move left, if it is greater move left, else move down (staircase search).
  - **Example:** Input: `A = [[1,2,3],[4,5,6],[7,8,9]]`, `B = 2` → Output: `1011` (row 1, column 2); `A = [[1,2],[3,3]]`, `B = 3` → Output: `2019` (smallest code, row 2 column 1) (derived from the statement, not shown on screen)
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
- **Q:** Sort 0/1/2 array in-place without library sort (Dutch National Flag / Sort Colors).
  - **Example:** Input: `[2, 0, 1, 2, 0]` → Output: `[0, 0, 1, 2, 2]`
- **Q:** Form the largest possible number by concatenating array elements (string comparator trick).
  - **Example:** Input: `[3, 30, 34, 5, 9]` → Output: `"9534330"`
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
  - **Example:** Input: `["zebra","dove","dog","duck"]` → Output: `["z","dov","dog","duc"]`
- **Q:** Design a contact-finder: add a name, and count contacts starting with a given prefix.
  - Key pointer: Trie with a counter per node, incremented on insert.
  - **Example:** Input: add `"alice"`, add `"alan"`, count prefix `"al"` → Output: `2`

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
- **Q:** Weighted Job Scheduling variant — same as above; and general Activity Selection — see above.
  - **Example:** Input: `[(1,3,50),(2,5,20),(4,6,100)]` (weighted) → Output: `150`; unweighted Activity Selection on `[(1,3),(2,5),(4,6)]` → Output: `2`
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

---

## 22. OOP Fundamentals

**Reference:**
- Four pillars: Encapsulation (bundle data+behavior, restrict access), Abstraction (expose essentials, hide implementation), Inheritance (`extends` for code reuse/"is-a"), Polymorphism (overloading = compile-time, overriding = runtime).
- Access modifiers (most to least restrictive): `private` (class only) → default/package-private (same package) → `protected` (package + subclasses) → `public` (everywhere).
- Encapsulation is achieved with `private` fields plus public getters/setters; setters can validate before changing state, and the internal representation can change without breaking clients.
- Abstraction is achieved with abstract classes and interfaces; abstract methods define WHAT (contract), concrete methods share HOW; it works at the class/type level, while encapsulation works at the object/instance level.
- Inheritance types: single (A extends B), multi-level (A extends B extends C), hierarchical (B and C both extend A); a child gets parent fields/methods and can add its own.
- Java does not allow multiple inheritance through classes (diamond problem), but a class can implement multiple interfaces; conflicting defaults must be resolved by overriding (e.g. `B.super.show()`).
- Overloading: same method name with a different parameter type, count or order; resolved at compile time; no `@Override` needed.
- Overriding: subclass method with an identical signature; resolved at runtime via dynamic dispatch; return type must be same or covariant, access cannot be more restrictive, `@Override` recommended; `static` and `private` methods cannot be overridden.
- Instance methods dispatch by the object's runtime type, while fields and static members resolve by the declared reference type — the classic exam trap.
- Static members belong to the class (one copy in Method Area), are accessed as `ClassName.member`, need no object, live from class load to unload, and are shared, so they are not thread-safe by default; use for utilities, counters, constants.
- Instance members belong to each object (one copy per object on the heap), are accessed as `objectRef.member`, live from creation to GC, and hold object-specific state.
- `this` refers to the current instance: `this()` calls a same-class constructor and must be the first line; `this.field` disambiguates a field from a parameter.
- `super` refers to the parent: `super()` calls the parent constructor and must be the first line; `super.field` reaches a hidden parent field; `super.method()` calls the overridden parent method.
- `final` on a variable means no reassignment after init; on a method, no overriding; on a class, no subclassing (e.g. `String`); on a parameter, no reassignment inside the method.
- Abstract classes and interfaces cannot be `final`; an immutable class is a `final` class with `final` fields set in the constructor and no setters.
- Interface fields are implicitly `public static final` constants; interface methods are implicitly `public` (abstract by default, or `default`/`static` with a body since Java 8); no instance fields, no constructors.
- `String` is immutable: any modification creates a new object; reasons include security, String Pool sharing, thread safety, and safe `hashCode` caching.
- String Pool: literals reuse the same pool object, `new String("Java")` creates a heap object outside the pool; `==` compares references, `equals()` compares content.
- `StringBuilder` is mutable, fast and not thread-safe; `StringBuffer` is mutable and synchronized (thread-safe); use either instead of repeated `+` to avoid intermediate objects.
- Wrapper classes box primitives into objects (collections need objects); autoboxing compiles to `Integer.valueOf()`, unboxing to `intValue()`; unboxing `null` throws `NullPointerException`.
- Integer cache covers -128 to 127, so `==` is true there and false outside; always compare wrapper values with `equals()`.
- Upcasting (child reference to parent type) is implicit and always safe, but only parent methods are visible; it enables runtime polymorphism.
- Downcasting (parent reference to child type) needs an explicit cast and can throw `ClassCastException`; guard it with `instanceof` or the Java 16+ pattern `instanceof Dog dog`.
- IS-A (`extends`/`implements`) models inheritance, HAS-A (a field holding another object) models composition; prefer composition for flexibility, since changes to a parent can break children (fragile base class problem).
- Enums are special classes with a fixed set of named constants, each an instance of the enum type; they can have fields, constructors, methods and per-constant method bodies; `values()`, `valueOf(String)`, `ordinal()` (0-based) and `name()` are built in.
- Static nested classes need no outer instance and see only outer static members; inner (non-static) classes see all outer members including private ones and need `outer.new Inner()`.
- Local classes live inside a method and can use only effectively-final locals; anonymous classes (`new Interface() { }`) are one-time-use, typically the pre-lambda pattern.
- `Object.equals()` defaults to reference equality (`==`); override it for logical equality, and then always override `hashCode()` so that equal objects have equal hashes (otherwise `HashMap`/`HashSet` break); use `Objects.hash`.
- `toString()` defaults to `ClassName@hexHashCode`; always override it for a meaningful representation.
- `clone()` makes a shallow copy and requires implementing `Cloneable`; `finalize()` is deprecated since Java 9 and unreliable, so use try-finally or `AutoCloseable` instead.
- Java has NO operator overloading and NO multiple inheritance of classes (only of interfaces).
- Java is always pass-by-value — for object references, the reference's value (the pointer) is copied, so reassigning a parameter inside a method never affects the caller's variable, but mutating the object it points to does.

- **Q:** What is the main purpose of encapsulation in OOP?
  - Key pointer: hide implementation and restrict access to internal state — not primarily about reuse/polymorphism.
  - **Example:** Input: `Account a = new Account(); a.balance = -50;` (where `balance` is `private`, changed only through a validated `deposit()` method) → Output: `compile error: balance has private access`; only `deposit()` can change the balance, so invalid values are rejected.
- **Q:** What does `protected` visibility mean in Java?
  - Key pointer: accessible in the same package, plus from subclasses even in a different package.
  - **Example:** Input: `class Base { protected int x; }` in package p1; `class Child extends Base` in package p2 uses `this.x`; a plain class in p2 does `new Base().x` → Output: `Child` compiles and reads `x`; the plain class fails to compile.
- **Q:** What access modifier restricts visibility to only the same class? → `private`.
  - **Example:** Input: `class A { private int x; }` and `class B { void f(A a) { a.x = 5; } }` → Output: `compile error: x has private access in A`.
- **Q:** What is the primary purpose of inheritance in Java? → code reusability and "is-a" relationships.
  - **Example:** Input: `class Animal { void eat() {} }` and `class Dog extends Animal {}`; `new Dog().eat()` → Output: `eat()` is reused from Animal without rewriting it, and `new Dog() instanceof Animal` is `true`.
- **Q:** What is the correct Java syntax to inherit from a class? → `class SubClass extends SuperClass`.
  - **Example:** Input: `class Dog extends Animal { }` → Output: `compiles`; `Dog` inherits all accessible members of `Animal`.
- **Q:** Which keyword prevents a method from being overridden? → `final`. Which keyword prevents a class from being extended? → `final` (on the class).
  - **Example:** Input: `final class Util {}` and `class Sub extends Util {}` → Output: `compile error: cannot inherit from final Util`; a `final` method in a parent likewise makes an overriding method in a subclass fail to compile.
- **Q:** What modifiers are implicitly assumed for all interface variables? → `public static final`.
  - **Example:** Input: `interface Shape { int SIDES = 4; }` then `Shape.SIDES = 5;` → Output: `compile error: cannot assign a value to final variable SIDES`.
- **Q:** Can a Java interface have a static method? → yes, since Java 8 (must have a body, not inherited by implementers).
  - **Example:** Input: `interface MathUtil { static int twice(int x) { return 2 * x; } }` and call `MathUtil.twice(4)` → Output: `8`; calling it as `twice(4)` inside an implementing class fails, because it must be qualified with `MathUtil`.
- **Q:** Which type of polymorphism does method overloading achieve — compile-time or runtime? → compile-time; overriding achieves runtime polymorphism.
  - **Example:** Input: `int add(int a, int b)` and `double add(double a, double b)`; call `add(1, 2)` → Output: the `int` version is picked at compile time and returns `3`.
- **Q:** What is a shallow copy of an object? → only references to nested objects are duplicated, not the objects themselves.
  - **Example:** Input: `Person p2 = p1.clone();` where both share one `Address addr` object, then `p1.addr.city = "Pune";` → Output: `p2.addr.city` is also `"Pune"`, since both point to the same `Address`.
- **Q:** Why is a deep copy generally preferred for nested/complex data to avoid shared-state bugs?
  - **Example:** Input: same as the shallow copy case, but `p2` gets its own new `Address` copy, then `p1.addr.city = "Pune";` → Output: `p2.addr.city` is still the original city, so the two objects no longer share state.
- **Q:** When `Student s2 = s1;`, what does s2 reference, and what happens if you mutate via s2?
  - Key pointer: reference aliasing — mutating via either variable affects the same underlying object.
  - **Example:** Input: `Student s1 = new Student("Ann"); Student s2 = s1; s2.name = "Bob";` → Output: `s1.name` is `"Bob"`; `s1` and `s2` refer to the same object.
- **Q:** If you swap only primitive *field values* between two distinct objects (not reassigning references), does this change which object each variable points to? → No, objects remain distinct; only their field values are exchanged.
  - **Example:** Input: `a = Student(name=Ann, age=20)`, `b = Student(name=Bob, age=22)`; swap their `age` values → Output: `a.age` is `22`, `b.age` is `20`; `a == b` is still `false`.
- **Q:** Does a Java `swap(Student s1, Student s2)` method that reassigns local references inside it affect the caller's variables? → No — Java is pass-by-value for references; only local copies are swapped.
  - **Example:** Input: `Student s1 = new Student("Ann"); Student s2 = new Student("Bob"); swap(s1, s2);` → Output: `s1` still refers to Ann and `s2` still refers to Bob.
- **Q:** Design a `Point`/`Rectangle` pair: Rectangle has topLeft, height, width; implement getArea(), getPerimeter(), getBottomRight().
  - **Example:** Input: `Rectangle r = new Rectangle(topLeft=(0,10), height=4, width=5);` → Output: `getArea()` = `20`, `getPerimeter()` = `18`, `getBottomRight()` = `(5,6)`.
- **Q:** Design a `Point` (protected x,y, display() method) and a `ThreedPoint extends Point` (adds private z, overrides display()) — what concepts does this combine?
  - Key pointer: inheritance + method overriding + access-modifier visibility rules (protected accessible from subclass, private not).
  - **Example:** Input: `ThreedPoint p = new ThreedPoint(1, 2, 3); p.display();` → Output: the overridden `display()` runs and prints all three coordinates (for example `1 2 3`); `z` is private, so only `ThreedPoint` code can read it directly.
- **Q:** Which of these is unsupported in Java: overriding, overloading, operator overloading, method hiding? → operator overloading (unlike C++).
  - **Example:** Input: `Money total = a + b;` where `a` and `b` are `Money` objects → Output: `compile error: bad operand types for binary operator '+'`; you must write `a.add(b)` instead.
- **Q:** Can static methods be overloaded? Can they be overridden? → overloaded yes; "overridden" is really method hiding, not true runtime polymorphism.
  - **Example:** Input: `class P { static void f(int x) {} static void f(String s) {} }` and `class C extends P { static void f(int x) {} }`; `P p = new C(); p.f(1);` → Output: both `f` overloads compile in `P`; `p.f(1)` calls `P`'s static `f`, not `C`'s (hiding, not overriding).
- **Q:** When is an overloaded call resolved vs. an overridden call? → overload resolution is compile-time (static binding); override resolution is runtime (dynamic binding).
  - **Example:** Input: `void m(Object o) {}` and `void m(String s) {}`; `Object o = "hi"; m(o);` → Output: `m(Object)` is called, chosen from the declared type `Object` at compile time.
- **Q:** Given parent `P` and child `C extends P` that shadows a field `d`, overrides instance method `fun()`, and redeclares static `sfun()` — if `P obj = new C();`, what's resolved by declared type vs runtime type?
  - Key pointer: fields and static methods resolve by *declared* type; instance methods resolve by *runtime* type — the classic "fields/static don't dynamically dispatch" gotcha.
  - **Example:** Input: `P obj = new C(); obj.d; obj.fun(); obj.sfun();` where `P.d = "parent"`, `C.d = "child"`, `C.fun()` prints `C.fun`, and `P.sfun()` prints `P.sfun` → Output: `obj.d` gives `"parent"` (field, declared type); `obj.fun()` prints `C.fun` (instance method, runtime type); `obj.sfun()` prints `P.sfun` (static, declared type).
- **Q:** True/false: an abstract class must have at least one abstract method; a class with an abstract method must be declared abstract.
  - Key pointer: first is false (abstract classes can have zero abstract methods), second is true.
  - **Example:** Input: `abstract class Shape { void hi() {} }` (no abstract methods) → Output: `compiles`; and `class Circle { abstract double area(); }` → Output: `compile error: Circle must be declared abstract`.
- **Q:** True/false: interface data members are implicitly final; implicitly static; interfaces can't have instance data members; interfaces can't have constructors.
  - Key pointer: all four statements are true.
  - **Example:** Input: `interface I { int X = 1; }` then `I.X = 2;` → Output: `compile error: X is final`; and `interface I { int y; }` → Output: `compile error: = expected`, since interface fields must be initialized and are static.
- **Q:** What is the role of `finalize()` in Java? → invoked by GC before reclaiming an object for cleanup (unreliable/deprecated in modern Java).
  - **Example:** Input: `class Res { protected void finalize() { System.out.println("cleanup"); } }`; `new Res();` is left unreachable → Output: `cleanup` may print at some later GC run, or never; timing is not guaranteed.
- **Q:** Given `B obj = new A();` (B extends A), does this compile? → No — can't assign a superclass instance to a subclass reference without an explicit (unsafe) cast.
  - **Example:** Input: `class A {} class B extends A {}` then `B obj = new A();` → Output: `compile error: incompatible types: A cannot be converted to B`.
- **Q:** Which of `fun(String,String)`, `fun(int,int,int)`, `void fun(int,int)`, `fun(int... arr)` CANNOT overload `static int fun(int,int)`? → `void fun(int,int)` — changing only return type isn't a valid overload.
  - **Example:** Input: `static int fun(int a, int b) {...}` plus `void fun(int a, int b) {...}` in the same class → Output: `compile error: method fun(int,int) is already defined`; the other three signatures compile fine.
- **Q:** Which component of the JVM handles automatic memory cleanup? → Garbage Collector.
  - **Example:** Input: `Object o = new Object(); o = null;` → Output: the object becomes unreachable and is reclaimed later by the Garbage Collector; the exact timing is not controlled by the program.
- **Q:** What type of polymorphism does overriding `makeSound()` from `Animal` in `Dog extends Animal` demonstrate? → runtime (dynamic) polymorphism.
  - **Example:** Input: `Animal a = new Dog(); a.makeSound();` where `Dog` overrides `makeSound()` to print `Woof` → Output: `Woof`, chosen at runtime from the actual object type.
- **Q:** Difference between abstraction and encapsulation? → abstraction hides implementation/exposes essentials; encapsulation bundles data+methods with access control.
  - **Example:** Input: `interface Payment { void pay(int amt); }` implemented by `CardPayment` with a `private String token` → Output: callers use `Payment p; p.pay(100)` without seeing card-processing details (abstraction), while `token` stays private inside `CardPayment` (encapsulation).
- **Q:** Given `fun(Person p1dash, Person p2dash)` swapping parameter references, called as `fun(p1,p2)` — are the caller's p1/p2 affected? → No, pass-by-value for references.
  - **Example:** Input: `fun(p1, p2)` where `fun` does `Person t = p1dash; p1dash = p2dash; p2dash = t;` → Output: the caller's `p1` still refers to the original first person and `p2` to the second.

---
- **Q:** Construct a class `Circle` with a `float radius` set through a constructor and methods `perimeter()` (returns 2 * 3.14 * radius) and `area()` (returns 3.14 * radius * radius). Input: first an integer T (number of test cases), then one radius per line. For each case print the perimeter, then the area, each on its own line.
  - Key pointer: store only the radius; compute both values from it with pi = 3.14 as specified.
  - **Example:** Input: T = 2, radii 1 and 2 → Output: 6.28, 3.14, 12.56, 12.56
- **Q:** Construct a class `ComplexNumber` with float fields `real` and `imaginary` (set by a constructor) and methods `add(ComplexNumber)`, `subtract(ComplexNumber)`, `multiply(ComplexNumber)` and `divide(ComplexNumber)`, each returning a new `ComplexNumber` holding the result.
  - Key pointer: (a+bi)(c+di) = (ac−bd) + (ad+bc)i; division multiplies numerator and denominator by the conjugate of the divisor and divides by c² + d².
  - **Example:** Input: a = ComplexNumber(10, 5), b = ComplexNumber(2, 3); `a.add(b)` → Output: real = 12, imaginary = 8
- **Q:** Construct a class `Fraction` with `numerator` and `denominator` fields (denominator is never 0) and methods `add(Fraction)`, `subtract(Fraction)` and `multiply(Fraction)`, each returning a new Fraction in simplest form p/q with gcd(p, q) = 1.
  - Key pointer: combine with the usual rules (a/b + c/d = (ad+bc)/bd, a/b − c/d = (ad−bc)/bd, a/b × c/d = ac/bd), then divide numerator and denominator by their gcd.
  - **Example:** Input: x = 2/3, y = 4/5 → Output: `x.add(y)` = 22/15, `x.subtract(y)` = -2/15, `x.multiply(y)` = 8/15
- **Q:** Construct a class `Matrix` that stores a 2D integer array with its number of rows and columns. Implement `input(Scanner sc)` (reads rows × columns integers row by row, using the passed Scanner), `add(Matrix)` and `subtract(Matrix)` (element-wise, same dimensions), `transpose()` (returns a new matrix with rows and columns swapped) and `print()` (each row on its own line, values space-separated).
  - Key pointer: transpose builds a cols × rows matrix with `t[j][i] = a[i][j]`; add and subtract loop over every cell.
  - **Example:** Input: a = [[1, 2], [3, 4]], b = [[5, 6], [7, 8]] → Output: `a.add(b)` prints `6 8` then `10 12`; `a.transpose()` prints `1 3` then `2 4`
- **Q:** In which programming paradigm is the concept of "objects" central to the design and implementation of software? Options: Functional programming, Object-oriented programming, Logic programming.
  - Key pointer: Object-oriented programming organizes software around objects that bundle state and behaviour; functional programming centres on functions and logic programming on facts and rules.
  - **Example:** Input: choices {Functional programming, Object-oriented programming, Logic programming} → Output: Object-oriented programming.
- **Q:** Consider an `AlarmClock` class with fields `int hour`, `int minute`, `boolean alarmSet`. The constructor `AlarmClock(int hour, int minute)` sets hour and minute and `alarmSet = false`; `setAlarm(int hour, int minute)` sets hour, minute and `alarmSet = true`; `disableAlarm()` sets `alarmSet = false`; `String ring()` returns "Wake up! It's time!" if `alarmSet` is true, otherwise "No alarm set.". Which statement is correct? (a) The class has a default constructor that initializes the time to midnight with the alarm not set. (b) `ring()` returns "Wake up! It's time!" only if the current time matches the alarm time. (c) `disableAlarm()` sets the alarm time to midnight and disables the alarm. (d) `setAlarm()` can be used to set a new alarm time.
  - Key pointer: Only (d) is correct; the class has no no-argument constructor, `ring()` checks the `alarmSet` flag rather than the clock time, and `disableAlarm()` only clears the flag without touching the time.
  - **Example:** Input: `AlarmClock a = new AlarmClock(7, 30); a.setAlarm(6, 0); a.ring();` → Output: "Wake up! It's time!" (setAlarm re-arms the alarm with the new time); `new AlarmClock();` → Output: compile error (no no-argument constructor).
- **Q:** Consider the statements: (1) Static methods can use non-static data members. (2) Non-static methods can use static data members. Which of the following is correct? Options: Both 1 and 2 are true; Only 1 is true; Only 2 is true; Both are false.
  - Key pointer: Only 2 is true; an instance method can read static members because they belong to the class, but a static method has no `this` and cannot access instance fields.
  - **Example:** Input: `class A { int a; static int s; static void f() { System.out.println(a); } void g() { System.out.println(s); } }` → Output: `f()` is a compile error ("non-static variable a cannot be referenced from a static context") while `g()` compiles.

## 23. Collections Framework & Generics

**Reference:**
- Hierarchy: `Collection` → `List` (`ArrayList`, `LinkedList`, `Vector`/`Stack`), `Set` (`HashSet`, `LinkedHashSet`, `TreeSet`), `Queue`/`Deque` (`PriorityQueue`, `ArrayDeque`; `LinkedList` is both a List and a Deque). `Map` is a SEPARATE hierarchy (`HashMap`, `LinkedHashMap`, `TreeMap`, `Hashtable`, `ConcurrentHashMap`), not a `Collection`.
- Thread-safe by default: `Vector`, `Stack`, `Hashtable`, `StringBuffer`. NOT thread-safe: `ArrayList`, `LinkedList`, `HashMap`, `StringBuilder`.
- String is immutable: its internal char array never changes; every "modification" (e.g. `s.concat(...)`) creates a NEW String object. Reasons: security (DB URLs, file paths, class loading), safe sharing in the String Pool, thread safety without synchronization, and a cached `hashCode`.
- String Pool: `"Java"` literals share one pool object; `new String("Java")` creates a heap object outside the pool. `==` compares references, `equals()` compares content, and `intern()` returns the pool reference.
- Building strings in loops: `+` creates intermediate objects, so use `StringBuilder` (`sb.append(...).append(...)`, then `toString()`). Reverse with `new StringBuilder(s).reverse().toString()`.
- `StringBuilder` vs `StringBuffer`: both mutable and both use the heap; `StringBuilder` is faster (no sync), `StringBuffer` is synchronized and suits multi-threaded building. Plain `String` is best for fixed text, keys and passwords.
- Common `String` methods: `substring(start,end)` is `[start,end)`; `strip()` is Unicode-aware (Java 11) vs `trim()`; `isBlank()` (Java 11) is true for empty or whitespace-only; `split(regex)`; `formatted()` (`"Hi %s".formatted("John")`).
- Generics give compile-time type safety, and type parameters are erased at runtime (replaced by `Object` or the bound) — `Box<String>` and `Box<Integer>` are both just `Box` at runtime, so you cannot write `new T()`, `instanceof Box<String>`, or `T.class`.
- Bounded generic method example: `<T extends Comparable<T>> T max(T a, T b)`.
- Wildcards: `? extends T` is upper-bounded and read-only (producer), `? super T` is lower-bounded and write-only (consumer), and `?` is unbounded (read as `Object`). PECS: Producer Extends, Consumer Super.
- `Comparable<T>`: `compareTo(T o)`, implemented by the class itself, gives ONE natural ordering; used by `Collections.sort`, `TreeSet`, `TreeMap`.
- `Comparator<T>`: `compare(T o1, T o2)`, implemented as a separate class or lambda, supports MANY orderings; used by `Collections.sort`, `List.sort`, `Stream.sorted`. Chain with `Comparator.comparing(Employee::getSalary).reversed()` and `.thenComparing(...)` for multi-field sorts.
- Core contracts: `List` is ordered, allows duplicates, index-based; `Set` has no duplicates and no index; `Queue` is FIFO; `Deque` is double-ended (stack and queue).
- `ArrayList` is a dynamic `Object[]` array: `get(i)` O(1), add at end O(1) amortized, add/remove in middle O(n). `LinkedList` is a doubly-linked list: `get(i)` O(n), add/remove at head/tail O(1), more memory per node.
- `HashMap` uses an array of buckets: index = `hash & (capacity - 1)` where `hash = h ^ (h >>> 16)`; resizes when `size > capacity × loadFactor` (default 0.75); a bucket with >8 entries (table size ≥64) treeifies into a red-black tree for O(log n) lookup.
- `HashMap` vs `Hashtable` vs `ConcurrentHashMap`: `HashMap` allows one null key and null values and is not thread-safe; `Hashtable` is legacy, fully synchronized, disallows nulls; `ConcurrentHashMap` locks per bucket (Java 8+), disallows nulls, preferred for concurrency.
- Set implementations: `HashSet` O(1) avg, no order (backed by `HashMap`); `LinkedHashSet` O(1) avg, insertion order; `TreeSet` O(log n), sorted order.
- `TreeSet`/`TreeMap` require elements to be `Comparable` (or a `Comparator` supplied) — backed by a Red-Black Tree, O(log n) ops, keeps sorted order; useful methods: `ceiling()`, `floor()`, `higher()`, `lower()`. Null is not allowed (`compareTo` throws NPE).
- For custom objects in a `HashSet`/`HashMap` key or `PriorityQueue`: override `equals()`+`hashCode()` consistently (HashSet/Map), or implement `Comparable`/supply a `Comparator` (PriorityQueue/TreeSet) — equal objects must produce the same hash.
- `PriorityQueue` is a min-heap by default: add/poll O(log n), `peek()` O(1) for the min. `ArrayDeque` is O(1) amortized at both ends and faster than `LinkedList` for stack/queue use.
- Fail-fast iterators (`ArrayList`, `HashMap`, `HashSet`) throw `ConcurrentModificationException` when the collection changes during iteration (via the `modCount` counter). Fail-safe iterators (`CopyOnWriteArrayList`, `ConcurrentHashMap`) iterate over a copy and never throw. Safe removal: `iterator.remove()` or `list.removeIf(...)`.
- Exception hierarchy: `Throwable` → `Error` (JVM-level, e.g. `OutOfMemoryError`, `StackOverflowError`; don't catch) and `Exception` → `RuntimeException` (unchecked: NPE, ArrayIndexOutOfBounds, ClassCast, IllegalArgument, Arithmetic) or checked (`IOException`, `SQLException`; compiler requires handling).
- `throw` throws an exception instance inside a method body; `throws` declares checked exceptions a method may throw in its signature. try-with-resources (Java 7+) auto-closes any `AutoCloseable`; multi-catch uses `catch (IOException | SQLException e)`.
- Exception chaining: `throw new ServiceException("msg", e)` preserves the original cause via `getCause()`. Custom exceptions extend `Exception` (checked) or `RuntimeException` (unchecked).
- `finally` always runs, even after a `return`, except on `System.exit()`, a killed thread, or a JVM crash — a `return` inside `finally` overrides the try block's return value.
- Lambda syntax: `(params) -> expression` or `(params) -> { statements; }` — replaces an anonymous class when the interface has exactly ONE abstract method (a "functional interface").
- Core functional interface signatures: `Predicate<T>` `boolean test(T t)`, `Function<T,R>` `R apply(T t)`, `Consumer<T>` `void accept(T t)`, `Supplier<T>` `T get()`, `BiFunction<T,U,R>` `R apply(T t, U u)`, `Runnable` `void run()`, `Callable<V>` `V call() throws Exception` (returns a value and may throw, unlike `Runnable`).
- Method references, 4 types: static `Class::staticMethod` (`Math::abs`), bound instance `instance::method` (`System.out::println`), unbound instance `Class::instanceMethod` (`String::toLowerCase`), constructor `Class::new`.
- Streams are lazy pipelines: source → intermediate ops → terminal op; intermediate ops run only when a terminal op is invoked. Intermediate: `filter`, `map`, `flatMap`, `distinct`, `sorted`, `limit`, `skip`. Terminal: `collect`, `forEach`, `reduce`, `count`, `findFirst`/`findAny` (return `Optional`), `anyMatch`/`allMatch`/`noneMatch` (short-circuit).
- Common collectors: `groupingBy` (with `counting()`/`averagingDouble()` downstream), `partitioningBy` (true/false map), `joining(", ")`, `toMap(keyFn, valueFn)`. `parallelStream()` runs on the ForkJoinPool common pool — good for large CPU-bound work, unsafe with shared mutable state.
- `Optional<T>`: `Optional.of(v)` throws NPE on null, `ofNullable(v)` accepts null, `Optional.empty()` is empty. Consume with `isPresent()`/`ifPresent()`; fallback with `orElse(v)` (eager) vs `orElseGet(supplier)` (lazy); transform with `map`/`filter`/`flatMap`.
- **`var` (Java 10, local variable type inference):** compiler infers the static type from the initializer, so `var list = new ArrayList<String>();` is `ArrayList<String>` and `var` is still fully static typing (`var x = 10; x = "hi";` does not compile). Works for locals, enhanced-for variables (`for (var e : map.entrySet())`), and try-with-resources variables; lambda parameters may use `var` from Java 11.
- **`var` restrictions:** requires an initializer (`var x;` is an error); cannot infer from a bare `null` (`var x = null;` is an error); no array initializer (`var a = {1, 2};` is an error); only for local variables, never fields, method parameters, or method return types; `var` is a reserved type name, not a keyword, so it can still be used as a variable or class name.
- **Text blocks (`"""`, Java 15 standard):** multi-line string literal; the opening `"""` must be followed by a line terminator, and the closing `"""` on its own line adds a trailing `\n`. Replaces messy escaping: `"{\n  \"name\": \"Java\"\n}"` becomes `"""` + raw JSON/HTML lines + `"""`.
- **Text block indentation rules:** the compiler strips incidental leading whitespace common to all lines (the closing `"""` position counts as a line for this), and strips trailing spaces on each line. Use `\s` for an intentional trailing space and `\` at end-of-line to join lines without a newline.
- **Records (Java 16 standard):** `record Point(int x, int y) {}` is a shallow-immutable data carrier; the compiler generates a canonical constructor, `private final` fields, accessors named `x()` / `y()` (not `getX()`), and `equals`, `hashCode`, `toString` (e.g. `Point[x=3, y=4]`). Records implicitly extend `java.lang.Record`, so they cannot extend a class, but they can implement interfaces and be `final` (implicitly); they may have static members and extra non-field methods but no extra instance fields.
- **Compact constructor (record validation):** `record Range(int min, int max) { Range { if (min > max) throw new IllegalArgumentException("min > max"); } }` has no parameter list; the body runs before the implicit field assignments, so you validate or normalize the parameters (reassigning `min = ...` is allowed) and must not write `this.min = ...`, which is a compile error.
- **Custom members on records:** you can override any generated method (`toString`, `equals`, accessors) and add static factories or instance methods; explicit canonical constructor (full parameter list) is the alternative to the compact form when you need full control.
- **Sealed classes (Java 17 standard):** `sealed class Shape permits Circle, Rectangle, Triangle {}` closes the hierarchy so only listed types may extend or implement `Shape`; `permits` may be omitted when the permitted subclasses are in the same compilation unit (file).
- **Permitted subclass modifiers:** every permitted subclass must be `final` (no further extension), `sealed` (itself restricted by its own `permits`), or `non-sealed` (open again for extension); `records` are implicitly final and may also be permitted subclasses.
- **Sealed + switch (Java 21):** because the hierarchy is closed, a pattern `switch` over `Shape` covering `Circle`, `Rectangle`, `Triangle` is exhaustive without `default`; adding a new permitted subtype turns every such switch into a compile error, which is the point of sealing.
- **Pattern matching for switch (Java 21 standard):** `case Type name ->` binds the matched value; `case Integer i when i > 0 -> ...` is a guarded pattern (the `when` clause must be true for the case to match); `case null ->` handles `null` explicitly (without it, switching on `null` throws `NullPointerException`); `case null, default ->` combines both.
- **Switch ordering and dominance:** cases are checked top to bottom and a case dominated by an earlier unguarded pattern is a compile error, so guarded `case Integer i when i > 0` must come before the general `case Integer i`; a `default` is required for a switch on non-sealed types such as `Object` (or other open types) unless every case is covered.
- **Record deconstruction patterns (Java 21):** `case Point(int x, int y) -> x + y;` destructures a record directly in a `switch` or `instanceof`; these nest, so `case Line(Point(var a, var b), Point p)` works and can be guarded with `when`.

- **Q:** Which collections do NOT implement `List`: `Vector`, `Stack`, `ArrayList`, `PriorityQueue`? → `PriorityQueue` (implements `Queue`, not `List`).
  - **Example:** Input: `PriorityQueue<Integer> pq = new PriorityQueue<>(); List<Integer> l = pq;` → Output: `compile error: incompatible types: PriorityQueue cannot be converted to List`.
- **Q:** To use custom objects in a `PriorityQueue`, what interface must the class implement? → `Comparable` (or supply a `Comparator`).
  - **Example:** Input: `class Task implements Comparable<Task>` (with `compareTo` by priority) added to a `PriorityQueue<Task>` → Output: tasks are polled in priority order; without `Comparable` or a `Comparator`, the first `add` throws `ClassCastException`.
- **Q:** Of `ArrayList`, `HashMap`, `Hashtable`, `LinkedList` — which is thread-safe by default? → `Hashtable`.
  - **Example:** Input: two threads calling `put()` on a `Hashtable` vs. a `HashMap` without extra locking → Output: `Hashtable` is safe (its methods are synchronized); `HashMap` may corrupt or lose entries.
- **Q:** What is the "load factor" in a `HashSet`/`HashMap`? → average elements per bucket; resize triggers when actual load exceeds loadFactor × capacity.
  - **Example:** Input: `new HashMap<>(16, 0.75f)` then insert 13 entries → Output: the table resizes from 16 to 32 buckets on the 13th insert, because 16 × 0.75 = 12.
- **Q:** Given a `TreeSet<Integer>`, implement `getJustLarger`/`getJustSmaller`.
  - Key pointer: `ceiling()`/`higher()` for larger, `floor()`/`lower()` for smaller.
  - **Example:** Input: `TreeSet<Integer> ts = {10, 20, 30}`; `getJustLarger(20)` and `getJustSmaller(20)` → Output: strictly greater/less (`higher(20)`/`lower(20)`) gives `30` and `10`; "equal to or just larger/smaller" (`ceiling(20)`/`floor(20)`) gives `20` and `20`. Read the spec carefully — the two pairs differ whenever the queried value is present in the set.
- **Q:** Compare `Vector`, `ArrayList`, `LinkedList`: thread-safety and memory layout.
  - Key pointer: Vector is synchronized (thread-safe), ArrayList is not; both are contiguous-memory, LinkedList is node-based.
  - **Example:** Input: two threads calling `add()` concurrently on a `Vector` vs. an `ArrayList` → Output: `Vector` keeps every element (its methods are synchronized); `ArrayList` can lose elements or throw.
- **Q:** What backs a `HashSet` vs a `TreeSet`? → HashSet: hash table (internally a HashMap); TreeSet: Red-Black Tree.
  - **Example:** Input: `Set<String> hs = new HashSet<>(); hs.add("b"); hs.add("a");` vs `Set<String> ts = new TreeSet<>(); ts.add("b"); ts.add("a");` → Output: `hs` has no guaranteed order (hash-based), while `ts` iterates as `[a, b]` (sorted).
- **Q:** Which of `HashSet`, `ArrayDeque`, `TreeSet`, `Stack` requires elements to implement `Comparable`? → `TreeSet`.
  - **Example:** Input: `TreeSet<Person> ts = new TreeSet<>(); ts.add(new Person("A"));` where `Person` does not implement `Comparable` → Output: `ClassCastException` at runtime; the same `Person` works fine in a `HashSet`.
- **Q:** When overriding `equals()`/`hashCode()` for a class to work correctly in a `HashSet`, what must each check/ensure?
  - Key pointer: `equals()` checks reference/null/class/fields; `hashCode()` must be consistent with `equals()` — violating the contract breaks HashSet/HashMap lookups.
  - **Example:** Input: `class P { String n; }` (no overrides); `set.add(new P("a")); set.contains(new P("a"))` → Output: `false`; after overriding `equals()` and `hashCode()` on `n`, the same check returns `true`.
- **Q:** Implement `Iterable<Integer>`/`Iterator<Integer>` on a linked-list `Node` class to support the enhanced for-loop.
  - **Example:** Input: a list `1 -> 2 -> 3` built from `Node` objects, looped with `for (int v : head)` → Output: prints `1`, `2`, `3` on separate lines.
- **Q:** What is the root interface of the Java Collection Framework? → `Collection` (note: `Map` is a separate hierarchy).
  - **Example:** Input: `Map<String,Integer> m = new HashMap<>(); Collection<Integer> c = m;` → Output: `compile error: HashMap cannot be converted to Collection`; `Map` is not a `Collection`.
- **Q:** Given `Comparator<String> cmp = (s1,s2) -> s2.compareTo(s1); Collections.sort(list, cmp);` — what order results? → descending (reverses natural order).
  - **Example:** Input: `list = [b, a, c]` sorted with `cmp` → Output: `[c, b, a]`.
- **Q:** What does `Collections.synchronizedMap()` do when wrapping a `HashMap`? → returns a thread-safe wrapper synchronizing access (not immutability or speed).
  - **Example:** Input: `Map<String,Integer> sm = Collections.synchronizedMap(new HashMap<>()); sm.put("a", 1);` → Output: `sm.get("a")` returns `1`; the map stays writable, just with synchronized access.
- **Q:** Given `Runnable r = () -> System.out.println(x);` capturing local `int x`, what gets printed when the thread runs? → the captured (effectively-final) value of x.
  - **Example:** Input: `int x = 5; Runnable r = () -> System.out.println(x); new Thread(r).start();` → Output: `5`.
- **Q:** What is the significance of `?` in Java generics? → an unknown type for flexible parameters (e.g. `List<?>`), not nullability.
  - **Example:** Input: `List<?> list = List.of("a", 1); Object first = list.get(0);` → Output: compiles; `list.get(0)` is read as an `Object`, but `list.add("x")` fails to compile.
- **Q:** What does `collect()` do in Java Streams? → terminal operation reducing a stream into a result/collection.
  - **Example:** Input: `Stream.of("a", "bb").map(String::length).collect(Collectors.toList())` → Output: `[1, 2]`.
- **Q:** What is a parallel stream? → elements processed concurrently via multiple threads (ForkJoinPool), not an order-reversing/dedup operation.
  - **Example:** Input: `List.of(1, 2, 3, 4).parallelStream().map(x -> x * 2).collect(Collectors.toList())` → Output: `[2, 4, 6, 8]`, same as the sequential result because `collect` keeps encounter order.
- **Q:** What does `var` infer for `var x = 10; x = "hi";`, and does it compile?
  - Key pointer: `var` is compile-time type inference, not dynamic typing; `x` is `int` for its whole life.
  - **Example:** Input: `var x = 10; x = "hi";` → Output: compile error (incompatible types: String cannot be converted to int).
- **Q:** Which of these declarations with `var` compile: `var a;`, `var b = null;`, `var c = new ArrayList<String>();`?
  - Key pointer: `var` needs an initializer whose type can be inferred; `null` has no type; the `ArrayList` initializer gives `ArrayList<String>`.
  - **Example:** Input: `var a; var b = null; var c = new ArrayList<String>();` → Output: compile errors for `a` (cannot infer type, no initializer) and `b` (cannot infer type, initializer is null); `c` is fine and has type `ArrayList<String>`.
- **Q:** What string does this text block produce?
  - Key pointer: the closing `"""` is on its own line, so there is a trailing newline; trailing spaces on each line are stripped; common leading indentation is removed.
  - **Example:** Input: `String s = """\n        line1  \n        line2\n        """;` → Output: `"line1\nline2\n"` (trailing spaces removed, final newline present).
- **Q:** What does `String s = """\n    a\n    b""";` evaluate to, and why is there no trailing newline?
  - Key pointer: the closing delimiter sits at the end of the last content line, so no line terminator is added after `b`.
  - **Example:** Input: `String s = """\n    a\n    b""";` → Output: `"a\nb"` (no trailing `\n`).
- **Q:** What does this code print: `record P(int x, int y) {}` then `System.out.println(new P(3,4).equals(new P(3,4)) + " " + new P(3,4));`?
  - Key pointer: records get value-based `equals` and a generated `toString` in the form `Name[field=value, ...]`.
  - **Example:** Input: `new P(3,4).equals(new P(3,4))` and `new P(3,4)` printed → Output: `true P[x=3, y=4]`.
- **Q:** What happens when `new Range(5, 1)` runs for `record Range(int min, int max) { Range { if (min > max) throw new IllegalArgumentException("min > max"); } }`?
  - Key pointer: the compact constructor runs before the implicit field assignment, so the validation throws before the object exists.
  - **Example:** Input: `new Range(5, 1)` → Output: `IllegalArgumentException` with message `min > max`; no `Range` object is created.
- **Q:** Does `record P(int x, int y) { P { this.x = 0; } }` compile?
  - Key pointer: in a compact constructor you assign to the parameters (`x = 0;`), never to the fields via `this.`; fields are assigned automatically at the end.
  - **Example:** Input: `record P(int x, int y) { P { this.x = 0; } }` → Output: compile error (cannot assign a value to final variable x); with `P { x = 0; }` it compiles.
- **Q:** Does this compile: `sealed interface Shape permits Circle, Square {}`, `record Circle(double r) implements Shape {}`, `final class Square implements Shape {}`, `class Tri implements Shape {}` (all in one file)?
  - Key pointer: a `permits` clause is a closed list; any type not listed cannot implement the sealed interface.
  - **Example:** Input: the four declarations above → Output: compile error on `Tri` (class is not allowed to extend sealed class/implement sealed interface Shape; it is not in the permits list).
- **Q:** Does `sealed class A permits B {}` with `class B extends A {}` compile?
  - Key pointer: each permitted subclass must be declared `final`, `sealed`, or `non-sealed`; a plain `class` is rejected.
  - **Example:** Input: `sealed class A permits B {} class B extends A {}` → Output: compile error (permitted direct subclass B must be final, sealed, or non-sealed); with `final class B extends A {}` it compiles.
- **Q:** Does this method compile without a `default`: `static double area(Shape s) { return switch (s) { case Circle c -> Math.PI * c.r * c.r; case Square q -> q.side * q.side; }; }` with `Shape` sealed over exactly `Circle` and `Square`?
  - Key pointer: exhaustiveness is checked from the closed sealed hierarchy, so a `default` is unnecessary.
  - **Example:** Input: the method above with `Shape` permitting only `Circle` and `Square` → Output: compiles; if `Triangle` is later added to `permits` without a new case, it becomes a compile error at the switch.
- **Q:** Does this switch compile: `static String f(Object o) { return switch (o) { case Integer i when i > 0 -> "pos"; case Integer i -> "non-pos"; case String s -> "str"; }; }`?
  - Key pointer: `Object` is not sealed, so a switch expression over it must be exhaustive by a `default` (or an unguarded total pattern).
  - **Example:** Input: the method above → Output: compile error (the switch expression does not cover all possible input values); adding `default -> "other";` makes it compile.
- **Q:** What do `f(-3)` and `f(null)` return for `static String f(Object o) { return switch (o) { case Integer i when i > 0 -> "pos"; case Integer i -> "nonpos"; case null -> "null"; default -> "other"; }; }`?
  - Key pointer: guards are tested in order, `case null` is the only way to handle `null` in a pattern switch, and `-3` falls through to the unguarded `Integer` case.
  - **Example:** Input: `f(-3)` and `f(null)` → Output: `"nonpos"` and `"null"`.
- **Q:** Does this switch compile: `switch (o) { case Integer i -> "int"; case Integer i when i > 0 -> "pos"; default -> "other"; }`?
  - Key pointer: an unguarded pattern dominates a later guarded pattern of the same type, which is a compile-time error; the guarded case must come first.
  - **Example:** Input: the switch above → Output: compile error (this case label is dominated by a preceding case label); reordering the two cases makes it compile.

---
- **Q:** What is printed by this code? `int sum = 0; List<Integer> numbers = Arrays.asList(1, 2, 3, 4, 5); numbers.forEach(n -> sum += n); System.out.println(sum);` Options: 15; 5; 0; Compile Error.
  - Key pointer: A lambda may only read local variables that are final or effectively final; `sum += n` assigns to `sum`, so the code does not compile.
  - **Example:** Input: the code above → Output: compile error ("local variables referenced from a lambda expression must be final or effectively final"); a fix is `numbers.stream().mapToInt(Integer::intValue).sum()`.
- **Q:** (Coding) A class `Car` has `int speed`, `int power`, a constructor `Car(int speed, int power)`, and `toString()` returning `[S=<speed>, P=<power>]`. Make `Car` implement `Comparable` so that a car with lower speed is considered smaller, so that a `PriorityQueue<Car>` polls the slowest car first.
  - Key pointer: Declare `Car implements Comparable<Car>` and implement `compareTo(Car o)` as `Integer.compare(this.speed, o.speed)`; the min-heap then orders cars by speed.
  - **Example:** Input: `PriorityQueue<Car> pq = new PriorityQueue<>(); pq.add(new Car(120, 300)); pq.add(new Car(80, 200)); pq.poll();` → Output: `[S=80, P=200]`.

## 24. Multithreading & Concurrency

**Reference:**
- Create a thread: implement `Runnable` (preferred) or extend `Thread`, then call `.start()` (never call `.run()` directly — `start()` spawns a new thread running `run()`, while `run()` executes synchronously on the current thread).
- Thread creation options: extend `Thread` and override `run()`; pass a `Runnable` to `new Thread(task)`; or use `Callable` (its `call()` returns a value and may throw checked exceptions, unlike `Runnable.run()`) wrapped in `FutureTask`.
- `ExecutorService`: `submit()` returns a `Future`; `future.get()` blocks until the result is ready and throws checked exceptions; `future.get(5, TimeUnit.SECONDS)` adds a timeout. `Runnable.run()` returns nothing and can't throw checked exceptions, `Callable.call()` can do both.
- Thread lifecycle: `NEW` (after `new Thread()`) → `RUNNABLE` (after `start()`) → `BLOCKED` (trying to enter a `synchronized` block/method held by another thread; returns to RUNNABLE once acquired) → `WAITING` (indefinitely, after `wait()`/`join()` with no timeout; leaves on notify or join completion) or `TIMED_WAITING` (after `sleep(ms)`/`wait(ms)`/`join(ms)`) → `TERMINATED` (after `run()` returns/throws; cannot restart).
- Synchronization uses monitor locks so only one thread at a time executes a critical section. `synchronized` on an instance method locks on `this`; on a static method locks on the `Class` object (so static and instance synchronized methods don't block each other); on a block, locks on the specified monitor object. Prefer synchronizing the smallest necessary block.
- `count++` is NOT atomic: it's a read-modify-write of three operations, so unsynchronized threads can read the same value and cause a lost update.
- `volatile` guarantees visibility: reads go directly to main memory and writes flush immediately (happens-before), e.g. `private volatile boolean running`. It does NOT guarantee atomicity — `volatile int count; count++;` is still unsafe; use `AtomicInteger.incrementAndGet()` (lock-free, CAS-based) instead. `volatile` = visibility only; `synchronized` = visibility + atomicity via mutual exclusion.
- `wait()`/`notify()`/`notifyAll()` are defined on `Object`, must be called from within a `synchronized` block on that object (else `IllegalMonitorStateException`); `wait()` releases the monitor and suspends the thread, `notify()` wakes one waiting thread, `notifyAll()` wakes all. Always guard `wait()` with a `while` loop (not `if`) to handle spurious wakeups.
- Thread pools reuse threads, avoiding per-task thread-creation cost; `shutdown()` lets ongoing tasks finish, `shutdownNow()` attempts to interrupt them.
- `Executors.newFixedThreadPool(n)`: fixed thread count, bounded concurrency, good for steady CPU/resource-bound work. `newCachedThreadPool()`: grows/shrinks as needed, suited to many short-lived async tasks. `newSingleThreadExecutor()`: serial execution on one thread. `newScheduledThreadPool(n)`: a `ScheduledExecutorService` for delayed/periodic tasks.
- `CompletableFuture.supplyAsync(...)` runs a computation asynchronously (default: common `ForkJoinPool`) without blocking the caller. Chain with `thenApply` (transform), `thenAccept` (consume), `exceptionally` (handle errors). Compose with `allOf(f1,f2)` (wait for all), `thenCombine(other, (a,b)->...)` (merge two independent results), `thenCompose` (chain a dependent async step).
- `CountDownLatch(n)`: threads `await()` until `countDown()` has been called `n` times; single use only. `CyclicBarrier(n, action)`: `n` threads each `await()` and all block until everyone arrives, then proceed together; reusable.
- `Semaphore(n)` limits concurrent access to `n` permits; `acquire()` blocks when none are free, `release()` belongs in `finally` (connection pools, rate limiting). Mutex vs semaphore: a mutex grants exclusive ownership to one thread that must unlock it; a semaphore counts permits and any thread may release one.
- `ConcurrentHashMap` uses fine-grained (per-bucket) locking, preferred over `Hashtable` which synchronizes the whole table; `putIfAbsent()` and `compute()` give atomic check-then-act semantics a separate get+put can't. `CopyOnWriteArrayList` copies its backing array on every write — suits read-heavy, rarely-modified lists; iterators never throw `ConcurrentModificationException`.
- `ReentrantLock` requires explicit `lock()`/`unlock()` (unlock in `finally`); `tryLock(timeout, unit)` lets a thread back off instead of waiting forever. `ReadWriteLock` allows many concurrent readers OR a single exclusive writer.
- Deadlock: threads wait indefinitely for locks held by each other (e.g. Thread1 takes lockA then lockB while Thread2 takes lockB then lockA). Needs all four of: mutual exclusion, hold-and-wait, no preemption, circular wait — breaking any one prevents it. Prevention: consistent lock ordering, avoid nested locks, `tryLock()` with timeout, prefer high-level utilities (`ConcurrentHashMap`, `BlockingQueue`).
- Classic coordination problems (producer-consumer, dining philosophers, H2O, FizzBuzz-style multi-thread ordering) are typically solved with `Semaphore`s or `ReentrantLock`+`Condition`.

- **Q:** Difference in responsibility between `Executor`/`ExecutorService` and the waiting queue in a thread pool?
  - Key pointer: Executor assigns tasks to threads; the waiting queue holds tasks with no available thread yet.
  - **Example:** Input: pool of 2 threads, 3 tasks submitted → Output: tasks 1 and 2 run on the two threads (assigned by the executor); task 3 waits in the queue until a thread frees up.
- **Q:** What does `ExecutorService.submit()` return, and how do you get the result?
  - Key pointer: returns a `Future`; call `.get()` to block and retrieve the value.
  - **Example:** Input: `Future<Integer> f = ex.submit(() -> 6 * 7); f.get();` → Output: `42` (`get()` blocks until the task finishes).
- **Q:** Difference between `Runnable` and `Callable`? → `run()` can't return a value/throw checked exceptions; `call()` can (via `Future`).
  - **Example:** Input: `Callable<Integer> c = () -> 42; ex.submit(c).get();` → Output: `42`; with `Runnable r = () -> 42;` → Output: `compile error`, since `Runnable.run()` returns void.
- **Q:** Can `synchronized` apply to both instance and static methods? → yes; static locks on the Class object, instance locks on `this`.
  - **Example:** Input: `synchronized void inc()` called on `a` and `b`, and `synchronized static void sinc()` called on `a` and `b` from two threads → Output: `a.inc()` and `b.inc()` can run in parallel (different locks); `a.sinc()` and `b.sinc()` cannot (they share the Class lock).
- **Q:** Difference between `Hashtable` and `ConcurrentHashMap`? → Hashtable locks the whole map; ConcurrentHashMap allows concurrent access to different segments.
  - **Example:** Input: thread A calls `put("x", 1)` while thread B calls `get("y")` on the same map → Output: `Hashtable` makes B wait for A's whole-table lock; `ConcurrentHashMap` usually lets both proceed at once.
- **Q:** What algorithm do Atomic types (e.g. `AtomicInteger`) use for lock-free thread safety? → Compare-And-Swap (CAS).
  - **Example:** Input: `AtomicInteger c = new AtomicInteger(5); c.compareAndSet(5, 6); c.compareAndSet(5, 7);` → Output: first call returns `true` and `c` becomes `6`; second returns `false` and `c` stays `6`.
- **Q:** Class with `synchronized static fun1()`, `synchronized fun2()`, non-synchronized `fun3()` — for two objects obj1/obj2, which calls can't run concurrently?
  - Key pointer: `obj1.fun1()` and `obj2.fun1()` can't run concurrently (static lock is shared); instance-synchronized calls lock per-object.
  - **Example:** Input: thread 1 runs `obj1.fun1()` while thread 2 runs `obj2.fun1()` → Output: they cannot run concurrently (shared Class lock); `obj1.fun2()` and `obj2.fun2()` can run concurrently, and `fun3()` is never blocked.
- **Q:** Are `Hashtable`/`HashMap` and `StringBuilder`/`StringBuffer` thread-safe by default? → Hashtable and StringBuffer are; HashMap and StringBuilder are not.
  - **Example:** Input: two threads appending to a shared `StringBuffer` vs. a shared `StringBuilder` → Output: `StringBuffer` appends are synchronized and safe; `StringBuilder` may lose appends.
- **Q:** What is a mutex used for, and how does it differ from a semaphore?
  - Key pointer: mutex allows exactly 1 thread into the critical section; a semaphore can allow multiple, based on permit count.
  - **Example:** Input: `Semaphore s = new Semaphore(3);` vs. `Semaphore m = new Semaphore(1);` → Output: up to 3 threads can hold permits from `s` at once, while `m` lets only one thread into the critical section (acts as a mutex).
- **Q:** Which Semaphore method blocks — `acquire()` or `release()`? → `acquire()` (when count is 0); `release()` never blocks.
  - **Example:** Input: `Semaphore s = new Semaphore(0); s.acquire();` in one thread → Output: the thread blocks until another thread calls `s.release()`; `release()` itself never blocks.
- **Q:** If a Semaphore's permit value is 0, what happens on `acquire()`? → the thread blocks until a permit is available.
  - **Example:** Input: `Semaphore s = new Semaphore(0);` thread A calls `s.acquire()`, then thread B calls `s.release()` → Output: A stays blocked until B's `release()`, then proceeds.
- **Q:** In a correctly implemented producer-consumer with two semaphores, how should critical sections start/end?
  - Key pointer: producer acquires its own semaphore, releases the consumer's (and vice versa) — hands off control.
  - **Example:** Input: buffer size 2, `empty = Semaphore(2)`, `full = Semaphore(0)`; producer makes 3 items → Output: the producer blocks after 2 items until the consumer takes one; all 3 items are consumed in order.
- **Q:** (Coding) Design `first()`/`second()`/`third()` methods called by 3 threads so `second()` only runs after `first()`, `third()` only after `second()`.
  - Key pointer: two semaphores initialized to 0; each method releases the next method's semaphore after running.
  - **Example:** Input: threads call `third()`, `second()`, `first()` in that order → Output: printed order is `first`, `second`, `third`.
- **Q:** (Coding) Design `foo()`/`bar()` methods on two threads so output is always "foobar" repeated n times.
  - Key pointer: two semaphores, one init to 1 ("foo's turn"), one to 0.
  - **Example:** Input: `n = 2` → Output: `foobarfoobar`.
- **Q:** (Coding) Design the H2O barrier problem (2 hydrogen + 1 oxygen threads pass in complete groups).
  - Key pointer: counting semaphore for hydrogen (permits=2) plus a mechanism pairing exactly 2 H with 1 O.
  - **Example:** Input: arrival order H, O, H → Output: the O waits until the second H arrives, then one H2O is released as a complete group.
- **Q:** (Coding) Design `ZeroEvenOdd` — three threads cooperatively print "0102030405...".
  - Key pointer: needs a 3-way handoff since zero() must run before every even/odd call.
  - **Example:** Input: `n = 3` → Output: `010203`.
- **Q:** What is a thread pool, and what is `join()` used for?
  - Key pointer: `join()` makes the calling thread wait until the target thread finishes.
  - **Example:** Input: `Thread t = new Thread(task); t.start(); t.join(); System.out.println("after");` → Output: `after` prints only once `task` has finished.
- **Q:** Difference between concurrency and parallelism?
  - Key pointer: concurrency = interleaved progress (possibly one core); parallelism = simultaneous execution on multiple cores.
  - **Example:** Input: two threads on a 1-core CPU vs. a 2-core CPU → Output: on 1 core they interleave (concurrent, not parallel); on 2 cores they run simultaneously (parallel).
- **Q:** What role does the Banker's Algorithm play in deadlock prevention?
  - Key pointer: allocates resources only if the result is a "safe sequence," avoiding unsafe states.
  - **Example:** Input: 10 units total, A holds 5 (max 8), B holds 2 (max 4), 3 free → Output: request granted, because the safe sequence `<B, A>` exists (B finishes and releases 4, then A can finish).
- **Q:** Why use a `while` loop (not `if`) around `wait()` in producer-consumer code? → guards against spurious wakeups.
  - **Example:** Input: `if (queue.isEmpty()) wait();` vs. `while (queue.isEmpty()) wait();` after a spurious wakeup on an empty queue → Output: the `if` version takes an item from an empty queue; the `while` version re-checks, waits again.
- **Q:** Which class defines `wait()`/`notify()`/`notifyAll()`? → `Object` (any object can be a monitor).
  - **Example:** Input: `Object lock = new Object(); synchronized (lock) { lock.wait(); }` → Output: compiles and blocks until `lock.notify()`; `wait()` is inherited from `Object`.
- **Q:** What ordering/visibility guarantee does `volatile` provide? → guarantees visibility of the latest value across threads, NOT a general reordering barrier, and does NOT fix race conditions in compound operations.
  - **Example:** Input: `volatile boolean stop;` set to `true` by thread A, and thread B loops `while (!stop) {}` → Output: B sees the update and exits; but `volatile int c` with `c++` from two threads can still lose updates.
- **Q:** What does "concurrent" mean for `ConcurrentHashMap`? → multiple threads can access/modify simultaneously, thread-safely, with better throughput than full synchronization.
  - **Example:** Input: 10 threads each calling `chm.merge("k", 1, Integer::sum)` 1000 times → Output: `10000`, with no lost updates.
- **Q:** What advantage does `ReentrantLock` have over `synchronized`? → finer control (tryLock, timed/interruptible lock, fairness policy).
  - **Example:** Input: `lock.tryLock(1, TimeUnit.SECONDS)` while another thread holds the lock → Output: returns `false` after 1 second instead of blocking forever; `synchronized` has no such option.
- **Q:** Why are `synchronized` blocks more efficient than synchronizing an entire method? → lock only the critical section.
  - **Example:** Input: a method doing 100 ms of I/O and then one shared-counter update → Output: wrapping only the update lets other threads run the I/O in parallel.
- **Q:** What does `ConcurrentHashMap.compute(key, fn)` do? → atomically computes and stores a new value, handling the absent-key case itself.
  - **Example:** Input: `chm.compute("a", (k, v) -> v == null ? 1 : v + 1)` called twice on an empty map → Output: `a` maps to `1` after the first call and `2` after the second.
- **Q:** Which method inserts into a `ConcurrentHashMap` only if the key is absent? → `putIfAbsent()`, not `put()`.
  - **Example:** Input: `chm.putIfAbsent("a", 1); chm.putIfAbsent("a", 2);` → Output: the map holds `a=1`; the second call does not overwrite.
- **Q:** Advantage of `Executors.newCachedThreadPool()`? → dynamically creates/reuses threads, good for short bursty tasks.
  - **Example:** Input: 3 short tasks submitted in quick succession → Output: up to 3 threads are created as needed, and idle threads are reused for later tasks.
- **Q:** What does `Future.get()` do? → blocks until the task completes, then returns the result (or throws).
  - **Example:** Input: `Future<String> f = ex.submit(() -> { Thread.sleep(1000); return "done"; }); f.get();` → Output: the caller blocks about 1 second, then gets `"done"`.
- **Q:** List the `Thread.State` values. → NEW, RUNNABLE, BLOCKED, WAITING, TIMED_WAITING, TERMINATED.
  - **Example:** Input: `Thread t = new Thread(r); t.getState();` before `start()`, and again after `r` finishes → Output: `NEW`, then `TERMINATED`.
- **Q:** What does the BLOCKED state mean specifically? → waiting to acquire a lock held by another thread (vs WAITING, which waits for a signal).
  - **Example:** Input: thread A sleeps inside a `synchronized` block; thread B tries to enter the same block → Output: B is `BLOCKED` (waiting for the lock); a thread inside `wait()` would be `WAITING`.
- **Q:** Which `ExecutorService` method schedules a task after a delay? → `schedule()` on a `ScheduledExecutorService`.
  - **Example:** Input: `ses.schedule(task, 5, TimeUnit.SECONDS);` → Output: `task` runs once, about 5 seconds after scheduling.
- **Q:** If a thread pool of size 10 gets 100 submitted jobs, what happens to the other 90? → they're queued, not dropped or auto-scaled.
  - **Example:** Input: fixed pool of 10 threads, 100 jobs submitted → Output: 10 jobs run at once; the other 90 wait in the queue and none are dropped.
- **Q:** True/false: a `Future` is returned only once a job has started; `Future.get()` blocks until the job finishes.
  - Key pointer: first is false (Future returns immediately on submit, even before execution starts); second is true.
  - **Example:** Input: `Future<?> f = ex.submit(task);` immediately after submitting → Output: `f` is returned at once, possibly before `task` starts; `f.get()` then blocks until `task` completes.
- **Q:** What is the output of a `Thread` subclass printing `getId()+" Value "+i` from two started threads t1/t2?
  - Key pointer: interleaving order is non-deterministic across threads (each thread's own output stays sequential).
  - **Example:** Input: thread 13 and thread 14 each print values 1 to 3 → Output: one run may print `13 Value 1, 14 Value 1, 13 Value 2, ...` and another `13 Value 1, 13 Value 2, 14 Value 1, ...`; each thread's own lines stay in order.
- **Q:** Can two threads of the same process access each other's stack data? Global/heap data?
  - Key pointer: threads share heap/global data but each has a private stack.
  - **Example:** Input: thread A has a local `int n` in `run()` and puts `int[] shared` in a static field that thread B reads → Output: B cannot read A's local `n`, but can read and modify `shared` through the heap reference.
- **Q:** Does multithreading require multiple CPU cores? → No — it can time-slice on one core (concurrent, not necessarily parallel).
  - **Example:** Input: 4 threads on a single-core CPU → Output: all 4 make progress via time-slicing; no multiple cores are required.
- **Q:** What interface/method defines code a thread will run? → `Runnable`'s `run()` method (started via `.start()`, not called directly).
  - **Example:** Input: `class Task implements Runnable { public void run() { System.out.println("hi"); } }` with `new Thread(new Task()).start();` → Output: `hi` prints on the new thread; `new Task().run();` would print on the calling thread instead.
- **Q:** What is the correct way to get the current thread's name? → `Thread.currentThread().getName()`.
  - **Example:** Input: `System.out.println(Thread.currentThread().getName());` in `main` → Output: `main`.

---
- **Q:** Write code for a Backend LLD thread exercise: (1) a class `Client` whose main method prints `I am the main class`; (2) `Client` creates a new thread that invokes code in a class `Adder`, which prints `I am the Adder class`; (3) `Client` creates another new thread that invokes code in a class `Subtractor`, which prints `I am the Subtractor class`. Use the `ScalerThread` class to create the threads.
  - Key pointer: each worker class provides the code to run in `run()`; the client must call `start()` on a new thread object (not `run()`), so the worker code executes on its own thread.
  - **Example:** Input: running `Client.main` → Output: `I am the main class` on the main thread, plus `I am the Adder class` and `I am the Subtractor class` printed from the two new threads (these two lines may appear in either order).
- **Q:** Create a public class `Counter` with: a single private `int count` field; a single public constructor taking an integer that sets `count`; and three public methods, each declared `synchronized`: `void incValue(int offset)` (increments count by offset), `int getValue()` (returns count), and `void decValue(int offset)` (decrements count by offset).
  - Key pointer: all three methods must synchronize on the same object monitor, so each read-modify-write of `count` is atomic across threads; `getValue()` is synchronized too so readers see a consistent value.
  - **Example:** Input: `Counter c = new Counter(5); c.incValue(3); c.decValue(2);` → Output: `c.getValue()` returns `6` (illustrative; the screenshot shows the spec without sample I/O).
- **Q:** In the context of multithreading, what is a thread pool? Options: A collection of threads waiting for execution; A mechanism to synchronize access to shared resources; A set of threads that share the same priority; A group of threads that are reused to perform tasks.
  - Key pointer: A thread pool keeps a bounded set of worker threads that are reused across many tasks instead of creating a new thread per task.
  - **Example:** Input: `ExecutorService pool = Executors.newFixedThreadPool(2);` then 5 tasks are submitted → Output: the same 2 worker threads run all 5 tasks; no new thread is created per task.
- **Q:** What is the main purpose of the Java Executor framework? Options: To define and execute parallel streams; To manage and control the lifecycle of threads; To handle exceptions in multithreaded programs; To create and manage thread pools for concurrent execution.
  - Key pointer: The Executor framework (`Executor`, `ExecutorService`, `Executors`) separates task submission from thread management by creating and managing thread pools that run submitted tasks concurrently.
  - **Example:** Input: `ExecutorService ex = Executors.newFixedThreadPool(4); ex.submit(task);` → Output: `task` runs on one of the 4 pooled threads, and the caller never creates a `Thread` directly.
- **Q:** Thread A acquires a semaphore created with an initial count of 1, and then Thread B tries to acquire the same semaphore. What happens? Options: Thread B is blocked until Thread A releases the semaphore; Thread B immediately acquires it and invalidates A's acquisition; Both threads can hold it simultaneously; An exception is thrown.
  - Key pointer: After A's `acquire()` the permit count is 0, so B's `acquire()` blocks until A calls `release()`.
  - **Example:** Input: `Semaphore s = new Semaphore(1);` thread A runs `s.acquire()`, then thread B runs `s.acquire()` → Output: B waits, and proceeds only after A runs `s.release()`.
- **Q:** A `SharedBuffer` has a `LinkedList<Integer> buffer`, an `int capacity`, a `synchronized produce(int item)` that loops `while (buffer.size() == capacity) wait();` then adds the item and calls `notify()`, and a `synchronized int consume()` that loops `while (buffer.isEmpty()) wait();` then removes the head, calls `notify()` and returns it. In `main`, `SharedBuffer sharedBuffer = new SharedBuffer(5);` runs `new Thread(() -> { for (int i = 1; i <= 10; i++) sharedBuffer.produce(i); }).start();`. What does this line do?
  - Key pointer: It starts a producer thread that calls `produce(1)` through `produce(10)` concurrently with the main thread; the first five calls store items immediately, and the sixth call blocks in `wait()` until a consumer removes an item.
  - **Example:** Input: capacity 5 and no consumer running → Output: items 1 to 5 are stored, the producer sits in `wait()` at `produce(6)`, and items 7 to 10 are not added until a `consume()` call frees a slot.
- **Q:** Consider the statements about a Semaphore: (1) If the semaphore value is greater than 0, `acquire()` reduces the number of permits by 1 and lets the thread enter the critical section. (2) If the semaphore value is 0, `acquire()` blocks the thread. Which is correct? Options: Only 1 is true; Only 2 is true; Both 1 and 2 are true; Both 1 and 2 are false.
  - Key pointer: Both statements describe standard semaphore behaviour: `acquire()` decrements a positive permit count and blocks when the count is zero.
  - **Example:** Input: `Semaphore s = new Semaphore(2); s.acquire(); s.acquire();` → Output: the count goes 2 → 1 → 0; a third `s.acquire()` blocks until another thread calls `release()`.
- **Q:** Consider the statements: (1) The release method of a Semaphore increases the number of threads allowed in the critical section by 1. (2) If the semaphore value is 0, the release method blocks the thread. Which is correct? Options: Only 1 is true; Only 2 is true; Both 1 and 2 are true; Both 1 and 2 are false.
  - Key pointer: Only 1 is true; `release()` adds a permit, and it never blocks the calling thread.
  - **Example:** Input: `Semaphore s = new Semaphore(0); s.release();` → Output: returns immediately and the permit count becomes 1, so one waiting `acquire()` can now proceed.
- **Q:** Consider the statements about Semaphores: (1) Semaphores can allow multiple threads in the critical section simultaneously. (2) The acquire method of a semaphore blocks if the value of the semaphore is 0. Which is correct? Options: Only 1 is correct; Only 2 is correct; Both 1 and 2 are false; Both 1 and 2 are true.
  - Key pointer: Both are true; a semaphore with n permits lets up to n threads hold permits at once, and `acquire()` blocks when no permits remain.
  - **Example:** Input: `Semaphore s = new Semaphore(2);` with three threads calling `s.acquire()` → Output: two threads enter together; the third blocks until one of them calls `s.release()`.

## 25. JVM Architecture & Memory Model

**Reference:**
- The JVM loads, verifies, and executes bytecode, which is what gives Java its platform independence.
- **Method Area (Metaspace):** stores class metadata, `static` variables, and the constant pool; shared by all threads; `OutOfMemoryError` if too many classes are loaded.
- **Heap:** stores all objects and instance variables; shared by all threads; the GC runs here and it is divided into Young and Old Generation.
- **Stack:** per-thread; holds method frames (local variables, operand stack, references); `StackOverflowError` on deep recursion.
- **PC Register:** per-thread; holds the address of the current bytecode instruction; undefined for native methods.
- **Native Method Stack:** per-thread; used for native (C/C++) method calls, i.e. JNI.
- **Young Generation:** holds newly created objects; divided into Eden plus two Survivor spaces (`S0`, `S1`).
- **Old (Tenured) Generation:** holds long-lived objects that survive multiple GC cycles.
- **Minor GC** cleans the Young Generation and is fast; **Major/Full GC** cleans the Old Generation and is slower.
- **Object creation for `Car car = new Car();`:** (1) load `Car.class` into the Method Area if not already present, (2) allocate memory on the Heap (usually Eden), (3) default-initialize fields (`int`→`0`, `boolean`→`false`, object references→`null`), (4) run the constructor, (5) assign the reference so the `car` variable on the Stack points to the Heap object.
- An object is GC-eligible when no live reference points to it.
- G1GC (default since Java 9) divides the heap into regions, handles both Young and Old Generation, and aims for predictable pause times.
- `System.gc()` is only a hint; the JVM decides when GC actually runs.
- `main()` is `static` so the JVM can call `ClassName.main(args)` without creating an object first.
- In `public static void main(String[] args)`: `public` makes it accessible to the JVM outside the package, `static` means no object is needed, `void` means nothing is returned to the JVM, and `String[] args` carries command-line arguments.
- Naming conventions: keywords are lowercase (`class`, `if`, `return`); class and interface names are PascalCase (`OrderService`, `Runnable`); method and variable names are camelCase (`calculateTotal()`, `userName`); constants are UPPER_SNAKE_CASE (`MAX_VALUE`); package names are all lowercase with dots (`com.company.project`).

- **Q:** Which JVM memory areas are shared among all threads, and which are per-thread?
  - **Example:** Input: `Method Area, Heap, Stack, PC Register, Native Method Stack` → Output: shared: `Method Area`, `Heap`; per-thread: `Stack`, `PC Register`, `Native Method Stack`.
- **Q:** Where do static variables and class metadata live, and what error appears when too many classes are loaded?
  - Key pointer: `static` fields are not stored in the Heap with the objects; they live in the Method Area (Metaspace) alongside the constant pool.
  - **Example:** Input: `class A { static int count = 0; }` → Output: `count` is stored in the Method Area; loading too many classes → `java.lang.OutOfMemoryError: Metaspace`.
- **Q:** Where does an object live, and where does a reference to that object live?
  - **Example:** Input: `void f() { Car c = new Car(); }` → Output: the `Car` object lives on the Heap; the reference `c` lives in the Stack frame of `f()`.
- **Q:** What does the Stack store, and what error results from unbounded recursion?
  - **Example:** Input: `static void f() { f(); }` called as `f();` from `main` → Output: `java.lang.StackOverflowError`.
- **Q:** What does the PC Register hold, and what is its value while a native method runs?
  - **Example:** Input: a thread executing `int x = a + b;` → Output: the PC Register holds the address of the current bytecode instruction; during a native method it is undefined.
- **Q:** What is the Native Method Stack used for, and which technology relies on it?
  - **Example:** Input: `native void log();` declared in a Java class and invoked → Output: the call runs through the Native Method Stack via JNI into C/C++ code.
- **Q:** What are the parts of the Young Generation, and where is a newly created object usually allocated?
  - **Example:** Input: `Car c = new Car();` executed in a fresh program → Output: the Young Generation is Eden plus `S0` and `S1`; the new `Car` object is usually allocated in Eden.
- **Q:** What does the Young Generation hold versus the Old Generation, and which GC cleans each?
  - **Example:** Input: a temporary `Car` created in a loop and dropped at once, versus a `Car` held by a long-lived object across many GC cycles → Output: the temporary one is in the Young Generation (Minor GC); the long-lived one ends up in the Old Generation (Major/Full GC).
- **Q:** What are the five steps of `Car car = new Car();`, in order?
  - **Example:** Input: `Car car = new Car();` → Output: (1) load `Car.class` into the Method Area if absent, (2) allocate memory on the Heap, (3) default-initialize fields, (4) run the constructor, (5) assign the reference `car` on the Stack.
- **Q:** What values do fields hold before the constructor body runs?
  - Key pointer: default initialization (step 3) happens before the constructor (step 4), so fields already hold their defaults when the constructor body starts.
  - **Example:** Input: `class Car { int year; boolean sold; String model; Car() { System.out.println(year + " " + sold + " " + model); } }` followed by `new Car();` → Output: `0 false null`.
- **Q:** When does an object become eligible for garbage collection?
  - **Example:** Input: `Car c = new Car(); c = null;` → Output: the `Car` object is GC-eligible after `c = null`, because no live reference points to it.
- **Q:** What does G1GC do, and since which Java version is it the default collector?
  - **Example:** Input: running a Java 11 program with no GC flag set → Output: G1GC is used; it splits the heap into regions covering both Young and Old Generation and aims for predictable pause times.
- **Q:** Is a call to `System.gc()` a guarantee that garbage collection runs?
  - **Example:** Input: `System.gc();` → Output: no guarantee; it is only a hint, and the JVM decides whether and when GC actually runs.
- **Q:** Why must `main()` be `static`?
  - Key pointer: a non-static `main` is not a compile error; the Java launcher rejects it at runtime because it cannot call the method without an object.
  - **Example:** Input: `class App { void main(String[] args) {} }` run with `java App` → Output: launcher error `Main method is not static in class App`.
- **Q:** What does each keyword in `public static void main(String[] args)` mean, and what is the value of `args` for a given run?
  - **Example:** Input: `java App x y` → Output: `args.length` is `2` and `args[0]` is `"x"`; `public` = accessible to the JVM outside the package, `static` = no object needed, `void` = nothing returned.
- **Q:** What naming convention applies to class and interface names?
  - **Example:** Input: `class order_service {}` → Output: compiles, but violates the convention; the expected PascalCase name is `OrderService`.
- **Q:** What naming conventions apply to method names, variable names, and constants?
  - **Example:** Input: `static final int max_retries = 3;` → Output: compiles, but the constant should follow UPPER_SNAKE_CASE, i.e. `MAX_RETRIES`; method and variable names should be camelCase, e.g. `calculateTotal()`.
- **Q:** What naming convention applies to package names, and how are keywords written?
  - **Example:** Input: `package MyCompany.Utils;` → Output: compiles, but violates the convention; the expected form is all lowercase with dots, e.g. `com.mycompany.utils`.

---

## 26. Exception Handling

**Reference:**
- The throwable hierarchy starts at `Throwable`, whose two direct subclasses are `Error` and `Exception`.
- `Error` covers JVM-level failures such as `OutOfMemoryError` and `StackOverflowError`; application code should not catch it.
- `Exception` is the branch for conditions a program can reasonably handle; `RuntimeException` is a subclass of `Exception` and is the root of all unchecked exceptions.
- Unchecked exceptions (subclasses of `RuntimeException`) include `NullPointerException`, `ArrayIndexOutOfBoundsException`, `ClassCastException`, `IllegalArgumentException`, and `ArithmeticException`; the compiler does not require handling them.
- Checked exceptions are subclasses of `Exception` that are not `RuntimeException`, such as `IOException`, `SQLException`, and `ParseException`; the compiler requires a `try`/`catch` or a `throws` declaration.
- `throw` is a statement inside a method body that throws one exception instance, e.g. `throw new IllegalArgumentException("Age cannot be negative")`.
- `throws` sits in the method signature and declares which checked or unchecked exceptions the method may throw; it throws nothing by itself.
- try-with-resources (Java 7+) requires each resource to implement `AutoCloseable`; `close()` is called automatically, replacing the manual `finally { if (br != null) br.close(); }` pattern.
- Multi-catch (Java 7+) uses `catch (IOException | SQLException e)` to handle several types in one block.
- Exception chaining wraps a lower-level exception with `new ServiceException("DB operation failed", e)`, and `getCause()` returns the original `SQLException` later.
- A custom checked exception extends `Exception` (e.g. `InsufficientFundsException` storing an `amount` field with a `getAmount()` getter).
- A custom unchecked exception extends `RuntimeException` and should offer a `(String message, Throwable cause)` constructor that calls `super(message, cause)` so the original cause is kept.
- `finally` always executes, whether an exception was thrown or caught, and runs before the method returns from the `try`.
- `finally` is skipped only if the JVM exits via `System.exit()`, the thread is killed, or the JVM crashes.
- A `return` inside `finally` overrides the `try` block's return value, so `try { return 1; } finally { return 2; }` returns `2`; the source flags this as dangerous.

- **Q:** Name the root class of the throwable hierarchy and its two direct subclasses. Which one should application code never catch, and why?
  - Key pointer: `Error` (e.g. `OutOfMemoryError`, `StackOverflowError`) signals JVM-level problems, not recoverable application conditions.
  - **Example:** Input: `System.out.println(Error.class.getSuperclass().getName() + " " + Exception.class.getSuperclass().getName());` → Output: `java.lang.Throwable java.lang.Throwable`
- **Q:** What is the direct superclass of `RuntimeException`, and what does that imply for whether it is checked?
  - Key pointer: `RuntimeException` extends `Exception`, not `Error`, but its subclasses are exempt from the compiler's handle-or-declare rule.
  - **Example:** Input: `System.out.println(RuntimeException.class.getSuperclass().getName());` → Output: `java.lang.Exception`
- **Q:** Classify `NullPointerException`, `IOException`, and `ArithmeticException` as checked or unchecked.
  - **Example:** Input: `NullPointerException, IOException, ArithmeticException` → Output: `unchecked, checked, unchecked`
- **Q:** What exception is thrown by this code, and is it checked? Input: `int[] a = new int[2]; a[5] = 1;`
  - Key pointer: this is an unchecked exception, so the code compiles without a `try` or `throws`.
  - **Example:** Input: `int[] a = new int[2]; a[5] = 1;` → Output: `ArrayIndexOutOfBoundsException` (unchecked, compiles without handling)
- **Q:** Does this method compile? `void read() { new FileReader("a.txt"); }`
  - Key pointer: `FileReader` throws the checked `FileNotFoundException` (a subclass of `IOException`), so the method must catch it or declare it with `throws`.
  - **Example:** Input: `void read() { new FileReader("a.txt"); }` → Output: compile error: unreported exception `FileNotFoundException`; must be caught or declared to be thrown
- **Q:** Given `void checkAge(int age) throws IllegalArgumentException { if (age < 0) throw new IllegalArgumentException("Age cannot be negative"); }`, what happens when `checkAge(-5)` is called with no handler?
  - Key pointer: `throws` in the signature does not throw anything; the exception is only raised by the `throw` statement in the body.
  - **Example:** Input: `checkAge(-5);` → Output: uncaught `java.lang.IllegalArgumentException: Age cannot be negative`
- **Q:** What interface must a resource implement to be used in a try-with-resources statement, and which manual code does it replace?
  - **Example:** Input: `class R {} try (R r = new R()) { }` → Output: compile error (`R` does not implement `AutoCloseable`)
- **Q:** In a try-with-resources statement with a catch clause, when is the resource closed relative to the catch block?
  - Key pointer: the resource's `close()` runs automatically before the `catch` block executes, so no `finally` is needed for it.
  - **Example:** Input: `try (R r = new R()) { System.out.print("body "); throw new IOException(); } catch (IOException e) { System.out.print("catch"); }` (where `R.close()` prints `close `) → Output: `body close catch`
- **Q:** Why is `catch (IOException | Exception e)` rejected by the compiler, and what does the multi-catch syntax require of its alternatives?
  - Key pointer: alternatives in a multi-catch cannot be subclasses of one another, because `IOException` is already a subtype of `Exception`.
  - **Example:** Input: `try { } catch (IOException | Exception e) { }` → Output: compile error (alternative `IOException` is a subclass of `Exception`)
- **Q:** Given a custom `ServiceException(String, Throwable)` constructor, what does the following print? Input: `try { throw new SQLException("conn lost"); } catch (SQLException e) { throw new ServiceException("DB operation failed", e); }` followed by a caller that catches `ServiceException` as `s` and prints `s.getCause().getMessage()`.
  - Key pointer: the original exception is preserved as the cause and retrieved with `getCause()`; the wrapper's own message is `DB operation failed`.
  - **Example:** Input: `s.getCause().getMessage()` (where `s` wraps `new SQLException("conn lost")`) → Output: `conn lost`
- **Q:** Which superclass makes `InsufficientFundsException` a checked exception, and what does `getAmount()` return for `new InsufficientFundsException(25.5)`?
  - **Example:** Input: `new InsufficientFundsException(25.5).getAmount()` → Output: `25.5` (the class extends `Exception`, so it is checked)
- **Q:** Why should a custom unchecked exception such as `InvalidOrderException extends RuntimeException` include a `(String message, Throwable cause)` constructor?
  - Key pointer: without it, there is no way to pass the original cause up to `RuntimeException`'s `super(message, cause)` constructor, so the chain is lost when wrapping.
  - **Example:** Input: `try { throw new InvalidOrderException("bad", new SQLException("x")); } catch (InvalidOrderException e) { System.out.println(e.getCause().getMessage()); }` → Output: `x`
- **Q:** Does `finally` run when an exception propagates out of the `try` block with no catch clause? What is printed by the following code?
  - **Example:** Input: `try { throw new RuntimeException("boom"); } finally { System.out.println("cleanup"); }` → Output: `cleanup`, then the `RuntimeException` propagates uncaught
- **Q:** What does this method print, and what does it return?
  - Key pointer: `finally` runs after the `return` expression is evaluated but before control leaves the method, so its output appears before the call completes.
  - **Example:** Input: `static int f() { try { return 1; } finally { System.out.println("finally"); } }` then `f()` → Output: prints `finally`, returns `1`
- **Q:** What value does this method return, and what happens to the `try` block's return value?
  - Key pointer: a `return` in `finally` overrides the value from the `try` block, and it also discards any exception that was propagating.
  - **Example:** Input: `static int f() { try { return 1; } finally { return 2; } }` then `f()` → Output: `2`
- **Q:** Does the `finally` block run in this code? Input: `try { System.exit(0); } finally { System.out.println("x"); }`
  - Key pointer: `finally` is skipped when the JVM exits through `System.exit()`, a killed thread, or a JVM crash, so nothing is printed here.
  - **Example:** Input: `try { System.exit(0); } finally { System.out.println("x"); }` → Output: (nothing printed)
- **Q:** What does this code print when the checked exception is caught by a matching catch clause? Input: `try { throw new IOException(); } catch (IOException e) { System.out.print("A"); } finally { System.out.print("B"); }`
  - Key pointer: `finally` runs whether the exception was caught or not, so the catch output comes before the finally output.
  - **Example:** Input: `try { throw new IOException(); } catch (IOException e) { System.out.print("A"); } finally { System.out.print("B"); }` → Output: `AB`

---
- **Q:** Which exception is thrown when the Java Virtual Machine runs out of memory? Options: MemoryFullException; MemoryOutOfBoundsException; OutOfMemoryError; MemoryError.
  - Key pointer: `OutOfMemoryError` is a subclass of `Error` (not `Exception`) and is the only one of these names that exists in the standard library.
  - **Example:** Input: a loop that keeps adding new objects to a `List` until the heap is full → Output: `java.lang.OutOfMemoryError: Java heap space`.

## 27. Design Patterns

**Reference:**
- **Creational patterns** (Singleton, Factory, Builder) control how objects are created; **Structural patterns** (Decorator, Proxy, Adapter) control how classes and objects are composed; **Behavioral patterns** (Strategy, Observer, Template Method) control how objects collaborate and distribute behavior.
- **Singleton** (Creational) guarantees one instance per JVM and exposes it through a global access point, typically a `static getInstance()` method backed by a `private` constructor.
- **Eager Singleton** creates the instance at class-loading time with `private static final EagerSingleton INSTANCE = new EagerSingleton();`, which is simple and thread-safe but wastes memory if the instance is never used.
- **Double-Checked Locking** uses a `private static volatile` field, a null check outside `synchronized (LazySingleton.class)`, and a second null check inside the block; `volatile` prevents other threads from seeing a reference to a partially constructed object.
- **Enum Singleton** is declared as `enum DatabaseConnection { INSTANCE; }`; the JVM creates each constant once, it is thread-safe without `synchronized`, serialization returns the existing constant, and reflection cannot create a second enum instance.
- **Factory** (Creational) replaces direct `new ConcreteClass()` calls with a method that returns an interface type, so callers depend only on the abstraction and implementations can change without touching client code.
- **Enum-based Factory** declares one enum constant per product type, overrides an `abstract` factory method in each constant body, and selects the product with `valueOf(name.toUpperCase())`, which throws `IllegalArgumentException` for unknown names.
- **Builder** (Creational) solves telescoping constructors by letting a static nested `Builder` set optional fields through chained methods that `return this`, then call `build()` to construct an immutable object through a `private` constructor.
- **Builder vs Factory**: Factory chooses which concrete type to create and returns it in one call from a few parameters; Builder assembles one complex object step by step, with many optional parts and a final `build()` that can validate the state.
- **Strategy** (Behavioral) encapsulates interchangeable algorithms behind one interface (e.g., `PaymentStrategy`); the context holds a reference and swaps it at runtime through a setter, so the algorithm varies independently of the client.
- **Observer** (Behavioral) defines a one-to-many dependency in which a Subject exposes `registerObserver`, `removeObserver` and `notifyObservers`, and every registered Observer's `update` is called automatically when the subject's state changes.
- **Observer in the JDK**: `java.util.EventListener` subtypes such as `ActionListener` implement it, while `java.util.Observable` is deprecated since Java 9; reactive libraries such as RxJava and Project Reactor are built on the same idea.
- **Template Method** (Behavioral) puts the algorithm skeleton in an abstract class as a `public final` method, so subclasses cannot reorder steps, while `protected abstract` steps must be implemented and `protected` hook methods carry default implementations that may be overridden.
- **Strategy vs Template Method**: Strategy uses composition (a whole algorithm object is injected and swapped at runtime), whereas Template Method uses inheritance (a subclass overrides individual steps and the order is fixed at compile time).
- **Decorator** (Structural) implements the same interface as the component and holds a `wrappee` reference, delegating with `super.send(...)` and adding behavior before or after the call; decorators can be stacked at runtime as an alternative to subclass explosion.
- **Java I/O is the canonical Decorator example**: `new BufferedReader(new InputStreamReader(new FileInputStream("file.txt")))` wraps each stream in another stream that adds buffering or character decoding.
- **Proxy** (Structural) provides a surrogate with the same interface as the real subject to control access to it; its four common forms are Virtual (lazy creation), Protection (role-based access), Remote (RMI, another address space) and Caching (memoized results).
- **Virtual Proxy** in the `ImageProxy` example defers `new RealImage(filename)` (which performs the expensive `loadFromDisk()`) until the first `display()` call, then reuses the cached `realImage` reference.
- **Decorator vs Proxy**: both wrap an object behind the same interface, but a Decorator adds responsibilities supplied by the caller, while a Proxy controls access to a subject it usually creates and manages itself.
- **Spring AOP** implements `@Transactional`, `@Cacheable` and `@Async` by wrapping beans in proxies (JDK dynamic proxies for interfaces, CGLIB subclasses for classes), and Hibernate lazy-loaded entities are proxies until a field is accessed.
- **Adapter** (Structural) converts the interface of an existing class (the Adaptee, e.g., `OldLogger.log(String, String)`) into the interface a client expects (e.g., `LoggingService`) by implementing the target interface and translating each call.
- **Adapter vs Decorator**: an Adapter changes the interface a client sees, while a Decorator keeps the same interface and only adds behavior; JDK examples are `Arrays.asList(array)` and `InputStreamReader`, which adapts a byte stream to a character stream.
- **Abstract Factory** (Creational): creates families of related objects that must be used together without the client naming concrete classes. Java/Spring example: `javax.xml.parsers` factories that produce a matched set of parser objects, and Spring `ApplicationContext` implementations that each supply their own family of beans and infrastructure.
- **Prototype** (Creational): creates new objects by copying an existing instance instead of constructing from scratch, useful when construction is expensive or the exact configured state must be duplicated. Java/Spring example: `Object.clone()` (with `Cloneable`) and Spring beans with `prototype` scope, which return a new instance on every lookup.
- **Command** (Behavioral): wraps a request as an object so it can be queued, logged, delayed, or undone, decoupling the invoker from the receiver. Java/Spring example: `java.lang.Runnable` submitted to an `ExecutorService`, and Spring `@Async` methods whose invocation is handed off to a task executor.
- **Chain of Responsibility** (Behavioral): passes a request along a chain of handlers, each of which either processes it or forwards it to the next, so the sender does not need to know which handler responds. Java/Spring example: Servlet filters chained through `FilterChain.doFilter()` and the Spring Security filter chain.
- **Iterator** (Behavioral): provides sequential access to the elements of a collection without exposing its internal representation. Java/Spring example: `java.util.Iterator` and the enhanced for-each loop over any `Iterable`, and JDBC `ResultSet` navigation with `next()`.
- **State** (Behavioral): lets an object change its behavior when its internal state changes by delegating behavior to state objects, replacing large conditional logic on a status field. Java/Spring example: an order lifecycle (pending, paid, shipped) modeled as state classes, and the Spring State Machine library for explicit state transitions.
- **Facade** (Structural): provides a simplified, unified interface to a complex subsystem without preventing direct access to the subsystem. Java/Spring example: SLF4J as a facade over Logback, Log4j, or JUL, and a Spring service class that coordinates several repositories and clients behind one method.
- **Composite** (Structural): composes objects into tree structures so that individual objects and groups of objects are treated uniformly through one interface. Java/Spring example: `java.awt.Container` holding `Component` children in Swing and AWT, `java.io.File` representing both files and directories, and Spring's `CompositePropertySource`.
- **Bridge** (Structural): separates an abstraction from its implementation so that both hierarchies can vary independently, avoiding a class explosion of abstraction-times-implementation subclasses. Java/Spring example: the JDBC API (`java.sql.Connection`, `Statement`) as the abstraction, with vendor drivers such as PostgreSQL or MySQL as interchangeable implementations.

- **Q:** Which of the 9 patterns (Singleton, Factory, Builder, Strategy, Observer, Template Method, Decorator, Proxy, Adapter) is classified as Creational, and what is the one-line intent of Template Method?
  - **Example:** Input: `Classify each pattern and state Template Method's intent in one sentence.` → Output: `Singleton, Factory and Builder are Creational; Template Method defines the skeleton of an algorithm in an abstract class and defers some steps to subclasses.`
- **Q:** [Singleton] In the double-checked locking implementation, what specific problem does the `volatile` modifier on `instance` prevent, and what is the consequence of removing it?
  - Key pointer: The outer null check runs without a lock, so a second thread can observe a non-null reference before the constructor has finished unless the write is ordered and made visible by `volatile`.
  - **Example:** Input: `private static LazySingleton instance;` (no `volatile`) with two threads calling `getInstance()` concurrently → Output: `One thread may return a reference to a partially constructed LazySingleton; declaring the field volatile establishes the happens-before ordering that prevents this.`
- **Q:** [Singleton] Why is `enum DatabaseConnection { INSTANCE; }` recommended over the double-checked locking version, and how does it resist reflection and serialization attacks?
  - Key pointer: The JVM creates enum constants once and refuses reflective construction of enum types, and deserialization returns the existing constant rather than a new object.
  - **Example:** Input: `DatabaseConnection a = DatabaseConnection.INSTANCE; DatabaseConnection b = DatabaseConnection.INSTANCE; System.out.println(a == b);` → Output: `true`
- **Q:** [Singleton] The eager variant creates its instance at class-loading time. What is the trade-off compared with lazy initialization, and what does `getInstance()` return on repeated calls?
  - **Example:** Input: `System.out.println(EagerSingleton.getInstance() == EagerSingleton.getInstance());` → Output: `true`, because the same `INSTANCE` reference is returned every time.
- **Q:** [Factory] `ShapeFactory.createShape(String type, double... params)` returns a `Shape`. What does the caller gain from this design, and what happens when an unknown type string is passed?
  - **Example:** Input: `Shape s = ShapeFactory.createShape("circle", 5.0); s.draw(); ShapeFactory.createShape("triangle", 3.0);` → Output: `Drawing Circle`, then `IllegalArgumentException: Unknown shape: triangle`
- **Q:** [Factory] In the enum-based `BrowserType` factory, why does each constant override `createDriver()` instead of using a single `switch`, and what does `WebDriverFactory.getDriver("safari")` do?
  - Key pointer: `valueOf` only accepts the declared constant names, so the upper-casing in `getDriver` is required for `"chrome"` to match `CHROME`.
  - **Example:** Input: `WebDriverFactory.getDriver("chrome");` → Output: `A ChromeDriver is returned after WebDriverManager.chromedriver().setup(); "safari" would throw IllegalArgumentException from valueOf.`
- **Q:** [Builder] The `User` class is constructed through `new User.Builder("John Doe", "john@example.com").phone(...).build()`. What telescoping-constructor problem does this solve, and why does the outer class have a `private` constructor taking a `Builder`?
  - **Example:** Input: `User u = new User.Builder("John Doe", "john@example.com").age(30).build();` → Output: `User{name='John Doe', email='john@example.com', phone='null'}`, where the optional phone was never set.
- **Q:** [Builder] Using the `User.Builder` shown in the source, what exception is thrown by `build()` when the name is an empty string, and where does that validation live?
  - **Example:** Input: `new User.Builder("", "a@b.com").build();` → Output: `IllegalStateException: Name is required`, thrown from `Builder.build()` before the `User` constructor runs.
- **Q:** [Strategy] In `ShoppingCart`, `checkout()` calls `paymentStrategy.pay(total)`. How does changing the strategy at runtime differ from using an `if/else` on payment type inside `checkout()`, and what happens if no strategy has been set?
  - **Example:** Input: `ShoppingCart cart = new ShoppingCart(); cart.addItem(new Item("Book", 299.0)); cart.checkout();` → Output: `IllegalStateException: Payment strategy not set`
- **Q:** [Strategy] Compare Strategy and Template Method: both vary behavior, so which one is chosen when the variation must be swapped at runtime versus when the algorithm's step order must be fixed and only some steps changed by subclasses?
  - Key pointer: Strategy uses composition (inject an object through a setter), while Template Method uses inheritance (override protected steps); the `final` modifier on `migrate()` is what locks the order in Template Method.
  - **Example:** Input: `cart.setPaymentStrategy(new UPIPayment("user@paytm")); cart.checkout();` → Output: `Paying Rs.299.0 via UPI: user@paytm` (strategy swapped on the same cart object, no subclassing)
- **Q:** [Observer] `StockMarket.setStockPrice("RELIANCE", 1750.0)` triggers `notifyObservers()`. Given `StockAlert("Investor1", 1500.0)` is registered, what is printed, and why might the `notifyObservers()` implementation re-send unchanged symbols to every observer?
  - Key pointer: `notifyObservers()` calls `stockPrices.forEach(observer::update)`, which pushes every stored symbol to each observer, not only the one that changed; this is a source-code detail, not part of the GoF pattern itself.
  - **Example:** Input: `market.registerObserver(new StockAlert("Investor1", 1500.0)); market.setStockPrice("RELIANCE", 1750.0);` → Output: `Investor1: ALERT! RELIANCE crossed 1500.0 at 1750.0`
- **Q:** [Observer] When should a class be an Observer rather than the code calling the subject directly, and what does `removeObserver` need to be called for to avoid memory leaks?
  - **Example:** Input: `market.removeObserver(alert1); market.setStockPrice("RELIANCE", 1800.0);` → Output: `Only observers still in the list are notified; alert1 receives no update after removal.`
- **Q:** [Template Method] In `DataMigration.migrate()`, why is the method declared `public final`, and which of the five steps are mandatory versus optional?
  - Key pointer: `readData`, `processData` and `writeData` are abstract (mandatory); `validateData` and `cleanup` are hooks with default implementations that subclasses may override.
  - **Example:** Input: `new CSVToDBMigration().migrate();` → Output: `=== Starting Migration ===`, `Reading data from CSV file...`, `Transforming CSV rows to domain objects...`, `Validating CSV schema and data types...`, `Writing records to database...`, `Default cleanup done`, `=== Migration Complete ===`
- **Q:** [Template Method] Given `CSVToDBMigration` overrides `validateData()` but not `cleanup()`, what is printed for the `validateData` and `cleanup` steps of `migrate()`?
  - **Example:** Input: `new CSVToDBMigration().migrate();` → Output: `Validating CSV schema and data types...` (the override) and `Default cleanup done` (the inherited hook)
- **Q:** [Decorator] In `notifier = new SMSDecorator(new SlackDecorator(new EmailNotifier("admin@example.com"), "#alerts"), "+91-9876543210");`, what is the order of output when `notifier.send("Server is down!")` is called, and why?
  - Key pointer: Each decorator calls `super.send(message)` first, so the innermost component (email) prints before the outer decorators append their own output.
  - **Example:** Input: `notifier.send("Server is down!");` → Output: `Email to admin@example.com: Server is down!`, `Slack [#alerts]: Server is down!`, `SMS to +91-9876543210: Server is down!`
- **Q:** [Decorator] How does the Decorator pattern extend a `Notifier` with Slack and SMS delivery without creating a subclass for every combination of channels?
  - **Example:** Input: `new SlackDecorator(new EmailNotifier("a@b.com"), "#ops")` vs `new EmailNotifier("a@b.com")` → Output: `Two distinct Notifier objects with the same interface; the decorated one additionally prints the Slack line, and no EmailSlackNotifier class is needed.`
- **Q:** [Proxy] In `ImageProxy`, when is the `RealImage` constructor called, and what is printed by the first and second `display()` calls on the same proxy?
  - **Example:** Input: `Image img = new ImageProxy("high_res_photo.jpg"); img.display(); img.display();` → Output: first call prints `Loading heavy image from disk: high_res_photo.jpg` then `Displaying image: high_res_photo.jpg`; the second call prints only `Displaying image: high_res_photo.jpg`
- **Q:** [Proxy] Name the four Proxy variants (Virtual, Protection, Remote, Caching) and identify which one `ImageProxy` implements, along with the Spring AOP mechanism that uses the same idea.
  - **Example:** Input: `ImageProxy("x.jpg")` → Output: `Virtual Proxy (lazy creation of RealImage); Spring wraps beans with JDK dynamic proxies or CGLIB subclasses so that @Transactional and @Cacheable run around the target method.`
- **Q:** [Decorator vs Proxy] Both `Decorator` and `Proxy` implement the same interface as the object they wrap. What is the key difference in intent, and how would you tell which one a given class is when reading code?
  - Key pointer: A Decorator receives its wrapped object from the caller and adds responsibilities; a Proxy usually creates or manages the real object itself to control access (lazy loading, security, remote calls).
  - **Example:** Input: `Notifier n = new SMSDecorator(emailNotifier, "+91...");` vs `Image img = new ImageProxy("photo.jpg");` → Output: `The Decorator stacks extra behavior on an injected Notifier; the Proxy decides when and whether the RealImage is created.`
- **Q:** [Adapter] `OldLoggerAdapter` implements `LoggingService` and holds an `OldLogger`. What three responsibilities does this adapter have, and what is printed by `logger.logError("Connection failed", new RuntimeException("timeout"))`?
  - **Example:** Input: `LoggingService logger = new OldLoggerAdapter(new OldLogger()); logger.logError("Connection failed", new RuntimeException("timeout"));` → Output: `[ERROR] Connection failed - timeout`
- **Q:** [Adapter] `OldLoggerAdapter.logError` casts the `Throwable` argument to `Exception` before calling `logWithException`. What happens if the client passes an `Error` such as `OutOfMemoryError` instead?
  - Key pointer: `(Exception) error` is an unchecked downcast; any `Throwable` that is not an `Exception` causes a `ClassCastException` at runtime.
  - **Example:** Input: `logger.logError("Heap full", new OutOfMemoryError());` → Output: `ClassCastException: java.lang.OutOfMemoryError cannot be cast to java.lang.Exception`
- **Q:** [Abstract Factory] A UI toolkit must create a `Button` and a `Checkbox` that both match either a Windows or a macOS theme. Why is an Abstract Factory a better fit here than a single Factory Method?
  - Key pointer: Factory Method creates one product type through a subclass hook. Abstract Factory exposes several creation methods on one factory interface so that every product it returns belongs to the same family, and the client picks the family once.
  - **Example:** Input: `GuiFactory f = new MacFactory(); f.createButton(); f.createCheckbox();` → Output: both returned widgets are Mac-style, and the client never references `MacButton` or `MacCheckbox` directly. Mixing a Windows button with a Mac checkbox becomes impossible because only one factory instance is used.
- **Q:** [Prototype] A `Order` class implements `Cloneable` and its `clone()` calls only `super.clone()`. `Order` holds a `List<Item> items` field. What goes wrong when a caller clones an order and then adds an item to the copy?
  - Key pointer: `Object.clone()` performs a shallow copy, so both objects reference the same `List`. A deep copy of mutable fields, or a copy constructor, is required when the copy must be independent.
  - **Example:** Input: `Order a = new Order(); Order b = (Order) a.clone(); b.items.add(item1);` → Output: `a.items` also contains `item1`, because both objects share one list instance. Creating `b` with `new ArrayList<>(a.items)` in the clone logic gives `a` its own list and prevents this.
- **Q:** [Prototype] A singleton `@Service` injects a bean annotated `@Scope("prototype")` through a plain constructor parameter. The service calls `worker.run()` on each request. Why does it keep using the same worker instance, and how do you get a fresh one per call?
  - Key pointer: Prototype-scoped beans are created when they are injected or looked up. A singleton that receives one through its constructor keeps that single instance for its whole lifetime. Use `ObjectProvider<Worker>` or a `@Lookup` method to request a new instance on each use.
  - **Example:** Input: `@Service class Svc { @Autowired Worker w; }` called twice → Output: the two `run()` calls operate on the same `Worker` object. With `ObjectProvider<Worker> provider` and `provider.getObject()` per call → Output: each call receives a new `Worker`.
- **Q:** [Chain of Responsibility] A request passes through the chain `AuthHandler → RateLimitHandler → ValidationHandler`, and each handler calls `next.handle(request)` only when it accepts the request. `RateLimitHandler` rejects the request because the quota is exhausted. What happens to `ValidationHandler`?
  - Key pointer: In this chain, a handler that rejects a request stops propagation, so later handlers never see it. The chain is ordered by responsibility, and each handler decides whether to continue.
  - **Example:** Input: request with a valid token, quota exhausted, malformed body → Output: `RateLimitHandler` returns a 429 response and `ValidationHandler.handle()` is never invoked, so the malformed body is not reported.
- **Q:** [Chain of Responsibility] A servlet filter `LoggingFilter.doFilter(req, res, chain)` logs the request and then returns without calling `chain.doFilter(req, res)`. What does the client observe?
  - Key pointer: The `FilterChain` passed into each filter is what moves the request onward. A filter that does not call it terminates the chain, so the downstream servlet and later filters never run.
  - **Example:** Input: `LoggingFilter` placed before `DispatcherServlet`, and it never calls `chain.doFilter` → Output: the request is logged, but the controller is never invoked, and the client receives an empty 200 response unless the filter wrote a response itself.
- **Q:** [Iterator] Code loops over a `List<String>` with an enhanced for-each loop and calls `list.remove(s)` inside the loop body for matching elements. What exception is thrown, and what is the iterator-based fix?
  - Key pointer: The for-each loop uses the collection's `Iterator`, which detects structural modification outside its own methods and throws `ConcurrentModificationException`. Calling `Iterator.remove()` on an explicit iterator removes the element safely.
  - **Example:** Input: `for (String s : list) if (s.isEmpty()) list.remove(s);` → Output: `ConcurrentModificationException` on the next iteration step. Replacing it with `Iterator<String> it = list.iterator(); while (it.hasNext()) if (it.next().isEmpty()) it.remove();` → Output: all empty strings are removed and no exception is thrown.
- **Q:** [State] An `Order` currently has a `String status` field, and `ship()` contains `if (status.equals("PAID")) ... else if (status.equals("SHIPPED")) ...` branches for every operation. How does the State pattern restructure this, and what does `ship()` do when the order is still `PENDING`?
  - Key pointer: Each state becomes its own class that implements the operations valid in that state. The `Order` delegates to its current state object, and a state transition replaces that object. Invalid operations are rejected inside the state class.
  - **Example:** Input: `order.ship()` while the order is in `PendingState` → Output: `PendingState.ship()` throws `IllegalStateException("cannot ship unpaid order")`, and the order's state stays `PendingState`. After `order.pay()` the order holds `PaidState`, and `ship()` then succeeds and sets `ShippedState`.
- **Q:** [Facade] Placing an order requires calls to `InventoryService.reserve()`, `PaymentService.charge()`, `ShippingService.schedule()`, and `NotificationService.send()`, in that order. A `PlaceOrderFacade.placeOrder(cart)` method wraps them. Does the facade prevent controllers from calling the subsystems directly?
  - Key pointer: A facade simplifies the common path and does not hide or lock the subsystem. Clients may still call the subsystem classes directly when they need finer control.
  - **Example:** Input: `controller.checkout(cart)` calls `placeOrder(cart)` → Output: the four subsystem calls run in order from one method call. Input: a batch job calls `ShippingService.schedule()` directly → Output: it still works, because the facade is an optional convenience layer.
- **Q:** [Composite] A file system has a `Node` interface with `long size()`. `File.size()` returns its byte count and `Directory.size()` returns the sum of `size()` across its children. What is the result of `root.size()` for a directory that contains `a.txt` (10 bytes) and a subdirectory `sub` holding `b.txt` (5 bytes) and `c.txt` (7 bytes)?
  - Key pointer: Because leaves and composites share the same interface, a directory's `size()` recurses over its children without the caller checking which kind of node it is.
  - **Example:** Input: `root = Directory[ File(a.txt,10), Directory[ File(b.txt,5), File(c.txt,7) ] ]`, then `root.size()` → Output: `22`. The caller never branches on `instanceof File` or `instanceof Directory`.
- **Q:** [Bridge] A remote control (basic, advanced) must work with both TVs and radios. Using subclasses such as `AdvancedTvRemote`, `BasicRadioRemote`, and so on, how many classes are needed for 2 remote types and 3 devices, and how does Bridge reduce that count?
  - Key pointer: Subclassing across both dimensions multiplies the classes (2 × 3 = 6). Bridge puts the remote hierarchy on one side and a `Device` interface on the other, with the remote holding a reference to a device. The two hierarchies then add up (2 + 3 = 5 classes) and vary independently.
  - **Example:** Input: `Remote r = new AdvancedRemote(new RadioDevice()); r.volumeUp();` → Output: `RadioDevice.setVolume()` is called through the abstraction's reference to the implementation. Adding a fourth device requires one new `Device` class, not one new class per remote type.

---

## 28. Spring Boot & Microservices

**Reference:**
- **IoC (Inversion of Control):** the control of object creation and lifecycle is inverted; the `IoC Container` creates and injects dependencies instead of the class calling `new` itself.
- **Constructor injection** (preferred): dependencies are passed through the constructor and can be `private final`, which enables immutability and easier testing. Since Spring 4.3, `@Autowired` is optional on a single constructor.
- **Field injection:** `@Autowired` is placed directly on a field; the field cannot be `final` and the class is harder to test, so avoid it in production code.
- **Setter injection:** the third DI type, where dependencies are injected through setter methods.
- **Bean scopes:** `singleton` (default) gives one instance per `ApplicationContext` for the app lifetime (for stateless services); `prototype` creates a new instance per injection (for stateful objects).
- **Web-aware scopes:** `request` gives one bean per HTTP request and `session` gives one per HTTP session (e.g. a shopping cart).
- **Stereotype annotations:** `@Component` is the generic bean; `@Service` marks the business layer (functionally same as `@Component`); `@Repository` marks the data access layer and enables exception translation to `DataAccessException`; `@Controller` marks the web layer; `@RestController` is `@Controller` + `@ResponseBody`.
- **`@Configuration` + `@Bean`:** registers beans manually from a method; `@Primary` picks the default when several beans of the same type exist, and `@Profile("test")` registers the bean only when that profile is active.
- **`@SpringBootApplication`:** a composite of `@Configuration`, `@EnableAutoConfiguration` and `@ComponentScan` (scans the current package and its sub-packages).
- **Auto-configuration:** Spring Boot reads `META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports` and each auto-config class is guarded by conditions such as `@ConditionalOnClass` and `@ConditionalOnMissingBean`.
- **Auto-config back-off:** `DataSourceAutoConfiguration` activates only if `DataSource.class` is on the classpath AND no `DataSource` bean is already defined, so a user-defined bean overrides the default.
- **Externalized config:** `application.properties` and the equivalent nested `application.yml` set keys such as `server.port`, `server.servlet.context-path`, `spring.datasource.url` and `spring.jpa.hibernate.ddl-auto`.
- **`@Value("${app.max-retries:5}")`:** injects a single property and falls back to the default after the colon when the key is absent; `@ConfigurationProperties(prefix = "app")` binds a whole group of keys onto a class that needs getters and setters.
- **DispatcherServlet:** the Front Controller through which all HTTP requests pass; it delegates to `HandlerMapping` to find the right controller. Lifecycle: Client -> DispatcherServlet -> HandlerMapping -> Interceptors -> Controller -> ResponseBody -> Client.
- **Mapping annotations:** `@RequestMapping` at class level sets the base path, and method-level shortcuts `@GetMapping`, `@PostMapping`, `@PutMapping`, `@PatchMapping` and `@DeleteMapping` map each HTTP verb to a handler method.
- **Parameter binding:** `@PathVariable` binds a URI template segment such as `{id}`; `@RequestParam` binds a query string value and supports `required = false` and `defaultValue`; `@RequestBody` deserializes the request body into an object.
- **Validation:** `@Valid @RequestBody` triggers bean validation, and a failure raises `MethodArgumentNotValidException`, which a `@ControllerAdvice` class with `@ExceptionHandler` can map to a 400 response.
- **`ResponseEntity`:** builds the full HTTP response with `ResponseEntity.ok(body)`, `ResponseEntity.created(location).body(saved)`, `ResponseEntity.notFound().build()` and `ResponseEntity.status(HttpStatus.X)`.
- **`@ResponseStatus(HttpStatus.NO_CONTENT)`:** sets a fixed status on a handler method, used here on a `void` delete method.
- **JPA vs Spring Data JPA:** JPA is the ORM specification; Spring Data JPA builds on it, with Hibernate as the provider, to reduce boilerplate.
- **Entity mapping:** `@Entity` and `@Table(name = "employees")` declare the entity, `@Id` marks the primary key, and `@GeneratedValue(strategy = GenerationType.IDENTITY)` uses auto-increment; `@Column` sets `name`, `nullable`, `unique`, `length`, `precision` and `scale`.
- **`JpaRepository<Employee, Long>`:** extending this interface gives CRUD methods with no implementation code, and Spring Data generates SQL from derived method names such as `findByDepartmentAndSalaryBetween`.
- **Custom queries:** `@Query` takes JPQL (or `nativeQuery = true` for raw SQL); `@Modifying` plus `@Transactional` is needed for UPDATE queries, which return an `int` row count.
- **Relationships:** `@ManyToOne` with `@JoinColumn(name = "manager_id")` owns the foreign key column, while `@OneToMany(mappedBy = "manager")` is the inverse side and `cascade = CascadeType.ALL` propagates operations to children.
- **FetchType:** `LAZY` (recommended) loads an association only when accessed and can throw `LazyInitializationException` outside a session; `EAGER` always loads with the parent, causing extra queries and the N+1 problem.
- **N+1 fixes:** `JOIN FETCH` in JPQL, `@EntityGraph(attributePaths = {...})`, or `@BatchSize(size = 20)` on a collection to load children in batches instead of one by one.
- **`@Transactional` semantics:** the method commits on normal completion and rolls back when a `RuntimeException` or `Error` escapes it; `rollbackFor = Exception.class` also rolls back on checked exceptions, `readOnly = true` is an optimization hint and `timeout = 30` auto-rolls back long transactions.
- **Propagation:** `REQUIRED` (default) joins an existing transaction or creates one; `REQUIRES_NEW` always starts a new transaction and suspends the current one, which suits audit logging that must persist even if the main transaction rolls back.
- **`@Transactional` pitfalls:** it is ignored on `private` methods because the AOP proxy only intercepts public calls from outside the class, and a self-invocation (`this.methodB()`) bypasses the proxy.
- **JWT authentication filter:** a `OncePerRequestFilter` subclass reads the `Authorization` header, strips the `Bearer ` prefix, extracts the username, loads `UserDetails`, validates the token and, if valid, sets an `UsernamePasswordAuthenticationToken` in `SecurityContextHolder` before calling `filterChain.doFilter`.
- **Stateless security config:** `SessionCreationPolicy.STATELESS` creates no session, CSRF is disabled, `/api/auth/**` is `permitAll()`, `/api/admin/**` requires `hasRole("ADMIN")`, and the JWT filter is registered with `addFilterBefore(..., UsernamePasswordAuthenticationFilter.class)`.
- **Method-level security:** `@EnableMethodSecurity` enables `@PreAuthorize`, which can use SpEL expressions such as `hasRole('ADMIN') or #id == authentication.principal.id`.
- **DI disambiguation:** `@Qualifier("name")` selects a bean by name when several beans of the same type exist and takes precedence over `@Primary`, which only sets the default when no qualifier is given.
- **`@Lazy`:** the bean is created on first request instead of at startup; placed on an injection point, Spring injects a lazy proxy that defers creation of the dependency.
- **`@Conditional`:** registers a bean only when a `Condition` implementation (`@Conditional(MyCondition.class)`) returns `true`; the `@ConditionalOnClass`, `@ConditionalOnMissingBean` and `@ConditionalOnProperty` family of auto-configuration annotations are built on it.
- **`@Profile` vs `@Conditional`:** `@Profile` is a special case that matches only the active profile name, while `@Conditional` can test any state (a property, a class on the classpath, an existing bean).
- **`@CrossOrigin`:** enables CORS for the annotated controller or method, with `origins` (and optionally `methods`, `allowedHeaders`); a request from an origin not listed gets no `Access-Control-Allow-Origin` header, so the browser blocks the response.
- **`@Secured` vs `@PreAuthorize`:** `@Secured("ROLE_ADMIN")` is the older role-only check and takes no SpEL, so the `ROLE_` prefix must be written out; it is enforced only when method security enables it (`@EnableMethodSecurity(securedEnabled = true)`).
- **`@PostAuthorize`:** checks the rule after the method returns, so it can inspect the result via `returnObject` (e.g. `returnObject.ownerId == authentication.principal.id`); the method body has already run by the time access is denied, while `@PreAuthorize` blocks before execution.
- **Slice vs full tests:** `@SpringBootTest` loads the complete `ApplicationContext` for integration tests; `@WebMvcTest(Controller.class)` loads only the web layer (controllers, `@ControllerAdvice`, filters), so services and repositories must be supplied as mocks; `@DataJpaTest` loads only JPA repositories and entities on an in-memory database and rolls back each test's transaction.
- **Mock vs spy:** `@MockBean` replaces the bean in the context with a Mockito mock whose unstubbed methods return defaults (`null`, `0`, `false`); `@SpyBean` wraps the real bean in a partial mock so unstubbed methods run real code. Spring Framework 6.2 offers `@MockitoBean` and `@MockitoSpyBean` as the newer forms.
- **MockMvc setup:** `@AutoConfigureMockMvc` configures a `MockMvc` bean for controller tests (needed with `@SpringBootTest`, which does not supply one by default), letting tests call endpoints without starting a server.
- **Test-only config:** `@TestConfiguration` declares extra beans that exist only in the test context (e.g. a fixed `Clock` or a stub gateway), and `@TestPropertySource(properties = "...")` overrides property values for the test without editing `application.yml`.
- **Monolith vs microservices:** a monolith is one deployable unit with a shared database and ACID transactions, while microservices deploy and scale independently, each owns its database, and data consistency is eventual (Saga pattern).
- **Synchronous REST between services:** simple, but it couples services, and if the callee is down the caller's request fails; `RestTemplate` (or `WebClient` for reactive) makes the call.
- **Asynchronous messaging (Kafka/RabbitMQ):** the publisher sends an event (e.g. `kafkaTemplate.send("order-events", event)`) and does not wait, a `@KafkaListener` consumes it when ready, giving decoupling and resilience at the cost of eventual consistency.
- **Service discovery with Eureka:** the registry server uses `@EnableEurekaServer`, each client uses `@EnableEurekaClient` and points `eureka.client.service-url.defaultZone` at it, and `@LoadBalanced` on a `RestTemplate` bean lets calls use a service name such as `http://INVENTORY-SERVICE/...`.
- **Circuit breaker states (Resilience4j):** `CLOSED` passes requests through, `OPEN` fails fast without calling the service once the failure threshold is hit, and `HALF-OPEN` allows a limited number of test calls to check recovery.
- **Resilience4j config:** `@CircuitBreaker(name = "...", fallbackMethod = "...")` and `@Retry` wrap a method, and `slidingWindowSize`, `failureRateThreshold`, `waitDurationInOpenState`, `permittedNumberOfCallsInHalfOpenState` and `maxAttempts` tune the behavior.
- **API Gateway (general microservices concept, not covered in the source excerpt):** a single entry point that routes client requests to the right backend service and can apply cross-cutting concerns such as authentication before forwarding.
- **Centralized configuration (general concept, not covered in the source excerpt):** a config server such as Spring Cloud Config serves externalized configuration from one central store, so services fetch their settings from one place instead of each keeping its own copy.

- **Q:** Spring 4.3+ with a single constructor `OrderService(PaymentService p)` and no `@Autowired` annotation: does the container still inject `PaymentService` through that constructor?
  - Key pointer: `@Autowired` is optional on a single constructor since Spring 4.3; with two or more constructors you must annotate one.
  - **Example:** Input: `@Service class OrderService { OrderService(PaymentService p) {...} }` with `PaymentService` as a bean → Output: `OrderService` is created with `p` injected, no annotation needed.
- **Q:** Why is constructor injection preferred over field injection, and what does a `private final` field annotated with `@Autowired` do at compile time?
  - **Example:** Input: `@Autowired private final UserRepository repo;` with no constructor assigning `repo` → Output: compilation fails because the final field is never initialized.
- **Q:** Two injection points reference the same `@Service` bean under the default scope. Are the two references the same object?
  - Key pointer: the default scope is `singleton`, which is one instance per `ApplicationContext`, not per injection point.
  - **Example:** Input: `@Autowired A a1; @Autowired A a2;` where `A` is a default-scoped `@Service` → Output: `a1 == a2` is `true`.
- **Q:** A bean is annotated `@Scope("prototype")`. What happens when two different classes inject it?
  - **Example:** Input: `ctx.getBean(Cart.class) == ctx.getBean(Cart.class)` where `Cart` is `prototype` → Output: `false`, two distinct instances.
- **Q:** What three annotations does `@SpringBootApplication` combine, and what package does its component scan start from?
  - **Example:** Input: `package com.acme.orders;` with `@SpringBootApplication class OrdersApp` → Output: `@Configuration`, `@EnableAutoConfiguration` and `@ComponentScan` are active, scanning `com.acme.orders` and its sub-packages.
- **Q:** Your app has `spring-jdbc` and `HikariCP` on the classpath, and you declare your own `DataSource` `@Bean`. Does `DataSourceAutoConfiguration` create a second `DataSource`?
  - Key pointer: auto-configuration backs off when a user bean of the same type already exists, due to `@ConditionalOnMissingBean`.
  - **Example:** Input: custom `@Bean DataSource ds()` plus `DataSource.class` on classpath → Output: only the user-defined `ds` is used; the auto-configured default is skipped.
- **Q:** With no `app.max-retries` key defined, what does `@Value("${app.max-retries:5}") int maxRetries` hold, and what if the key is set to `3`?
  - **Example:** Input: key absent → Output: `5`; Input: `app.max-retries=3` → Output: `3`.
- **Q:** When an HTTP request arrives, which component receives it first, and which component decides which controller handles it?
  - **Example:** Input: `GET /api/products/5` → Output: `DispatcherServlet` (Front Controller) receives it, then `HandlerMapping` picks the handler, then interceptors run before the controller method.
- **Q:** A controller class has `@RequestMapping("/api/products")` and a method `@GetMapping("/{id}")`. What URL triggers this method with `id` bound to `42`?
  - **Example:** Input: `GET /api/products/42` → Output: `getById(42L)` is invoked, since class and method mappings are concatenated.
- **Q:** For `@RequestParam(required = false, defaultValue = "0") Double minPrice`, what value does `minPrice` receive when the request is `GET /api/products/search?name=laptop`?
  - Key pointer: `@RequestParam String name` without `required = false` is required, so a missing `name` results in a 400 response.
  - **Example:** Input: `GET /api/products/search?name=laptop` → Output: `name = "laptop"`, `minPrice = 0.0`.
- **Q:** A `POST /api/products` body fails bean validation on a field annotated `@NotBlank`. Which exception is raised and what status does the `GlobalExceptionHandler` in the source return?
  - **Example:** Input: body `{"name": ""}` against `@Valid @RequestBody Product` → Output: `MethodArgumentNotValidException` is handled and the response is `400` with an `ErrorResponse` listing `name: ...`.
- **Q:** A successful `create` call returns `ResponseEntity.created(URI.create("/api/products/" + id)).body(saved)`. What status code and headers does the client receive?
  - **Example:** Input: `POST /api/products` with a valid body, saved with id `7` → Output: `201 Created` with `Location: /api/products/7` and the saved product as body.
- **Q:** Given `List<Employee> findByDepartmentAndSalaryBetween(String dept, BigDecimal min, BigDecimal max)` on `EmployeeRepository`, what does Spring Data do with the method name?
  - Key pointer: Spring Data parses the method name into property conditions on the `Employee` entity; no method body is needed.
  - **Example:** Input: `findByDepartmentAndSalaryBetween("IT", 1000, 2000)` → Output: a query equivalent to `WHERE e.department = ?1 AND e.salary BETWEEN ?2 AND ?3`.
- **Q:** An entity has `@Id @GeneratedValue(strategy = GenerationType.IDENTITY) private Long id;`. Who assigns the id when a new entity is saved?
  - **Example:** Input: `employeeRepo.save(new Employee(...))` → Output: the database auto-increment assigns the value, and the returned entity has a non-null `id`.
- **Q:** In `Employee`, `manager` is `@ManyToOne @JoinColumn(name = "manager_id")` and `subordinates` is `@OneToMany(mappedBy = "manager")`. Which side owns the foreign key column?
  - Key pointer: `mappedBy` marks the inverse side, so the `employees` table's `manager_id` column is owned by the `@ManyToOne` side.
  - **Example:** Input: `Employee boss` with `e.setManager(boss)` and saved → Output: `manager_id` is written on `e`'s row; `boss.getSubordinates()` is not a stored column.
- **Q:** Loading 100 orders with a `LAZY` `items` collection, then calling `order.getItems().size()` in a loop, how many SQL statements run, and what is the standard fix?
  - **Example:** Input: `findAll()` then a loop over 100 orders touching `getItems()` → Output: 101 queries; with `@Query("SELECT o FROM Order o JOIN FETCH o.items ...")` it drops to 1 query.
- **Q:** A `@Transactional` method throws a checked `IOException` and nothing else is configured. Is the transaction rolled back?
  - Key pointer: the default rollback rule covers only `RuntimeException` and `Error`; `rollbackFor = Exception.class` changes that.
  - **Example:** Input: `@Transactional void process() throws IOException { repo.save(x); throw new IOException(); }` → Output: `x` is committed, no rollback occurs.
- **Q:** An outer `@Transactional transfer()` calls `logAudit()` annotated `@Transactional(propagation = Propagation.REQUIRES_NEW)`, then the outer method throws a `RuntimeException`. What persists?
  - **Example:** Input: `logAudit` completes, then `transfer` throws → Output: the audit row is committed in its own transaction, while the transfer's database changes are rolled back.
- **Q:** Inside one class, `public void methodA()` (no annotation) calls `this.methodB()`, which is annotated `@Transactional`. Does `methodB` run inside a transaction?
  - Key pointer: the call bypasses the Spring proxy, so the annotation is ignored; fix by moving `methodB` into another bean.
  - **Example:** Input: `methodA()` called from outside → Output: `methodB` runs without a transaction; its `save` calls each commit on their own.
- **Q:** In the `JwtAuthFilter`, what happens when a request arrives with no `Authorization: Bearer ...` header to a protected endpoint?
  - **Example:** Input: `GET /api/orders` with no header → Output: the filter calls `filterChain.doFilter` without setting authentication, and the `anyRequest().authenticated()` rule denies the request.
- **Q:** A `@PreAuthorize("hasRole('ADMIN') or #id == authentication.principal.id")` annotates `deleteUser(@PathVariable Long id)`. Who can delete user 8?
  - **Example:** Input: user with id `7` and `ROLE_USER` calls `DELETE /api/users/8` → Output: `403`-style denial (method not invoked); the same user deleting `/api/users/7` is allowed.
- **Q:** Two microservices each own a separate database, and an order must reserve stock and charge payment. Why can't a single `@Transactional` boundary cover both, and what pattern handles it?
  - **Example:** Input: `OrderService` writes to `orders_db` and `InventoryService` writes to `inventory_db` → Output: no single local ACID transaction spans both; consistency is reached eventually, typically via the Saga pattern.
- **Q:** `OrderService` calls `inventory-service` over synchronous `RestTemplate`, and it is down. What happens to the order request, and how does publishing an `ORDER_CREATED` event to Kafka change this?
  - **Example:** Input: inventory down, `checkStock` called → Output: the call fails and the order request fails; with `kafkaTemplate.send("order-events", ...)` the publisher returns without waiting and the event waits in the topic for the consumer.
- **Q:** Eureka client with `@LoadBalanced` on a `RestTemplate` bean. Why does `http://INVENTORY-SERVICE/api/products/7` work without a host and port?
  - Key pointer: without `@LoadBalanced`, `RestTemplate` cannot resolve a logical service name and the request fails with an unknown-host error.
  - **Example:** Input: `restTemplate.getForObject("http://INVENTORY-SERVICE/api/products/7", ...)` → Output: Eureka resolves the name to a registered instance and the call is load-balanced across instances.
- **Q:** With `slidingWindowSize: 10` and `failureRateThreshold: 50`, six of the last ten calls to `inventoryService` failed. What state is the circuit breaker in, and what does a caller receive?
  - **Example:** Input: 6 failures out of the last 10 calls (60%) → Output: the circuit moves to `OPEN`; further calls fail fast and `fallbackStock(productId, ex)` returns `new StockInfo(productId, -1, "UNKNOWN")`.
- **Q:** For `@CircuitBreaker(name = "inventoryService", fallbackMethod = "fallbackStock")`, what must the fallback method's signature look like?
  - Key pointer: the fallback must have the same return type and parameters as the protected method, plus an extra trailing `Exception` parameter.
  - **Example:** Input: `checkInventory(Long productId)` returns `StockInfo` → Output: `fallbackStock(Long productId, Exception ex)` returning `StockInfo` is a valid fallback.
- **Q:** A client calls one public URL, `https://api.example.com/orders/7`, and the order service runs on a private host. What component routes the request and where can authentication be applied?
  - **Example:** Input: gateway route `/orders/**` to `order-service` → Output: the gateway forwards `GET /orders/7` to `order-service`, and can validate the JWT before forwarding.
- **Q:** Five microservices all need the same database URL and a feature flag, and the team wants one place to change them. Which microservices component provides that, and how do services get their settings?
  - **Example:** Input: each service starts with a config-server URL → Output: each service fetches its externalized properties from the central config server at startup, rather than from local `application.yml` copies.
- **Q:** Two `DataSource` beans exist, `primaryDs` marked `@Primary` and `reportingDs`. A repository constructor has `@Qualifier("reportingDs") DataSource ds`. Which bean is injected?
  - Key pointer: `@Qualifier` overrides `@Primary`; `@Primary` only wins when no qualifier is specified at the injection point.
  - **Example:** Input: constructor parameter `@Qualifier("reportingDs") DataSource ds` → Output: `reportingDs` is injected, not `primaryDs`.
- **Q:** A bean is annotated `@Conditional(FeatureEnabledCondition.class)`, whose `matches()` returns `true` only when `feature.x.enabled=true`. The property is `false`. Is the bean created?
  - Key pointer: `@Conditional` is the base mechanism behind every `@ConditionalOn*` annotation, so a failing condition means the bean is never registered.
  - **Example:** Input: `feature.x.enabled=false` → Output: the bean is not registered; an injection point that requires it fails at startup unless it is optional.
- **Q:** A `@Service` is annotated `@Lazy` and nothing in the context injects it at startup. Does its constructor run when the application starts?
  - **Example:** Input: `@Lazy @Service class ReportService { ReportService() { log("init"); } }` with no injection point → Output: `init` is not logged at startup; it is logged the first time `ReportService` is requested.
- **Q:** A `@WebMvcTest(OrderController.class)` test has `OrderController` depending on `OrderService`, and the test does not declare anything for `OrderService`. What happens, and what annotation fixes it?
  - Key pointer: `@WebMvcTest` loads only the web layer, so services and repositories are absent from the context and must be supplied.
  - **Example:** Input: `@WebMvcTest(OrderController.class)` with no mock for `OrderService` → Output: context startup fails with `NoSuchBeanDefinitionException`; adding `@MockBean OrderService orderService` resolves it.
- **Q:** A `@DataJpaTest` method saves an `Employee` and the test ends. Is that row visible to the next test method?
  - Key pointer: `@DataJpaTest` runs each test in a transaction that is rolled back afterwards, and it uses an in-memory database by default.
  - **Example:** Input: test A calls `employeeRepo.save(new Employee("Ana"))`, then test B calls `employeeRepo.count()` → Output: test B sees `0` (assuming it starts empty), because test A's transaction was rolled back.
- **Q:** A test needs the full application wired with real beans and a real datasource, including services and repositories, to check an end-to-end flow. Which annotation fits, and what does it load?
  - **Example:** Input: `@SpringBootTest class CheckoutFlowIT` → Output: the complete `ApplicationContext` is loaded, so every service, repository and controller is a real bean.
- **Q:** A test uses `@SpyBean EmailService emailService` and does not stub anything, then calls `checkout()` and verifies `emailService.send(...)` was called. Does the real `send()` method execute?
  - Key pointer: `@SpyBean` wraps the real bean, so unstubbed methods run real code; `@MockBean` would return defaults and skip the real logic.
  - **Example:** Input: `@SpyBean` on `EmailService`, no stubbing, `checkout()` runs → Output: the real `send()` body executes, and `verify(emailService).send(...)` passes.
- **Q:** A `@SpringBootTest` class autowires a `MockMvc` field but has no other annotation. What is the result?
  - **Example:** Input: `@SpringBootTest class ApiTest { @Autowired MockMvc mvc; }` → Output: no `MockMvc` bean is available and context setup fails; adding `@AutoConfigureMockMvc` supplies it.
- **Q:** A test class is annotated `@TestPropertySource(properties = "app.max-retries=1")`, while `application.yml` sets `app.max-retries: 5`. What value does `@Value("${app.max-retries}")` receive inside that test?
  - **Example:** Input: `@Value("${app.max-retries}") int retries` in the test context → Output: `1`; the production `application.yml` value is overridden only for this test.
- **Q:** A controller has `@CrossOrigin(origins = "https://app.example.com")`. A browser request from `https://evil.example` calls the endpoint. Does the response allow the browser to read it?
  - **Example:** Input: `Origin: https://evil.example` → Output: no `Access-Control-Allow-Origin` header matching that origin is returned, so the browser blocks the cross-origin read; `https://app.example.com` requests succeed.
- **Q:** A service method is annotated `@Secured("ADMIN")` and the app has `@EnableMethodSecurity` with default settings. An authenticated user without the admin role calls it. Is the check enforced?
  - Key pointer: `@Secured` needs `securedEnabled = true` on `@EnableMethodSecurity`, and roles are written with the `ROLE_` prefix (e.g. `ROLE_ADMIN`) in the annotation.
  - **Example:** Input: `@Secured("ADMIN")` with default `@EnableMethodSecurity` → Output: the annotation is not enforced by default; with `@EnableMethodSecurity(securedEnabled = true)` and `@Secured("ROLE_ADMIN")`, the call is denied for a non-admin.

---

## 29. Brain Teasers / Classic Puzzles

**Reference:**
- Josephus problem (eliminate every k-th): recurrence `J(n,k) = (J(n-1,k) + k) % n`, 0-indexed, with `J(1,k)=0`. For k=2 specifically, there's a closed form using the highest power of 2 ≤ n.
- "Work backward from the end state" is often faster than forward simulation for doubling/halving puzzles (e.g. spider web, lily pad coverage).
- Parity arguments (odd/even counts) frequently determine the final outcome in ball/token elimination puzzles without needing full simulation.
- For probability puzzles, remember a stopping rule based on outcome (e.g. "stop at first boy") does NOT change the per-trial probability of each individual event.

- **Q:** 100 people in a circle; person 1 kills the next, passes the sword, repeat — who survives? (Josephus, k=2)
  - Key pointer: for n people with k=2, survivor = `2L+1` where `n = 2^p + L`.
  - **Example:** Input: n = 100 → Output: `73` (100 = 64 + 36, so 2 × 36 + 1 = 73).
- **Q:** Generalized Josephus — A people in a circle, person 1 kills the clockwise neighbor and passes the knife; find the last survivor.
  - **Example:** Input: A = 5 → Output: person `3` survives (1 kills 2, 3 kills 4, 5 kills 1, 3 kills 5).
- **Q:** A spider's web doubles in size daily, fully built on day 15 — on what day is it 25% built?
  - Key pointer: work backward: day 14 = 50%, day 13 = 25%.
  - **Example:** Input: 100% on day 15 → Output: day `13` (25%).
- **Q:** Bag has 20 blue + N red balls; each move removes 2, replacing with blue if same color or red if different — what color remains?
  - Key pointer: parity of the red-ball count determines the result (odd→red, even→blue).
  - **Example:** Input: N = 3 red balls → Output: `red` (3 is odd, so the last ball is red).
- **Q:** In a country where families have children until a boy is born (equal probability each birth), what's the long-run boy:girl ratio? → 1:1 (the stopping rule doesn't change per-birth probability).
  - **Example:** Input: 1000 families, each stopping at the first boy → Output: about 1000 boys and about 1000 girls in total, so the ratio is `1:1`.
- **Q:** A bike's service is due at 500km OR 3 months, whichever first — print eligibility.
  - Key pointer: this is an OR condition, not AND.
  - **Example:** Input: 500 km and 1 month since last service → Output: `due` (the km threshold is met, and OR needs only one condition).
- **Q:** Given a land "zone" number, determine max building height per a zone-range table (1-5→30m, etc.), or "prohibited" outside all ranges.
  - **Example:** Input: zone 7 (assuming the next range 6-10 maps to 45m) → Output: `45m`; zone 12 with no matching range → Output: `prohibited`.
