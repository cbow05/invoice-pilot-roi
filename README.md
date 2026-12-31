# Finance AI Pilot

**Would an AI-assisted invoice review process pay for itself?** In this fictional case, the answer turns on how many invoices need a second review and how much recovered time the team can actually use.

[Try the calculator](https://finance-ai-pilot-bowers.vercel.app/) · [Read the model](finance_pilot/calculator.py) · [Inspect the tests](finance_pilot/tests.py)

## Decision

Run a small measurement pilot before committing to rollout. At 2,000 invoices per month, the base case recovers 1,200 staff hours a year. At $45 per hour, the team must put **55.6%** of that capacity to productive use to cover the $30,000 first-year cost. The base assumption of 60% leaves a narrow margin.

| Try a scenario | Escalated | Hours reused as a share of time saved | Year-one net value | Payback |
| --- | ---: | ---: | ---: | ---: |
| [Base case](https://finance-ai-pilot-bowers.vercel.app/?scenario=base) | 25% | 60% | $2,400 | 10 months |
| [More exceptions](https://finance-ai-pilot-bowers.vercel.app/?scenario=more-review) | 50% | 60% | −$19,200 | None |
| [More capacity reused](https://finance-ai-pilot-bowers.vercel.app/?scenario=more-value) | 25% | 85% | $15,900 | 5.2 months |

Each link opens the deployed calculator with that scenario selected. Change one assumption at a time to see which conditions reverse the decision.

## Reproduce the base case

1. **Time per invoice.** Manual review takes 8 minutes. Assisted review takes 3 minutes plus an extra 8 minutes on 25% of invoices, averaging 5 minutes.
2. **Annual time saved.** Multiply the 3-minute difference by 24,000 invoices and divide by 60 to get 1,200 hours.
3. **Value of time.** Credit only the 60% the team expects to reuse. That yields 720 hours × $45 = $32,400 of estimated value.
4. **Net value.** Subtract $12,000 in setup and $18,000 in annual operating costs. The remaining $2,400 is an estimate of economic value. Actual cash savings depend on what spending changes.

Payback divides setup cost by monthly value after operating costs, assuming a steady workload. If recurring costs meet or exceed the benefit, there is no payback. Added review time is charged at the full hourly rate. Break-even shares above 100% mean even reusing every saved hour would fall short in year one.

## What to measure next

Time a sample of invoices, log exceptions, and audit decisions for missed discrepancies. Verify that recovered hours reduce overtime or clear a measured backlog. Keep payment approval with staff. This calculator uses hypothetical inputs and processes no invoices. It requires no AI service, API keys, or database.

## Run locally

Use Python 3.12. From the repository root on macOS or Linux, run the following commands.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py test
python manage.py runserver
```

Open [localhost](http://127.0.0.1:8000/). The Django form validates assumptions before calculating results. Scenarios are stored in the URL, so use sample values when sharing a link.

This repository is a standalone public copy of the calculator. The linked demo is deployed separately.
