# Undervisited Radar

![make.fun](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4.svg)
![rank](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/asasassa1/roblox-radar/rank.svg)
![reward](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/asasassa1/roblox-radar/reward.svg)

Entry for the make.fun bounty
[Undervisited Radar: Rank the Next Roblox Breakout](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4).

`main.py` (Python 3 standard library only, no network) reads each
snapshot in the input directory and writes the eligible games
(under 25,000 visits) likeliest to break out, best first.

## Approach

- **Week drift first.** Established games (25,000+ visits) reveal
  whether the whole week is rising or falling: recent daily visits
  versus the first week. In a falling week almost nothing breaks
  out, so the pick list shrinks — down to empty — instead of
  guessing; in a rising week it grows to the full ten.
- **Sustained growth over spikes.** Games are ranked by recent
  visit level plus the Theil–Sen slope of log daily visits, which a
  one-day spike barely moves, so fading launches and spike games
  sink below steady growers.
- **Staying power.** Favorites share adds a small bonus, and games
  that have been out a long time without breaking out are mildly
  penalized.

Output is deterministic: identical input bytes always produce
identical output bytes.
