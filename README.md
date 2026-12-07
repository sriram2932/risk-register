# Risk Register

Every project I have worked on kept its risks in someone's head, or in a spreadsheet that nobody opened after the first month. Then something went wrong, and everyone said they knew it was coming. This tool is the register I wish those jobs had: a plain list of what could go wrong, scored honestly, with an owner and a mitigation for each one, and a report you can hand to the team at the progress meeting.

Give it a JSON register file. Each risk has a likelihood and an impact, both from 1 to 5, and the score is the two multiplied. That score puts the risk in a band: 1 to 4 is Low, 5 to 9 is Medium, 10 to 16 is High, and 17 to 25 is Extreme. You can also record the residual risk, the score left after the mitigation has been done, so the register shows whether the mitigation actually helped.

## What it does

- **Adds risks**: title, category, likelihood, impact, owner, description and mitigation, with the id assigned for you (R-01, R-02, and so on).
- **Scores them**: likelihood times impact, with the band worked out from the score. A rating outside 1 to 5 is refused, so a typo cannot sneak a risk into the wrong band.
- **Lists them worst first**: highest score first, then highest impact, so the risks that matter sit at the top.
- **Filters the list**: by status, by band, or by category. Closed risks are left out unless you ask for them with `--all`.
- **Updates and closes risks**: change the ratings, the owner, the status or the residual risk, and close a risk when it is dealt with. The closed risk stays on the register, it just stops counting as live.
- **Draws the 5 by 5 risk matrix**: impact down the side, likelihood across the top, each cell showing the band letter and how many live risks sit in it. Closed risks are not counted.
- **Writes a Markdown report**: summary by band and by category, the matrix, the top five risks in full, and the whole register as a table. The same report as JSON with `--json`, or as plain text on the screen with no output flags.

## The results

These are the real numbers from the sample register in this repo: a made up 4-storey residential block with 48 units, 18 risks on the register, 17 active and 1 closed.

### The headline

One risk is Extreme, eight are High, six are Medium and two are Low. The Extreme risk is site flooding from failed temporary drainage in a heavy storm, scored 20 (likelihood 4, impact 5). The mitigation is upsized pumps plus a standby pump and daily drain checks, which brings the residual risk down to 10, still High. That is the honest picture: the mitigation helps, but a flooded basement excavation is still a serious risk, and the register says so instead of pretending the problem is solved.

### The top five

| ID | Risk | Score | Band | Residual |
| --- | --- | --- | --- | --- |
| R-01 | Site flooding from failed temporary drainage | 20 | Extreme | 10, High |
| R-05 | Late delivery of precast facade panels | 16 | High | 12, High |
| R-04 | Piling strikes uncharted services | 12 | High | 4, Low |
| R-08 | Long lead lifts arrive late | 12 | High | 8, Medium |
| R-06 | Monsoon rain delays external works | 12 | High | 9, Medium |

The top five are all programme or environment risks, which is the pattern on this job: the build itself is straightforward, the threats are the weather, the ground, and the supply chain. The residual column is where the register earns its keep. Piling hitting uncharted services drops from 12 to 4 after a service search and trial pits, because the mitigation genuinely removes most of the likelihood. Late facade panels only drop from 16 to 12, because ordering early and chasing the yard does not change the fact that one yard holds the whole order. That difference is worth seeing at a glance.

### The matrix

```
Impact ^
   5 |  M   | H2   |  H   | E1   |  E   |
   4 |  L   | M2   | H2   | H1   |  E   |
   3 |  L   | M1   | M2   | H3   |  H   |
   2 |  L   | L1   | M1   |  M   |  H   |
   1 |  L   | L1   |  L   |  L   |  M   |
         1    2    3    4    5  -> Likelihood
```

The top right corner is where the danger lives, and this register has one risk there. The bottom left is quiet. The two risks at likelihood 2, impact 5 are the crane lifting over the footpath and a fall from height during facade work: unlikely, but a 5 on impact means someone could die, so they stay High even though the likelihood is low. That is the point of the matrix: a risk with a low likelihood and a severe impact must not be filed away as unimportant.

### By category

Programme carries the most live risks at 5, then Commercial, Cost, Environment, Quality and Safety at 2 each, then Design and Procurement at 1 each. Programme is the biggest group because most of the High risks are delays, not defects or cost overruns.

## Sample data

- `data/sample_register.json` holds the 18 sample risks for the made up 4-storey block.
- `examples/risk_report.md` is the Markdown report the tool writes for that register.
- `scripts/make_sample_data.py` is the script that built the sample register. It is only used to build the sample data, it is not part of the tool.
- The project, the risks, the owners and the scores are all made up, to show the tool working. Nothing here is a real project or a real risk.

## How to run it

```bash
pip install -r requirements-dev.txt
python -m risk_register init my-register.json --sample
python -m risk_register list my-register.json
python -m risk_register matrix my-register.json
python -m risk_register top my-register.json --n 5
python -m risk_register report my-register.json --markdown report.md
```

Start from an empty register instead of the sample with `--project`:

```bash
python -m risk_register init my-register.json --project "Block C, 24 units"
python -m risk_register add my-register.json --title "Late steel delivery" --category Procurement --likelihood 3 --impact 4 --owner "Procurement Lead" --description "Steel from one mill, 8 week lead time." --mitigation "Order at week 2, chase weekly."
python -m risk_register update my-register.json R-01 --status mitigating --residual-likelihood 2 --residual-impact 3
python -m risk_register close my-register.json R-01
```

List with filters:

```bash
python -m risk_register list my-register.json --band High
python -m risk_register list my-register.json --category Safety --all
python -m risk_register list my-register.json --status closed
```

The register is a plain JSON file, so it can live in version control next to the programme and the BOQ, and a diff shows exactly which risks changed.

## How the numbers work

**Scoring.** Likelihood and impact are each rated 1 to 5, and the score is the two multiplied. The bands are fixed: 1 to 4 Low, 5 to 9 Medium, 10 to 16 High, 17 to 25 Extreme. These are the bands most construction risk registers use, and the matrix is drawn from the same bands, so the list, the matrix and the report always agree.

**Residual risk.** The residual likelihood and impact are the ratings after the mitigation is in place. Both must be given together, and both are validated the same way. A risk with a mitigation but no residual rating is a mitigation nobody checked, so the report leaves the residual blank rather than guessing.

**Sorting.** Risks sort by score, then by impact, then by id. Two risks with the same score are ordered by impact, because the one that hurts more deserves the higher place. Ties after that fall back to id order, so the list is stable between runs.

**Closed risks.** A closed risk stays in the file with its score, but it is left out of the matrix, the band counts, the category counts and the top five. The report still shows it in the full register table, so the history is kept.

## Run the tests

```bash
pip install -r requirements-dev.txt
python -m pytest tests/ -v
```

62 tests, covering the scoring and band boundaries, the rating validation, the JSON store and its error cases, the matrix counts and the closed risk exclusion, the text and Markdown reports, and the CLI, including its error exit codes.

## Scope, honestly

This is a portfolio tool, not risk advice. It records risks, scores them, and writes down what the register says. It does not decide what is acceptable, it does not know your contract, your insurer, or the law on your site, and a Low score does not mean a risk can be ignored. A real risk workshop needs the people who will do the work in the room, arguing about the ratings. What is real here is the method: score every risk the same way, give each one an owner and a mitigation, record what is left after the mitigation, and review the register on a date, not when something goes wrong. That is the discipline this tool is built to support, and it is the piece I built because the rest of the portfolio covers cost, time and quality, while risk is the part that ties them together.
