# Synthetic Data Twin

Makes a fake copy of a table: same columns, same types, similar patterns, no real records.
You give the fake copy to Claude (or any AI) to write and test your analysis code. Then you run that code yourself, on your own computer, on the real file. The real data never goes to the AI.

Works with CSV and Excel files: field records, surveys, student marks, lab assays and similar tables.

## Two ways to run it

**Notebook** (`Synthetic_Data_Twin.ipynb`): open it in Jupyter, set `DATA_PATH` in the settings cell, then Run all.
To practise in Google Colab: [open in Colab](https://colab.research.google.com/github/nroselnik/claude-for-academics/blob/main/synthetic-twin/Synthetic_Data_Twin.ipynb) and set `DATA_PATH` to the practice file link given in the settings cell.

**Script** (`synthetic_twin.py`), same steps from the command line:

```
pip install -r requirements.txt
python synthetic_twin.py my_data.csv
python synthetic_twin.py my_data.xlsx --sheet Sheet1
python synthetic_twin.py my_results.csv --structure-only
```

Run `python synthetic_twin.py --help` for all options.

## Confidential data: run it on your own computer

Google Colab runs on Google's servers, so uploading a file to Colab is also sharing it. Use Colab only for the practice files or for data you are allowed to keep on Google services. For anything else, use Jupyter or the script on your own machine.

## What it does on its own

* Drops free-text columns (notes, comments, komen, catatan) and identity numbers (IC, MyKad, passport).
* Replaces names, emails, phone numbers, addresses and matric or staff IDs with fakes. A person who appears in many rows becomes one consistent fake person.
* Drops GPS coordinates (or rounds them, if you choose).
* Merges rare categories into "Other", since one rare value can point to one person, nest or site.
* Keeps rules the data always obeys, such as lay date before hatch date.
* Lab data: keeps replicates grouped under their sample, and keeps codes such as `<LOD` or `ND` inside number columns.
* Checks the twin: rules hold, a quality score, no copied rows, no real personal values.

## What you get

A new folder next to your file with three files:

* `*_synthetic.csv`: the twin. Give this to Claude.
* `*_data_brief.md`: a description of the columns. Give this to Claude.
* `*_twin_report.md`: what was dropped and faked, and the check results. Keep this to yourself.

## Unpublished results

A normal twin keeps the real patterns, so someone reading it could guess your finding. Use `--structure-only` (script) or `KEEP_PATTERNS = False` (notebook): every column is faked on its own, so the code still runs but no real effect survives.

## Limits

* It finds sensitive columns from their names and contents. It can miss some. Always read the report and look at the twin before sharing it.
* Calculated columns (for example protein from a standard curve) come out close but not exact. Drop them and let your analysis code recalculate them.
* Plate-reader layouts with one column per well work better reshaped first: one row per well.
* Synthetic does not mean safe. Column names and category lists can be confidential too.

Built on [SDV (Synthetic Data Vault)](https://docs.sdv.dev/sdv). Method from the video *Don't Give AI Your Data: How I Actually Use Claude Code for Data Analysis*.
