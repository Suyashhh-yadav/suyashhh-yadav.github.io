# Chart provenance and calculation notes

These PNG files were calculated directly from the synthetic source CSVs in `Suyashhh-yadav/rental-business-analytics`.

1. **Monthly collections:** filter `payments.status == "success"`, group by the calendar month of `payment_date`, and sum `amount`. June = ₹275,840; October = ₹182,129; the change is -33.97% (rounded to -34.0%). January and November are partial months.
2. **Failed payments by tenure:** join payment attempts to rentals and customers, calculate `(payment_date - signup_date).days`, band customer tenure, then calculate gross failed amount, share of total failed amount and failed attempts divided by all payment attempts in each band. The 31–90-day band is ₹119,976, 53.76% of failed value, with a 12.89% transaction failure rate.
3. **Post-end payments:** join payments to rentals with a non-null `end_date`, calculate days between `payment_date` and `end_date`, keep positive lags, group into 1–7, 8–30, 31–60, 61–90 and 90+ day bands, and split counts by `success` / `failed`. Total = 332 records across 168 rentals.

The Streamlit screenshot is a separate, actual application capture supplied by the user. The three chart PNGs are newly rendered by Python/Matplotlib from source data; no generative image model was used.
