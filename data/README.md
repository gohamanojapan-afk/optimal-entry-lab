# Market data contract

Universe: 8616,9107,8601,8707,8725,5832,1518,7246. Selection date 2026-06-01; exact announcement time unknown. Default conservative start 2026-06-02 unless verified earlier. End 2026-06-19. Reference dates through 2026-05-29.

CSV fields: date,open,high,low,close,volume. One file per symbol. Raw unadjusted executable prices; corporate actions recorded separately; reject windows containing unhandled splits. Source, retrieval timestamp, adjustment policy, timezone Asia/Tokyo and redistribution permission must be recorded separately. Do not commit proprietary data. Intraday data requires timestamp and bar duration. Missing sessions must be investigated, not interpolated.

Status: no verified dataset yet. Synthetic fixtures only.
