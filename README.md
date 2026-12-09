# Haoran Yu · Creative Practice with AI

Semester portfolio for DDA500 Creative Practice with AI, built from the [portfolio-cpai template](https://github.com/languel/portfolio-cpai).

| Folder | Work |
| --- | --- |
| [01-essay/](assignments/01-essay/) | **Text** · *Survival Beyond Human Values* |
| [02-code/](assignments/02-code/) | **Code** · *Nicole · Riichi Club* |
| [03-image/](assignments/03-image/) | **Image** · *Can AI Make Art?* |
| [04-video/](assignments/04-video/) | **Video** · *The Line We Drew* and *The Missing Moment* |
| [05-final/](assignments/05-final/) | **Final** · *The Night Library* |

## Build and preview

```sh
python3 portfolio/build.py
python3 scripts/check_portfolio.py
python3 -m http.server 8000 --bind 127.0.0.1
```

Then open http://localhost:8000/portfolio/. Pushing to `main` deploys to GitHub Pages through `.github/workflows/pages.yml` (Settings → Pages → Source: GitHub Actions).
