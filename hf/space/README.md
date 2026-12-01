---
title: repro-2508.18741
emoji: 📉
colorFrom: green
colorTo: blue
sdk: static
pinned: false
license: mit
short_description: "Table 6 of arXiv:2508.18741: slope -1.001 vs -1.00"
---

# Reproduction: Table 6, arXiv:2508.18741

Static page reporting the reproduction of the `n⁻¹` excess-MSBE scaling claim.

* **Verdict**: VERIFIED
* Slope −1.001 (paper −1.00), CI [−1.048, −0.954] (paper [−1.05, −0.95])
* `n × excess MSBE` spans exactly [0.385, 0.443]
* All 4 width/data regimes exclude −½

Code: <https://github.com/jomasego/repro-2508.18741>
