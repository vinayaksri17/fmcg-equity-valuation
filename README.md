# FMCG Equity Valuation

What growth do the share prices of India's large consumer companies already assume?

This project values Hindustan Unilever, ITC, Nestle India, Britannia and Dabur with a 10-year DCF, then works backwards from the market price to the growth it implies. Prices are from 24 December 2026 and financials are for the year ended March 2026.

## Results

| Company | Price (Rs) | Base DCF (Rs) | Growth achieved | Growth implied by price | P/E | EV/EBITDA |
|---|---|---|---|---|---|---|
| Hindustan Unilever | 2,125 | 640 | 2.1% | 24.9% | 46.8 | 31.5 |
| ITC | 297 | 284 | 5.5% | 6.4% | 18.2 | 11.8 |
| Nestle India | 1,282 | 303 | 11.1% | 39.3% | 69.1 | 46.0 |
| Britannia | 4,692 | 1,753 | 5.5% | 23.8% | 45.3 | 30.1 |
| Dabur | 380 | 162 | 4.6% | 22.0% | 38.2 | 21.2 |

- **Only ITC is priced near its base value** (4% above it). It also trades at 11.8 times EBITDA against a peer median of 30.1.
- **The other four need 22% to 39% yearly growth for five years**, at today's margins, to justify their prices. They achieved 2% to 11%.
- The gap is not a sell signal. These shares have traded at high multiples for years, and the result depends on the discount rate below.

## Method

- Free cash flow is after-tax EBIT less net reinvestment. Growth holds for five years, then fades to 5.5%.
- WACC is 11.4% to 12.6%, from CAPM with five-year weekly betas against the NIFTY 50.
- Bear, base and bull cases change growth by 3 points and the EBIT margin by 1 point.
- 5,000 simulations per company vary growth, margin and WACC together.

## Assumptions and limits

Risk-free rate 6.6%, equity risk premium 7%, tax 25.17%. Figures come from Yahoo Finance and are saved in `inputs.csv`; check them against the annual reports before relying on them. Past growth covers three to four years and is affected by demergers at Hindustan Unilever and ITC. Other income and ITC's separate businesses are not valued on their own. This is a study project, not investment advice.

## Run

```bash
pip install -r requirements.txt
python valuation.py            # uses the saved inputs
python valuation.py --refresh  # downloads new figures
pytest
```
