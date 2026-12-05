# WardrobeOfRiches

A text-based game about optimizing your closet through donating, reselling, shopping, and thrifting!

## ▶ Play it in your browser

**https://srao32yay.github.io/WardrobeOfRiches/**

No install needed. The game runs in the page using Python in the browser ([PyScript](https://pyscript.net)). The first load can take a few seconds while Python starts.

![The Wardrobe of Riches running in the browser, with the inventory panel on the right](screenshot.png)

## How to play

1. Open the link above, wait for "Loading Python…" to go away, then **click inside the black box** so you can type.
2. When a blue question appears, type your answer and press **Enter**. Anything typed before the question appears is ignored.
3. First you build your closet by naming 15 clothing items: 3 you **LOVE**, 6 you feel **MEH** about, and 6 you **DISLIKE**.
4. Then pick an option from the menu by typing its letter:
   - **a) donate**: give an item away for closet space (no money).
   - **b) resell**: write a listing. More questions answered = more money ($10–$25). More characters written = it sells faster (1–7 days).
   - **c) shop**: buy brand-new items ($30–$100). Pricier items are more likely to be LOVED.
   - **d) thrift**: buy secondhand items ($10–$35). Cheaper, but you might DISLIKE them.
   - **e)** view your closet, **f)** view active listings, **g)** exit. These don't use up a day.
5. **You win** when you have **zero DISLIKE items** and **more LOVE items than MEH items**, while keeping between 10 and 25 items. You start with $20.

Tips for the web version:
- Your inventory (money, day, every item, and active listings) is always shown on the right. Use **Hide inventory** / **Show inventory** to toggle it.
- Scroll back through the game with your mouse wheel or trackpad over the black box, or use **▲ Scroll up**, **▼ Scroll down** and **⤓ Back to latest**.
- To play again, reload the page.

## Play in a terminal instead

The same `game.py` also runs as a normal terminal game:

```bash
python3 game.py
```

## Files

- `game.py`: the game.
- `index.html`: the web page that loads `game.py` with PyScript and adds the inventory panel and scroll buttons.
- `mini-coi.js`: a small helper ([mini-coi](https://github.com/WebReflection/mini-coi)) that lets typing (`input()`) work on GitHub Pages.
