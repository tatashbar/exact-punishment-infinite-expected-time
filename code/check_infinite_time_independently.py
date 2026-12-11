"""Second check of "When Exact Punishment Takes Infinite Expected Time".

Standard library only; no file access, no network.  Parts 1 to 4 use exact arithmetic
(fractions.Fraction, integers); part 5 checks the deadline arithmetic in floating point; part 6 is a
floating-point look at the two asymptotic constants.
Written separately from the JavaScript programs of this folder, with different methods:
quadratic formula with an exact rational square root and a brute-force dynamic program for the
first-passage probabilities; the stopped-likelihood identity for arbitrary history-dependent
(non-Markov) stopping rules with pseudo-random rational stop probabilities; a dynamic program
for the fair walk tail instead of the reflection formula.
"""
from fractions import Fraction as Fr
from math import comb, log, sqrt, pi, ceil, floor, exp
import sys

checks = 0


def ok(cond, msg):
    global checks
    assert cond, msg
    checks += 1


def rsqrt(x):
    """Exact square root of a nonnegative rational square, else None."""
    from math import isqrt
    n, d = x.numerator, x.denominator
    a, b = isqrt(n), isqrt(d)
    return Fr(a, b) if a * a == n and b * b == d else None


modes = ["F", "P", "M", "G"]
U = {"F": Fr(1, 2), "P": Fr(3, 5), "M": Fr(3, 20), "G": Fr(3, 10)}
D = {"F": Fr(1, 2), "P": Fr(3, 20), "M": Fr(3, 5), "G": Fr(3, 10)}
K = {"F": Fr(0), "P": Fr(1, 4), "M": Fr(1, 4), "G": Fr(2, 5)}
target = {"F": Fr(1), "P": Fr(2, 3), "M": Fr(1, 6), "G": Fr(1, 3)}

print("1. Monitoring kernel")
for i in modes:
    ok(U[i] + D[i] + K[i] == 1 and min(U[i], D[i], K[i]) >= 0, "row is a probability law")
for X in (U, D):
    ok(X["G"] ** 2 == X["P"] * X["M"], "G live probabilities are geometric means of P and M")
ok(U["P"] / U["F"] == Fr(6, 5) == 2 * Fr(3, 5) and D["P"] / D["F"] == Fr(3, 10) == Fr(3, 5) / 2,
   "P/F step ratios (3/5)*2^(+-1)")
ok(U["M"] / U["F"] == Fr(3, 5) / 2 and D["M"] / D["F"] == Fr(3, 5) * 2, "M/F step ratios")
ok(U["G"] / U["F"] == D["G"] / D["F"] == Fr(3, 5), "G/F step ratio 3/5 = exp(-log(5/3))")
ok(U["P"] / D["P"] == 4 and D["M"] / U["M"] == 4, "P/M ratio 4 per up step, 1/4 per down step")
ok(1 - K["P"] == 1 - K["M"] == Fr(3, 4) and 1 - K["G"] == Fr(3, 5), "no-kill probabilities")
ok(U["M"] / (1 - K["M"]) == Fr(1, 5), "M walk conditional on no kill has up probability 1/5")
print("   rows sum to 1; G = geometric mean of P and M on U and D; per-step likelihood ratios"
      " relative to F: P 2^S (3/5)^t, M 2^-S (3/5)^t, G (3/5)^t; conditional M up probability 1/5")

print("2. The four target probabilities (first passage to S = +1)")
# (a) quadratic formula: w = a + b w^2, smaller root (1 - sqrt(1-4ab)) / (2b)
for i in modes:
    a, b = U[i], D[i]
    disc = 1 - 4 * a * b
    r = rsqrt(disc)
    ok(r is not None, "rational discriminant")
    w = (1 - r) / (2 * b)
    ok(w == target[i], "quadratic root equals target")
    if i != "F":
        ok((1 + r) / (2 * b) > 1, "other root above one")
    else:
        ok(r == 0, "double root one in F")
print("   quadratic formula: smallest roots", [str(target[i]) for i in modes],
      "; the other root exceeds 1 in P, M, G; F has the double root 1")
# (b) brute-force dynamic program over the walk with absorption at +1 (exact), n steps
n = 120
dist = {i: {0: Fr(1)} for i in modes}
hit = {i: Fr(0) for i in modes}
for t in range(n):
    for i in modes:
        new = {}
        for s, m in dist[i].items():
            for step, p in ((1, U[i]), (-1, D[i])):
                s2 = s + step
                if s2 == 1:
                    hit[i] += m * p
                else:
                    new[s2] = new.get(s2, Fr(0)) + m * p
        dist[i] = new
for i in modes:
    gap = target[i] - hit[i]
    live = sum(dist[i].values())
    ok(0 <= gap <= live, "partial hitting sums below target, gap at most surviving mass")
    if i != "F":
        ok(live <= (1 - K[i]) ** n, "surviving mass below (1-kill)^n")
print(f"   dynamic program through {n} steps: target - partial sum lies in [0, surviving mass];"
      f" P, M, G gaps below 2^-49; F gap = P(tau > {n}) = {float(target['F'] - hit['F']):.6f}")
# (c) Catalan series: P(first passage at 2k+1) = C_k a^(k+1) b^k
for i in modes:
    s = sum(Fr(comb(2 * k, k), k + 1) * U[i] ** (k + 1) * D[i] ** k for k in range(60))
    ok(s == hit[i], "Catalan series equals the dynamic program (lengths 1..119)")
print("   Catalan series through length 119 equals the dynamic program exactly in all four modes")
ok(target["P"] + 4 * target["M"] - 4 * target["G"] == 0, "target defect zero")
print("   v_P + 4 v_M - 4 v_G = 2/3 + 4/6 - 4/3 = 0 at the targets")

print("3. Stopped-likelihood identity for arbitrary history-dependent stopping rules")
seed = 20261211


def rnd():
    global seed
    seed = (seed * 6364136223846793005 + 1442695040888963407) % (1 << 64)
    return seed >> 33


for trial in range(30):
    T = 9
    # stop probability for every prefix word (a string over 'U','D'); voluntary stop forced at T
    stopp = {}
    mass = {i: Fr(0) for i in modes}
    agg = {"sq2": Fr(0), "sq3": Fr(0)}
    words = [("", {i: Fr(1) for i in modes})]
    for t in range(T + 1):
        nxt = []
        for wd, m in words:
            p = Fr(rnd() % 7, 6) if t < T else Fr(1)
            p = min(p, Fr(1))
            stopp[wd] = p
            a, b, c, f = (m[i] * p for i in ("P", "M", "G", "F"))
            S = wd.count("U") - wd.count("D")
            ok(c * c == a * b, "c_h^2 = a_h b_h")
            if b != 0:
                ok(a == 4 ** S * b if S >= 0 else a * 4 ** (-S) == b, "a_h / b_h = 4^S")
                ok(f * Fr(3, 5) ** len(wd) == c, "G/F stopped ratio (3/5)^t")
            for i in modes:
                mass[i] += m[i] * p
            agg["sq2"] += a + 4 * b - 4 * c       # (sqrt a - 2 sqrt b)^2
            agg["sq3"] += a + 9 * b - 6 * c       # lambda = 3
            if p < 1:
                for X, sym in ((U, "U"), (D, "D")):
                    nxt.append((wd + sym, {i: m[i] * (1 - p) * X[i] for i in modes}))
        words = nxt
    ok(agg["sq2"] == mass["P"] + 4 * mass["M"] - 4 * mass["G"], "identity, lambda = 2")
    ok(agg["sq3"] == mass["P"] + 9 * mass["M"] - 6 * mass["G"], "identity, lambda = 3")
print("   30 pseudo-random rational stopping rules on all words of length <= 9 (history dependent):"
      " c_h^2 = a_h b_h, a_h/b_h = 4^S, F mass (5/3)^t times G mass, and the sum of"
      " (sqrt a_h - lambda sqrt b_h)^2 = v_P + lambda^2 v_M - 2 lambda v_G for lambda = 2, 3")
for S in range(-200, 201):
    val = Fr(2) ** S + 4 * Fr(2) ** (-S) - 4
    ok(val == 0 if S == 1 else val >= 1, "off-score relative summand >= 1")
    if S <= 0:
        ok((Fr(2) ** S - 2) ** 2 >= 1, "(2^S - 2)^2 >= 1 for S <= 0")
print("   2^S + 4*2^-S - 4 is 0 at S = 1 and >= 1 at every other integer S in [-200,200];"
      " (2^S - 2)^2 >= 1 for S <= 0")
ok(Fr(1) + 4 + 4 == 9, "|v_P + 4 v_M - 4 v_G| <= (1+4+4) eta")

print("4. First passage of the fair walk")
N = 400
dist = {0: Fr(1)}
tail = [Fr(1)]
for t in range(N):
    new = {}
    for s, m in dist.items():
        for st in (1, -1):
            if s + st != 1:
                new[s + st] = new.get(s + st, Fr(0)) + m / 2
    dist = new
    tail.append(sum(dist.values()))
for t in range(N + 1):
    ok(tail[t] == Fr(comb(t, t // 2), 2 ** t), "P(tau > t) = 2^-t C(t, floor(t/2))")
emin = [sum(tail[:n]) for n in (10, 100, 400)]
print(f"   dynamic program: P(tau > t) = 2^-t C(t, floor(t/2)) for t = 0..{N};"
      f" E min(tau, n) = {', '.join(f'{float(e):.4f}' for e in emin)} for n = 10, 100, 400"
      f" (2 sqrt(2n/pi) = {', '.join(f'{2*sqrt(2*n/pi):.4f}' for n in (10, 100, 400))})")
# gambler's ruin for the M walk conditional on no kill: up 1/5, down 4/5
p, q = Fr(1, 5), Fr(4, 5)
r = rsqrt(1 - 4 * p * q)
ok((1 - r) / (2 * q) == Fr(1, 4), "probability of ever reaching +1 is p/q = 1/4")
# two-boundary gambler's ruin from 0 between +1 and -m: reach +1 first = (1 - (q/p)^m)/(1 - (q/p)^(m+1))
for m in (1, 5, 20, 60):
    rho = q / p
    val = (1 - rho ** m) / (1 - rho ** (m + 1))
    ok(0 < Fr(1, 4) - val < Fr(1, 4) ** m, "two-boundary values increase to the limit 1/4")
print("   down-biased walk (up 1/5): reaches +1 with probability 1/4 (root and two-boundary limit),"
      " never with 3/4")

print("5. Deadline arithmetic")
gam, alp = log(4 / 3), log(5 / 3)
for L in (10.0, 50.0, 200.0, 1000.0):
    h = ceil((L + log(2)) / gam)
    ok((3 / 4) ** h <= exp(-L) / 2 * (1 + 1e-12), "(3/4)^h <= eta/2")
    lower = 2 + (L - log(12)) / gam
    # (3/4)^(h0+1) <= 9 eta  <=>  h0 >= (L - log 9)/gam - 1 = (L - log 12)/gam
    ok(abs(((L - log(9)) / gam - 1) - (L - log(12)) / gam) < 1e-9, "log 9 + log(4/3) = log 12")
    ok(h + 2 - lower <= (log(2) + log(12)) / gam + 1 + 1e-9, "deadline window")
print(f"   (3/4)^h <= eta/2 for h = ceil((L+log 2)/gamma); lower bound 2 + (L - log 12)/gamma;"
      f" upper construction h + 2; window width at most (log 24)/gamma + 1 = {log(24)/gam + 1:.3f}")
print(f"   exact parts passed: {checks} checks")

print("6. Floating-point look at the two constants (not a proof)")
Kc = 2 * sqrt(2 / (pi * alp))
print(f"   2 sqrt(2/(pi log(5/3))) = {Kc:.10f};  1/log(4/3) = {1/gam:.10f};  log(5/3) = {alp:.10f}")


def fair_tail_float(n):
    out = [1.0]
    c = 1.0  # P(tau > t): drops by the factor t/(t+1) at odd t, unchanged at even t
    for t in range(1, n + 1):
        if t % 2 == 1:
            c *= t / (t + 1)
        out.append(c)
    return out


ft = fair_tail_float(20000)
ok(all(abs(ft[t] - comb(t, t // 2) / 2 ** t) < 1e-12 for t in range(0, 200)), "float tail")


def policy(L, C, modes_to_run):
    """The policy of Section 6.3 of the paper with eta = exp(-L).  Returns, per mode, (expected acquisitions,
    V-probability deviation from the target divided by eta)."""
    eta = exp(-L)
    t1 = ceil(L / alp + C * sqrt(L * log(L)))
    h = ceil((L + log(2)) / gam)
    assert t1 < h
    res = {}
    for i in modes_to_run:
        u, d = float(U[i]), float(D[i])
        tg = float(target[i])
        dist = {0: 1.0}
        ET = 0.0
        dev = 0.0
        for t in range(0, h + 1):
            # stops at acquisition count t
            new = {}
            stopped = {}
            if t == t1:
                for s in list(dist):
                    if -alp * t1 + abs(s) * log(2) <= -L - log(2):   # e^(-alpha t1) 2^|S| <= eta/2
                        stopped[s] = dist.pop(s)
            if t == h:
                stopped.update(dist)
                dist = {}
            for s, m in stopped.items():
                ET += t * m
                dev += m * (1 - tg ** (1 - s))
            for s, m in dist.items():
                if m < 1e-300:
                    continue
                for s2, p in ((s + 1, u), (s - 1, d)):
                    if s2 == 1:
                        ET += (t + 1) * m * p      # first-hit stop after acquisition t+1
                    else:
                        new[s2] = new.get(s2, 0.0) + m * p
                # kill: terminates at acquisition t+1, counted in the mean
                ET += (t + 1) * m * float(K[i])
            dist = new
        res[i] = (ET, dev / eta if eta > 0 else float("nan"))   # F only when eta underflows
    return res, t1, h


C = 5.0   # the constant of the checkpoint t1 in Section 6.3 of the paper
print(f"   policy of Section 6.3 with C = {C}: F mean acquisitions, and for P, M, G the change of the V"
      f" probability divided by eta (must be <= 1)")
print("      L      t1      h   E_F[T]   E_F[T]/(K sqrt L)  lowerbound/(K sqrt L)  devP/eta  devM/eta  devG/eta")
for L in (61.0, 100.0, 200.0, 300.0, 1000.0):   # t1 < h holds for L >= 50 when C = 5 (Lemma 6.3)
    run = ["F", "P", "M", "G"] if L <= 300 else ["F"]
    res, t1, h = policy(L, C, run)
    eta = exp(-L)
    lastt = floor((L - 3 * log(L)) / alp)
    lb = sum(max(0.0, ft[t] - 9 * exp(alp * t - L)) for t in range(0, lastt + 1))
    ET = res["F"][0]
    devs = "  ".join(f"{res[i][1]:8.4f}" if i in res else "     n/a" for i in ("P", "M", "G"))
    for i in ("P", "M", "G"):
        if i in res:
            ok(0 <= res[i][1] <= 1 + 1e-9, "relaxed caps hold")
    print(f"   {L:6.0f} {t1:6d} {h:6d} {ET:9.3f} {ET/(Kc*sqrt(L)):12.4f} {lb/(Kc*sqrt(L)):20.4f}       {devs}")
print("   pure fair-walk check of the leading term: E min(tau, n) / (2 sqrt(2n/pi))")
for n in (100, 1000, 10000, 20000):
    e = sum(ft[:n])
    print(f"      n = {n:6d}: {e/(2*sqrt(2*n/pi)):.6f}")
print(f"PASS: {checks} checks")
