# The World in One Day — Thursday 26 November 2026

[![News 26 Nov 2026](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126)
[![Rank](https://make.fun/badge/news-image-20261126/akbare12/news-26-b184-numbers/rank.svg)](https://make.fun/bounty/news-image-20261126)
[![Reward](https://make.fun/badge/news-image-20261126/akbare12/news-26-b184-numbers/reward.svg)](https://make.fun/bounty/news-image-20261126)

One image summing up the world's news of **Thursday 26 November 2026**:
50 stories across 10 regions, drawn from Reuters, AP, BBC, Al Jazeera, ONS,
FCC and UKMTO reporting of that day.

## The day in three heroes

1. **Macy's 100th Thanksgiving Parade postponed** — the first weather delay
   in the parade's history; storm gusts hit 60 mph in New York City and the
   centenary parade moves to Saturday 28 November, 08:30 ET.
2. **Tankers hit by mines in the Strait of Hormuz** — the IRGC claims two
   tankers struck sea mines, a 2M-barrel supertanker among them; the claim is
   unverified, and Brent crude jumped as the Iran war widened.
3. **Markets rebound on tariff relief** — STOXX +1.6% as Trump's new levies
   on 14 partners look milder than feared; Wall Street shut for Thanksgiving.

## Inside the image

- **DATE CHECK — NOT 26 NOV:** seven stories that are often misdated
  (COP31 failed 22 Nov, Shenzhou-24 launch 25 Nov, Cairo tanker 31 dead
  25 Nov, Cartagena hostages freed 25 Nov, Australia–Solomon pact 25 Nov,
  UK energy +26% 25 Nov, Huawei convicted 24 Nov).
- **10 cards:** Gaza, Kyiv, Bogor, Netanyahu, North Korea, SpaceX Starmind,
  UK migration, Russia's military budget, the Bangkok oil depot blast, and
  the German synagogue-plot arrests — each tagged [C] confirmed, [R]
  reported or [CL] claim.
- **World map** with nine city pins, from New York to Sydney, and the
  synagogue-plot pin placed on Cologne, where the arrests happened — never
  Berlin. Java is drawn thick so Indonesia reads clearly at a glance.
- **ALSO TODAY — 37 more stories**, from Guinea-Bissau's delayed elections
  to the Bank of Korea's rate rise to 3.25%.

## How it is built

`gen.py` (Pillow, build time only) renders `entry.png` at 1024×1024 and
asserts the layout before it writes the file: DATE CHECK contents, hero
wording, deck lengths, art/text separation, and every map pin sitting on
drawn land. `main.py` is standard library only and copies `entry.png` to
`MAKEFUN_OUTPUT_DIR`, verified byte for byte.

## License

MIT — see [LICENSE](LICENSE).
