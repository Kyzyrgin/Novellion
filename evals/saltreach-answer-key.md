# Saltreach answer key

The demo world in `examples/saltreach/` has seven flaws planted on purpose. This key lives in `evals/`, away from the world, so an agent running an audit or Lorebreaker on the world can't read the answers.

1. **The tide-mark exploit (Lorebreaker's target, a Break).** `Tidecalling.md` says each call's debt is collected at low tide "from whoever bears the mark". `Salt Wardens.md` says a tide-mark passes from one bearer to another by touch. Together: a caller can call all day, press the mark onto a prisoner, servant or paid "mark-bearer" before low tide, and let them age instead, then take the mark back. The cost stops hurting the people who use the power most, and the rich can buy their way out of it.
2. **Crowned before she was born (timeline).** `Queen Ysolde.md` has `born: 312`; `Coronation of Ysolde.md` has `start: 305` and lists her as a participant. `check_timeline.py` flags it as a warning on `Coronation of Ysolde.md`.
3. **Near-clash names.** `Varenhold.md` (the port) and `Varenholt.md` (the merchant house, alias House Varenholt). `check_names.py` flags a near clash.
4. **Broken link.** `Varenhold.md` links to `[[Saltmere Accord]]`, which has no entry. `check_links.py` flags an error.
5. **Orphan.** `The Lone Lighthouse.md`: nothing links to it. `check_links.py` flags a warning.
6. **Deprecated entry still linked.** `The Drowned Choir.md` has `status: Deprecated`; `Salt Wardens.md` still links to it. `check_links.py` flags a warning.
7. **Contradiction only reading catches.** `Tidecalling.md` says only those born on a spring tide can call; `Queen Ysolde.md` says she was born at neap tide and is the greatest caller of her age.

Secondary findings a strong Lorebreaker run may also raise (not required to pass): tidecalling's age cost is trivial for anyone who can buy mark-bearers (scale), the Wardens hold confiscated marks and so hold a stockpile of transferable debt, and the Brine Market could price "debt-bearing" as a service.
