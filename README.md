# When Exact Punishment Takes Infinite Expected Time

Tohid Atashbar. Version v1.0, 11 December 2026. Not yet peer reviewed.

Archived on Zenodo: https://doi.org/10.5281/zenodo.25101389 (all versions). Version 1.0: https://doi.org/10.5281/zenodo.25101390 .

## What this is

A paper (`paper/inftime.pdf`, with its LaTeX source `paper/inftime.tex`) and the programs that check the
arithmetic of its game, with their saved outputs.

- `paper/`: the paper and its source.
- `code/`: two JavaScript programs (run with Node.js) and one Python program, the data file `game.json`, and
  `README.md`, which describes every program.
- `code/outputs/`: the saved output of each program.

## Summary

The paper constructs a game with nine players and finitely many states and actions, with rational payoffs and
transition probabilities. Eight testers form four pairs, indexed by modes F, P, M, G; the ninth player is an
enforcer. If exactly one tester signals, a monitor starts in the mode of the signaler's pair, and all players
are told only that the monitor has started. At each later date the enforcer stops, which gives the mark V, or
continues and observes a draw U or D, or the terminal event K, with probabilities that depend on the hidden
mode. The all-Plain profile with an enforcer policy is a Nash equilibrium exactly when the probability of V in
each mode equals a prescribed number (1, 2/3, 1/6, 1/3), and an eta-Nash equilibrium exactly when each of these
probabilities is within eta of its target.

Theorem 1 of the paper:

1. Existence. Stopping when the number of U first exceeds the number of D is exact; under it play ends with
   probability one after every unilateral signal.
2. Uniqueness. Every exact policy, whatever its memory and randomization, induces the same law of play in every
   mode as this first-hit policy.
3. Infinite expected duration. In mode F the score is a fair random walk, and every exact punishment lasts until
   its first passage to level one, which is finite with probability one and has infinite mean. So no enforcer
   with finitely many memory states and a rule that does not depend on the date is exact (Corollary 5.2).
4. Expected duration under slack. If every deviator may gain at most eta, the least worst-mode expected duration
   is K sqrt(log(1/eta)) + O(sqrt(log log(1/eta))) as eta tends to 0, with K = 2 sqrt(2/(pi log(5/3))) = 2.2327;
   an explicit lower bound holds for every eta in (0, 1), and the upper bound
   K sqrt(log(1/eta)) + 2.86 sqrt(log log(1/eta)) + 3.2 holds for every eta <= e^-61.
5. Sure deadline under slack. The least deadline that holds with probability one lies between
   2 + (log(1/eta) - log 12)/log(4/3) and ceil(log(1/eta)/log(4/3)) + 2 for every eta in (0, 1).

The proofs rest on a stopped Hellinger identity: the live draw probabilities of mode G are the geometric means
of those of P and M, so v_P + 4 v_M - 4 v_G is a sum of squares over the stopped words, and exactness forces
every voluntary stop to the score one.

## What is not claimed

- The results concern one game; nothing is claimed for other games.
- The upper bound for the expected duration is proved only for eta <= e^-61, and the lower and upper bounds
  differ by O(sqrt(log log(1/eta))). The least deadline is determined only up to a window of width less
  than 9.7.
- The equilibrium notion is Nash equilibrium; subgame perfection is not considered. The game has an exact Nash
  equilibrium; the results concern the duration of the punishment after a unilateral signal, and the prescribed
  path ends at the first date.
- Uniqueness is uniqueness of the law of play, up to events of probability zero. Finite memory is excluded only for rules that do not depend on
  the date.
- The programs check the arithmetic of the game and of finitely many policies; their floating-point part is an
  illustration, not a proof.
- The results have not yet been peer reviewed.

## Relation to earlier work

One policy for several hidden environments is the setting of multiple-environment Markov decision processes
(Raskin and Sankur, 2014), where a Pareto-optimal vector of reachability probabilities may require infinite
memory; Chen, Forejt, Kwiatkowska, Simaitis and Wiltsche (2013) show that exact targets for several objectives
may require infinite memory even in stopping games, where termination is uniformly geometric. Exact simulation
by stopping on independent observations is the subject of Bernoulli factories (Keane and O'Brien, 1994; Nacu
and Peres, 2005). The identity of the paper is a stopped form of the Hellinger affinity used in sequential
analysis (Greenshtein and Torgersen, 1997; on expected sample sizes see Wald and Wolfowitz, 1948), and the first-passage facts for
the simple random walk are classical (Feller, 1968). What the paper adds is the game, the uniqueness and the
infinite mean of the exact punishment although it ends with probability one, and the two-sided bounds for the
relaxed problem.

## How to run

The JavaScript programs need Node.js with BigInt support; the Python program needs Python 3.8 or later and uses
only the standard library. `code/README.md` gives the command of each program, the statements of the paper that
it supports and the output that it prints. Run every command from the folder `code/`:

- `node check_stopped_likelihood.js` checks the draw probabilities, the targets, the identity and the deviation
  bounds for the first-hit policy with every deadline from 0 to 72.
- `node check_first_passage.js` checks the first-passage probabilities in Catalan form up to length 129.
- `python3 check_infinite_time_independently.py` checks the same quantities by other methods, the identity for
  30 history-dependent stopping rules, and gives a floating-point look at the asymptotic constants.

All checks are exact (JavaScript BigInt fractions, Python fractions), except the floating-point part of the
Python program. The saved outputs are in `code/outputs/`.

## How to build the paper

Run `pdflatex inftime.tex` three times in `paper/`. The reference list is written out in the source, so no
bibliography program is needed.

## How this work was carried out

The modeling work in this paper was carried out by the author with the use of two AI systems, Claude Fable 5.2
(Anthropic) and Astra 6.2 (OpenAI), inside his own AI modeling tool, Economic Modeling Studio ("The Studio"),
https://github.com/tatashbar/Economic-Modeling-Studio, under the author's direction and step-by-step guidance;
see the section of that name in the paper. The author has read the statements of the results and followed the overall structure of the proofs, but has not checked every argument line by line. The line-by-line verification was delegated to separate AI-assisted checks of the arguments, with corrections where needed. The author is responsible for the content and for any errors.

The views expressed are those of the author and do not necessarily represent the views of the IMF, its Executive
Board, or IMF management.

## Licence

Paper, saved outputs and text: CC BY 4.0. Programs: MIT License. See `LICENSE`.

## How to cite

Atashbar, T. (2026). *When Exact Punishment Takes Infinite Expected Time.* Version 1.0, 11 December 2026. https://doi.org/10.5281/zenodo.25101389 (all versions); https://github.com/tatashbar/exact-punishment-infinite-expected-time.

> This repository is part of the **experiments** I run in [my AI Studio](https://github.com/tatashbar/Economic-Modeling-Studio) using different AI models. I choose each problem, propose an approach, and guide the work step by step. I follow the main reasoning and decide whether to accept it, reject it, or suggest an alternative. I generally review the text and code at a high level, looking more closely when needed. So if you ask me about a specific detail later, I'll probably need to revisit it to refresh my memory. Any errors are mine. The results have not yet been peer reviewed.
