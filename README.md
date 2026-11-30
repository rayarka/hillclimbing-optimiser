# Hill Climbers

Four optimizers climb real city terrain. You watch them and see how each one behaves.

Cities: **Singapore**, **Barcelona**, **Paris**.
_These are the just the cities I have happened to visit for holiday since creating this project cause I wanted to find the best viewpoints in the city_ 😅

Live page: https://rayarka.github.io/hillclimbing-optimiser/
Link to one city: add `#singapore`, `#barcelona` or `#paris` to the address.

## What it shows

A hill-climbing problem is the same as a training problem for a neural network. Only the terrain is different.

- The map is a height map of the city.
- The **loss** is the negative of the height. A low loss means a high place.
- The **gradient** is the slope under the climber. It points uphill.
- A **local minimum** is the top of any hill. The **global minimum** is the highest point on the map.
- Each climber moves in steps. Each step uses only the slope at its own position. The climber cannot see the rest of the map.

A good optimizer reaches the highest point. A poor one stops on a small hill, or never stops.

## The four optimizers

| Optimizer | How it moves | Good at | Weak at |
|---|---|---|---|
| **SGD** | Step = learning rate × slope. | Simple and predictable. | Flat ground (small slope = small step). Small hills trap it. |
| **Momentum** | Keeps a running average of past slopes. | Rolls over small hills. Builds speed on flat ground. | Can overshoot the top. With noise it can fail to settle. |
| **AdamW** | Scales each axis by its recent slope size. | Uneven terrain. Common choice for training language models. | Rotation changes its path. Weight decay is set to zero here, so it is plain Adam. |
| **Muon** | Takes the direction of its momentum. Discards the size. Every step has the same length. | Steady progress on flat ground. | Does not settle unless the step size decays. |

## What you can change

- **Start point.** Click the map. Or use a place chip. Or press **Random start**.
- **Learning rate (η).** The step size.
- **Momentum β.** How much past slope the climber keeps.
- **Steps.** The number of moves (4000 by default).
- **Noise.** Random error added to the slope. It is the same for all climbers at the same start.
- **Rotation.** Turns the map axes. SGD, Momentum and Muon do not change. AdamW does.
- **Blur.** Smooths the terrain. Small hills disappear. With **anneal** on, the blur reduces during the run.
- **Cosine decay.** Reduces the step size over the run.
- **Benny Hill mode.** Faster playback and an optional sound clip while a climber moves wildly.

Each city has guided scenarios (the chips under the map). Each one sets the controls for you and shows a short explanation.

## Use of the page

1. Open the page. A short tour starts on the first visit. You can skip it. Use the **Tour** button to see it again.
2. Pick a city.
3. Click the map, or choose a scenario.
4. Read the **Results** panel. It shows the final height of each climber and whether it reached the true summit.

A climber has **arrived** when it ends within about 5 m of the hilltop that a steady uphill walk from its final position would reach.

## Data

- Elevation: FABDEM v1.2, University of Bristol. It is a bare-earth version of Copernicus GLO-30.
- Singapore uses a grid of about 30 m. Barcelona and Paris use 60 m, which makes the files smaller. Small hills are less sharp on a 60 m grid.
- Each map is a cropped area, not the whole city.
- Hill names are approximate. FABDEM is not survey data.
- Data licence: see `NOTICE.md`.

## Files

- `index.html` is the finished page. Do not edit it. It is made by the build script.
- `src/template.html` is the page source (text, style, code, tour).
- `regions/` holds one config file for each city (text, colours, map labels, pins, scenarios).
- `data/` holds the terrain files (`<city>.bin`).
- `assets/` holds the Phoenix icon and the optional sound clip.
- `scripts/` holds the build and data tools.

## Build and test

```
python3 scripts/build.py
python3 -m http.server 8000
```

Open http://localhost:8000. Use this server to test Barcelona and Paris. These two cities load from `data/` and do not work when you open `index.html` from disk.

To add a city or to change text and design, read **`RUNBOOK.md`**.

## Publish

Upload the whole folder to GitHub Pages. Make sure the `data/` files are in the repository.

## Credits

- Idea: **Kaley Brauer**, who made *SF Hill Climbers*. This page is a remix. Follow her: https://x.com/kaleybrauer/
- Made by **Arka Ray**. Small experiments: https://x.com/fewshotray
- The small bird icon on the page is the logo of **Phoenix Family** of models by HTX!

## We are hiring

HTX is hiring. The work is to make models better for Singapore. It also includes decisions such as which optimizer works best on our new GB300 GPUs.

To ask about a job, contact Arka Ray on LinkedIn: https://www.linkedin.com/in/arka-ray
