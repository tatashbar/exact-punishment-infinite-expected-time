# Programs for the paper "When Exact Punishment Takes Infinite Expected Time"

This folder contains the programs for the finite computations behind the paper. The theorem rests on the
written proofs; the programs check the arithmetic of the four-mode game (its draw probabilities, the four
target probabilities, the stopped Hellinger identity for many stopping policies, the first-passage formulas)
and give a floating-point look at the two asymptotic constants. Section 7 of the paper describes them.

- `check_stopped_likelihood.js`, `check_first_passage.js`: two exact checks in JavaScript.
- `game.json`: the draw probabilities, the targets and the payoffs of the game (read by
  `check_stopped_likelihood.js`).
- `check_infinite_time_independently.py`: a second computation in Python, written separately.
- `outputs/`: the output of each program as printed by the command given below; the first line of each file
  is the command.

## Requirements and how to run

- Node.js v26.15.0 was used for the saved outputs of the JavaScript programs (any version with BigInt, 18 or
  later, should do); Python 3.11.0 for the Python program (any Python 3.8 or later should do). No packages are
  needed: the JavaScript programs use only `require` of the data file `game.json`, the Python program only the
  standard library (`fractions`, `math`).
- No program reads the network or writes a file; everything is printed to the screen. No program uses random
  numbers, except that `check_infinite_time_independently.py` draws stopping rules from a fixed-seed linear
  congruential generator, so its output is always the same.
- Run every command from this folder. Every JavaScript check is exact (rationals with BigInt numerators and
  denominators); each check is an assertion, and a failed check stops the program with an error message. The
  Python program is exact (`Fraction`) except part 5 (the deadline arithmetic) and its last part, marked
  "Floating-point look ... (not a proof)".
- Notation of the programs: the modes are F, P, M, G; "acquisition" means a draw (a Continue of the enforcer);
  the "first-hit rule" stops when the score (number of U minus number of D) first reaches +1; the "voluntary"
  mass is the probability of the mark V.
- The run times below are those of one core of a personal computer; they vary with the load of the machine.
  No program prints its run time.

## check_stopped_likelihood.js

Reads `game.json` (the draw probabilities and the targets). Checks that each row sums to 1 and that each target
u solves u = a + b u^2 on the smaller root (u = 1 for F); that the G live probabilities are the geometric means of
the P and M ones; that the target defect v_P + 4 v_M - 4 v_G is zero; that 2^S + 4*2^-S - 4 is 0 at S = 1 and at
least 1 at every other S in [-100, 100]. Then, for every deadline H = 0, ..., 72, it runs the first-hit rule with
a forced stop after H draws (the policy of Section 6.4 of the paper with h' = H) exactly in all four modes, and
checks at every stopped aggregate (a length and a score) that the P/M mass ratio is 4^S and that the G mass is
the geometric mean of the P and M masses; that the stopped-square total equals v_P + 4 v_M - 4 v_G; that the
probabilities of V and K add to 1; that V exceeds the target by at most (1 - k)^H, where k is the probability of
K; and that the expected number of draws in mode F equals the sum of the fair-walk tails 2^-t C(t, floor(t/2)),
t < H.

Command: `node check_stopped_likelihood.js`. Expected output:
`{"targetNativeVoluntaryMasses":["1/1","2/3","1/6","1/3"],"testedDeadlines":"0..72","checkedStoppedAggregates":2701,"result":"PASS"}`.
Run time: 17 to 45 s.

Supports: the targets and Theorem 1(a); Lemmas 4.1 and 4.2 for these policies; the deviation bound used for the
upper bound in Theorem 1(e); Lemma 4.4(i) through the expected number of draws.

## check_first_passage.js

Catalan form of the same quantities, written separately: the first passage at length 2k+1 has probability
C_k a^(k+1) b^k (C_k the Catalan number, a and b the probabilities of U and D); for k = 0, ..., 64 (lengths 1 to
129) it checks that the P, G and M first-passage masses are in the ratio 4 : 2 : 1, that the partial sums stay
below the targets by at most (a+b)^(2k+1), that one minus the F partial sum is the fair tail
2^-t C(t, floor(t/2)), and the identity for the expected number of draws in mode F; and that each target solves
u = a + b u^2. It does not read `game.json` (the probabilities are typed into the program).

Command: `node check_first_passage.js`. Expected output:
`{"rationalTargets":["1/1","2/3","1/6","1/3"],"trueFirstHitLengths":"1,3,...,129","nativeModeMassChecks":260,"result":"PASS"}`.
Run time: about 1 s.

Supports: the targets and Theorem 1(a); Lemma 4.1 for the first-hit policy; Lemma 4.4(i) for odd t <= 129.

## check_infinite_time_independently.py

A second computation, written separately and with different methods. Exact parts: the draw probabilities (rows,
geometric means, the per-draw likelihood ratios 2^(+-1) (3/5) relative to F, the conditional up probability 1/5
of M); the four targets by the quadratic formula with an exact rational square root, by a brute-force dynamic
program over 120 draws, and by the Catalan series (all three agree); the stopped-likelihood identity for 30
history-dependent stopping rules with rational stop probabilities on all words of length at most 9, also with 2
replaced by 3 (Lemma 4.2, identity (4.1) with lambda = 2 and 3); the inequalities 2^S + 4*2^-S - 4 >= 1 (S not 1)
and (2^S - 2)^2 >= 1 (S <= 0); the fair tail 2^-t C(t, floor(t/2)) for t <= 400 by dynamic program; and the
probability 1/4 that the walk with up probability 1/5 ever reaches +1.

Deadline arithmetic, in floating point (part 5): log 9 + log(4/3) = log 12, and (3/4)^h <= eta/2 for
h = ceil((L + log 2)/log(4/3)), the forced stop of the policy of Section 6.3, for L = 10, 50, 200, 1000. The
window 12.047 printed by this part refers to that forced stop; the window of Theorem 1(e) is below 9.7.

Floating-point part (not a proof): the constants 2 sqrt(2/(pi log(5/3))) = 2.2327172109 and
1/log(4/3) = 3.4760594968; the policy of Section 6.3 of the paper with eta = e^-L for L = 61, 100, 200, 300, 1000
(values covered by the upper bound of Theorem 1(d), which holds for L >= 61), with the constant C = 5 of the paper
in the checkpoint t1 = ceil(L/log(5/3) + C sqrt(L log L)): its expected number of draws in mode F and the
lower-bound sum of Section 6.2, both divided by the leading term K sqrt(L), and for L <= 300 the change of each
probability of V divided by eta, which stays below 1 (at most 0.34); and E min(tau, n) / (2 sqrt(2n/pi)) up to
n = 20000. The ratios approach 1 slowly (at L = 1000: 1.087 for the policy, 0.976 for the lower-bound sum); this
agrees with the constant of Theorem 1(d) and does not prove it.

Command: `python3 check_infinite_time_independently.py`. Expected last line: `PASS: 31424 checks`.
Run time: 13 to 35 s.

## What the programs do not show

Theorem 1(b) (uniqueness), Theorem 1(c) (infinite expected duration of every exact policy), Corollary 5.2 on
finite memory, the lower bounds of Theorem 1(d) and (e), which concern all policies, and the asymptotic statement
of Theorem 1(d) rest on the written proofs only. The programs compute the literal game, for finitely many
policies and finite horizons.
