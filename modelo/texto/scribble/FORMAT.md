# The two texts that come out of a drawing

## drawing.json: what is there, and where

```json
{
  "size": [1500, 1000],
  "things": {
    "coin": { "is": "yellow circle", "at": [[830, 405, 55, 53], [761, 406, 55, 53]] },
    "ground": { "is": "green rect", "at": [[85, 847, 746, 101]] }
  }
}
```

- `size` is the width and height of the drawing.
- Each thing has the name that was written next to it. Without a name, it keeps its color and shape, such as "red circle".
- `is` is what it looks like: `hollow` when it is only an outline, then the color, then the shape. `free` is a shape without a name.
- `at` has one entry for each one: distance from the left, distance from the top, width and height.
- `title` is a loose text at the top, and `texts` are the ones that didn't name anything. Both may be missing.

## map.txt: the same as a grid

```
..............o.o...........
.............=====..........
...P........w............F..
..##############...########.

o  coin
=  platform
P  player
```

Each letter is one square, `.` is empty, and the list below says what each letter is. The first row is the top.

## Which one to use

- **A game level:** the map. Change the letters to the ones the game uses, and keep the rows as they are.
- **A page or a screen:** the list. A box inside another belongs to it, and boxes with similar tops are side by side. Use the proportions, not the exact numbers.
- **A diagram:** the list, for the boxes and their names. Lines and arrows aren't connected for you: ask what goes where if it isn't clear.
