# Why binary search halves the work

## S01: One comparison, many candidates

| Line | Spoken line | Visual action | On-screen text | Tags |
|---|---|---|---|---|
| S01-L01 | Imagine sixteen sorted numbers behind sixteen closed cards. | Reveal sixteen closed cards in one ordered row. | 16 sorted cards | narrative |
| S01-L02 | A linear scan turns over cards one at a time. | Turn over the leftmost card, then pause. | one card per check | claim:C01 |
| S01-L03 | We will finish by counting how many halvings reach one item. | Bank an empty step counter at the edge of the row. | end: count the halvings | narrative |
| S01-L04 | If the middle card is too small, which cards can you rule out? | Mark the middle card and hold for a prediction. | Which cards can go? | narrative |

## S02: Halve the window

| Line | Spoken line | Visual action | On-screen text | Tags |
|---|---|---|---|---|
| S02-L01 | Check the middle card. If it is too small, the left half cannot hold the target. | Reveal the middle value and grey the left half. | too small: drop left half | claim:C02 |
| S02-L02 | Each comparison keeps one half of the remaining window. | Collapse the rejected half while the kept half stays fixed. | keep one half | claim:C02 |
| S02-L03 | For sixteen items, how many halvings reach one item? | Show the row and a blank step counter. | 16 to 1: how many steps? | narrative |
| S02-L04 | Four halvings take sixteen items to one. | Fill the step counter with four marks. | 4 halvings | claim:C03 |
