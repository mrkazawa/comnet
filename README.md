# Computer Network (Jaringan Komputer) · ISB02503303

Class website: https://mrkazawa.github.io/comnet/

Lessons with simulations and quizzes, class activities, assignments with rubrics, and the OBE documents of the course. Information Systems, Universitas Ciputra.

## Where to change what

| Folder | Content |
| --- | --- |
| `rps/` | Outcomes, modules, assignments, rubrics, week plan, accreditation answers |
| `book/` | Lessons, quizzes, class activities, drawings |
| `docs/assets/` | Styles and simulations |
| `tools/` | Page generator, completion codes, quiz export for Moodle |

The pages in `docs/` are generated. Do not edit them by hand.

## Build

```
pip install -r requirements.txt
python rps/check.py
python tools/gen_site.py
zensical serve
```

A push to `main` runs the checks, builds the site and publishes it to the `gh-pages` branch. If a check fails, nothing is published.

## For the lecturer

```
python tools/code.py check answers.csv 3 > result.csv
python tools/moodle.py quiz-export
```

The first command checks completion codes of week 3. The second writes one Moodle question file (GIFT) per week. Exam versions and answer keys are not in this repository.
