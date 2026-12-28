# دستورهای اجرا

دستورها را از پوشهٔ `crane-input-shaping` و پس از نصب مطابق
[راهنمای ابزارها](04_TOOLS_FA.md) اجرا کن.

## آزمایش پیش‌فرض

```sh
crane-shaping --output results
python -m crane_shaping.servo_demo
python -m crane_shaping.report
```

خروجی اصلی شامل `comparison.png`، `sensitivity.png`، فایل‌های CSV،
`metrics.json` و گزارش PDF در پوشهٔ results است. اجرای مجدد فایل‌های هم‌نام
را جایگزین می‌کند. برای نگه داشتن نتایج قبلی از پوشهٔ جدید استفاده کن.

## تغییر پارامترها

```sh
crane-shaping --length 1.5 --distance 1.2 --acceleration 0.8 \
  --accel-time 0.4 --damping 0.02 --output results_1p5m
python -m crane_shaping.report --results results_1p5m
crane-shaping --help
```

طول و فاصله بر حسب متر، شتاب بر حسب متر بر مجذور ثانیه و زمان بر حسب
ثانیه‌اند. شرط فاصلهٔ کافی برای شتاب‌گیری و ترمز در مدل بررسی می‌شود.

## بررسی بهینه‌سازی

```sh
python -m crane_shaping.optimize --kind zvd --length 1 \
  --uncertainty 0.1 --points 5 --candidates 9 \
  --delay-penalty 0.001 --output results/optimization.csv
```

تغییر `--uncertainty` بازهٔ خطای نسبی طول واقعی را مشخص می‌کند.
توضیح تابع هدف در [راهنمای بهینه‌سازی](07_OPTIMIZATION_FA.md) آمده است.
