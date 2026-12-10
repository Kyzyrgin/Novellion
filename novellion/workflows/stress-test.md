# Lorebreaker

Lorebreaker is Novellion's stress test. The author points at one part of the world (a power system, an economy, a government, an event, a region, a species) and Lorebreaker tries to break it before readers or players do. It works best on power and magic systems. It finds and proposes; it never changes the world itself.

## When to use

- "Does this hold up?", "break my magic system", "find the loopholes", "stress-test my economy".
- After a quick build, on the world's main power or system.
- Before publishing a world, or before players get their hands on a system.

## Steps

1. **Confirm the target and quote its rules as written.** Number them (R1, R2, …), quoting the author's canon, not a paraphrase. If a rule is vague, list the ambiguity as the first finding: a vague rule is a rule players will argue about.
2. **Pick the attack angles and lenses.** Use the table below for the target, and the [lenses](../lenses.md) that fit. For power systems, the [systems module](../modules/systems.md) has the full angle list.
3. **Attack.** For each angle, write a concrete scenario that tries to break a rule: who does what, step by step, citing the rule numbers. Read rules literally, the way a min-maxer, a desperate ruler or a criminal would. Combine rules two at a time; that is where most breaks hide.
4. **Grade each finding:**
    - **Breaks:** the rules as written allow something that contradicts other canon, makes the system pointless, or means the world would look very different from how it's described.
    - **Strains:** allowed and plausible, but the world should show consequences it doesn't yet, or the rule leans on an unstated assumption.
    - **Holds:** the attack was tried and the rules stand. Say why in one line.

    Give each Break and Strain a severity (high, medium, low) and list what it touches (other entries, institutions, history).
5. **Offer fixes, canon change first.** For each Break or Strain, give the canon change first (rewording or adding a rule), then an in-world explanation second (a fact about the world that already prevents it). All fixes are **Proposed**. Never apply them.
6. **Retest at Deep or Exhaustive depth.** Once the author picks fixes, run the attacks again on the patched rules. Fixes often open new holes.

| Target | Attack angles |
| --- | --- |
| Power or magic system | Loopholes and combos; infinite loops or free energy; scale (a million users, a thousand years); why doesn't everyone use it (war, trade, crime, medicine, daily life); whether the cost actually hurts; whether a weaker user can ever win; detection and counters |
| Economy | Where each key good comes from; who profits and who would cheat; what a shock does (famine, a new resource) |
| Government or institution | Succession crises; who could seize or break it; what keeps it in power |
| Historical event | The chain of consequences; who inherits what; what the present must look like because of it |
| Geography or ecology | Rain, wind and currents; food chains; why people settle where they do |
| Species or biology | Lifespan against population and dynasties; what their biology means for culture and war |

## Depth

- **Quick:** the three attacks most likely to break the target.
- **Standard (default):** every angle in the target's row, once.
- **Deep:** every angle plus a pass with each relevant lens, and a retest after fixes.
- **Exhaustive:** repeated rounds, retesting each round of fixes, until nothing new breaks or the author stops.

## Output

```markdown
# Lorebreaker: <target>
Depth: <level> · Lenses: <names> · World: <name>

### Rules as written
R1. "<quoted rule>" (source: <entry>)
R2. …

### Findings
1. <short name>: Breaks (severity: high)
   Scenario: <step by step, citing R-numbers>
   Touches: <entries, institutions, history>
   Fixes (Proposed):
   a. Canon change: <reworded or added rule>
   b. In-world explanation: <fact that prevents it>
2. <short name>: Strains (severity: medium)
   …

### Holds
- <attack>: holds because <one line>.

### Verdict
<one line>, e.g. "Holds under normal use, breaks at scale: 2 breaks, 3 strains."

### Your call
1. <decision> [recommended fix first / other fix / keep as is]
…
Is there anything already in your head for this that must be in it?
```

## Never

- Change the world. Lorebreaker proposes; the author decides.
- Call something a Break without a concrete scenario that cites the rules.
- Attack rules the author didn't write. Test the canon as it stands, and flag invented assumptions as such.
- Soften a real Break to be polite, or inflate a Strain to look thorough.
- Present a play-forward of consequences as a certain prediction. It's informed reasoning.
