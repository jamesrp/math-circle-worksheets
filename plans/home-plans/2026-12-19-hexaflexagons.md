# Home plan: hexaflexagons

Weekend of December 19 and 20, 2026 (James picked it December 11), at the kitchen table: James with Jay, Rose and perhaps the neighbor or another friend. **Untried:** nobody has folded these strips yet, and the timings are guesses. Print the two strip pages at the end. Everyone folds a strip of triangles into a hexagon that has a third, hidden face; Rose colors each face as it turns up; Jay and the neighbor chase the six-face version and map which faces show up together. The folding and the three-face facts below are checked by [src/hexaflexagon_check.py](src/hexaflexagon_check.py), which simulates the paper; the six-face map is Gardner's, as marked.

## At the table

- **Build:** crease every line both ways first. Then lay the strip numbers up and, at each fold, lift the long end and lay it over on top. Glue the last triangle onto triangle 1. The pictures on each strip page show every fold.
- **Flex:** push two neighboring triangles together so the hexagon folds into a three-pointed star, then open the middle from the top, like a flower. If it won't open, turn it a sixth of a turn and pinch the next corner.
- **Three-face:** 3 colors. Every flex keeps one color you could see and brings out the other. Every two colors show together (top and bottom).
- **Six-face:** 6 colors, but three are shy. The usual trap is circling through the same three colors. The way out: keep flexing at the same corner until it won't open, then move one corner over.
- **Picture trick:** draw a picture across the top face. When that color is back on top with the *other* color underneath, the picture is scrambled; with the first color underneath, it is whole again.
- Stop on a high point: the first white face, Rose coloring the third face, or the last shy face of the six.

## The mathematics, for you

1. **Faces are counted by sides (checked).** After gluing, the three-face strip has 9 triangles, so 18 triangle sides can show; a face is 6 sides, so there are 3 faces, and the simulator finds exactly 3 that partition the 18. The six-face strip, folded in pairs first, has 18 triangles and 36 sides, and they split into 6 faces of 6. The strips close up because six 60° corners make a full turn, and the folds every third triangle wind the strip around the centre.
2. **The three-face flexagon (checked).** A position is an ordered pair (top face, bottom face): 6 positions. In each position exactly one of the two sets of alternate corners opens. Each flex keeps one visible face and replaces the other with the hidden one, so the map of "which faces can show together" is a triangle: all three pairs. Each face shows on top in two looks, one with each other face underneath; between them every one of its six triangles has a different corner at the centre, so a drawing made in one look is scrambled in the other. If the three folds don't all go the same way, the strip still closes into a hexagon but never opens.
3. **The six-face flexagon (published, not simulated).** Martin Gardner's December 1956 *Scientific American* column, and Wikipedia's "Flexagon" article: flexing at the same corner while it opens, then moving one corner over (the Tuckerman traverse), shows the faces in the order 1, 3, 6, 1, 3, 2, 4, 3, 2, 1, 5, 2 and is back at 1 after 12 flexes; faces 1, 2, 3 show up three times as often as 4, 5, 6. Consecutive faces in that list give the map (the script checks this reading): the triangle 1-2-3 with a flap on each edge. 4 shows only with 2 and 3, 5 only with 1 and 2, 6 only with 1 and 3, and two shy faces never show together: 9 of the 15 possible pairs. The children's colors won't match these numbers; the shape of the map is the point. The simulator folds this strip correctly but its flex rule lets through more pairs than real paper does, so trust the paper and Gardner here.
4. **Why it is good math.** The children explore a state space by hand: positions, moves between them, and a map (a graph) they draw. The three-face map is complete; the six-face map is not, and finding which pairs are missing is a real puzzle with a short answer.

**What children might find.** By experiment: a white face appears; some corners won't open; three colors and no fourth; on the six-face strip, the same three colors coming round again. As conjectures: "every flex shows a new color" (false on the six-face), "all six colors are equally easy" (false), "every two colors can show together" (true for three, false for six). As explanations: 18 sides make 3 faces of 6; the six-face map drawn as dots and lines, with six of the fifteen possible lines missing (three of them between shy colors).

## Materials and setup (10 minutes)

- The two strip pages at the end, printed at actual size (each page has a 50 mm check bar). Plain printer paper folds and flexes well. Three strips per page: page 1 for everyone, page 2 for Jay and the neighbor (and James).
- Scissors, a glue stick (tape works but is stiffer), crayons or colored pencils in 6 colors. Markers can show through thin paper.
- Cutting a strip is two long straight cuts and the two slanted ends. Cut them ahead if time is short.
- Before they come to the table, build one three-face flexagon yourself and color the top and bottom. It takes about 5 minutes and is the launch.

## The route

Each part stands alone. Stop after any of them and pick up anywhere next time.

**1. Launch (3 minutes).** Hold up your flexagon. "How many sides does a piece of paper have?" Show the red side, turn it over, show the blue side. Pinch, open: white. "This paper has three faces. Let's make some."

**2. Build the three-face flexagon (10 minutes).** Everyone, page 1. Crease every line both ways, then follow the pictures: lift the long end and lay it over on top at 2|3, 5|6 and 8|9, then glue 10 onto 1. Rose folds hers with a hand on the strip when she wants it; the second fold is the tricky one, because its numbers face down. *Watch for* a fold tucked under instead of over: it still makes a hexagon, but one that never opens. Unfold and refold so every fold goes over the top.

**3. Color as you find (10 minutes).** Rose is the color keeper: she chooses a color for the top and colors it, then the bottom. "Can you find a face that isn't colored?" They pinch until the white face appears and Rose colors it. "Is there a fourth color hiding?" Let them hunt. *Watch for* corners that won't open: turn a sixth and try the next corner.

**4. The map (5 minutes).** "Which colors can you see at the same time, top and bottom?" Draw a dot of each color on scrap paper and join two dots when the children have seen those colors together. The three-face map is a triangle: every pair.

**5. The six-face flexagon (20 minutes or more; Jay, the neighbor).** Page 2. Fold every dashed line with the blank sides touching, then fold like the small one at 4|5, 10|11 and 16|17, and glue 19 onto 1. Color top and bottom, then flex: each white face gets a new color. Keep a map like Move 4. "How many colors are there? Do they all come up equally often? Which pairs never show together?" Hints only if asked, one at a time: "Keep pinching at the same corner until it won't open, then move one corner over." "Count how often each color shows." To find (Gardner): 6 colors, three common and three shy; each shy color shows with only two of the common ones; the map is a triangle with a flap on each side, and no two shy colors ever meet.

**6. Picture puzzle (stretch, any age).** On the three-face flexagon, draw one big picture across the whole top (a face with eyes and a smile). Note the color underneath. Flex until the picture's color is back on top with the other color underneath. "What happened to the picture?" Then: "Can you make it whole again?" (Get the first color back underneath.) Jay and the neighbor can try it on the six-face strip, or race: "Fewest flexes to see all six colors?" (Gardner's round trip visits all six in 12 flexes; whether fewer works is theirs to settle.)

**When to stop.** On a high point: the first white face, the last shy color, or the scrambled picture coming back. Next time, start at Move 5 or 6, or try a strip of a different length to see what other flexagons exist.
