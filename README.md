# Exploring African economic crises

Exploratory analysis of `african_crises.csv`.
It holds 1,059 yearly records for 13 countries, 1860 to 2014.

Countries: Algeria, Angola, Central African Republic, Egypt, Ivory Coast,
Kenya, Mauritius, Morocco, Nigeria, South Africa, Tunisia, Zambia, Zimbabwe.

## Key findings

- **The 1990s were the worst decade.** Systemic, banking, currency, inflation
  and external debt crises all peaked then.
- **Banking crises hit 41% of country-years in the 1990s.** In the 1950s and
  1960s the data records none.
- **Inflation is higher in crisis years.** In currency crisis years the median
  is 19.4%, otherwise 4.9%.
- **Banking and inflation crises often coincide.** 38% of banking crisis years
  also had an inflation crisis. Other years: 10.5%.
- **External debt default shows only a weak inflation link.** Median inflation
  is 7.0% during default and 5.7% otherwise. The exchange rate moved a median
  6.2% in default years and 0.0% otherwise.
- **Countries differ a lot.** Central African Republic spent 57% of recorded
  years in external default. Mauritius spent none.
- **Zimbabwe is the extreme case.** Inflation reached about 22 million percent
  in 2008.

## Crises over time

![Share of country-years in crisis per decade](images/crises_by_decade.png)

## Crises by country

![Share of years in crisis per country](images/crises_by_country.png)

## Inflation and crises

![Median inflation with and without each crisis](images/inflation_vs_crises.png)

![Inflation per country with systemic crises](images/inflation_by_country.png)

## Exchange rates and currency crises

![Exchange rate per country with currency crises](images/exchange_rate_by_country.png)

## Limitations

- These are associations, not causes.
- Comparisons do not control for country or decade.
- Currency crises are closely tied to exchange rate moves. Part of that link
  is likely by definition.
- Country coverage differs, from 58 to 155 years.
- Gaps in the lines are missing years or zero exchange rates.
- A few `currency_crises` values are 2. They count as a crisis here.

## Reproduce

```bash
pip install pandas matplotlib
python make_plots.py
```

The original exploration is in `exploring_dataset.ipynb`.
