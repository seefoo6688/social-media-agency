# Characters: one skeleton, any person

Drawn in canvas 2D, no libraries. Load in this order: `pen.js`, `face.js`, `rig.js`, `cast.js`.

```js
c = canvas.getContext('2d'); K = scale; textures();         // once
stage(CAST.father, x, yFeet, size, POSES.point, 1)           // draw; last number -1 = mirrored. Returns bodyPoint -> pagePoint
stage(CAST.boy, x, y, 1, mixPose(CAST.boy, POSES.stand, POSES.pointUp, t))   // motion, t from 0 to 1
at(x, y, 1.45, () => drawHead(CAST.lady.face, {yaw: 26, ex: 'smile'}))       // a head alone
STYLE.flat = true                                            // same people, flat modern look
```

| File | Holds |
|---|---|
| `pen.js` | ink lines, paint, paper / gold / wear textures, patterns, `STYLE` |
| `face.js` | a 3D head projected for any yaw and pitch; `WHO` (face numbers), `EX` (expressions) |
| `rig.js` | skeleton, arms and legs with fixed bone lengths, hands, clothes, `ITEMS` (things carried), `stage`, `mixPose` |
| `cast.js` | `CAST` (12 people as data) and `POSES` (10) |
| `check.js` | `node check.js`: every person in every pose and in between; limb lengths, reach, elbows, feet |
| `model.html` | review sheets `#1` to `#4`, or `#who,who:pose,pose:size:floor[:flat]` for a free look |
| `shot.sh` | `bash shot.sh "model.html#1" out.png 1600 1590 1.5` takes the picture |

## Make a new person
Copy an entry of `CAST` and change values only: `top.col`, `top.pat`, `face.hat`, `face.hair`, `face.beard`, `face.skin`, `fw` / `jaw` / `chin` (face shape), `es` / `ey` (eyes), `nl` / `nw` / `hook` (nose), `body.b` (size), `kid: 1` for children. Never draw a new body by hand.

## Rules learned
1. Who, feeling and pose are three separate things. Change one without touching the others.
2. Bones never change length. A pose gives the hand a target, the elbow follows.
3. The arm has no outline where it lies over the shoulder. That line is what makes a paper-doll joint.
4. Run `check.js`, then look at the picture close up. The numbers never caught an ugly face.
5. Look at every person in at least four poses, both looks and both directions before showing the owner.

`../examples/baghdad-miniature/mock/board.html` uses all of this for a simple mock-up of a reel. `scenes.js` next to it holds older backgrounds (arches, domes, palms) with old people in them: take the backgrounds only.
