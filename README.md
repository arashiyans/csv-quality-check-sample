# CSV cleanup sample

This sample uses fictional inventory rows to demonstrate the deliverable. The cleaned file keeps quoted commas intact and the quality report identifies excluded rows by source line and reason. Python 3.10 or later runs the example with no dependencies.

```sh
python check_csv.py inventory.csv clean.csv report.json --required sku --required quantity
```
