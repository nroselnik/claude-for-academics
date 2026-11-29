#!/usr/bin/env python3
"""
Synthetic Data Twin (command-line version of Synthetic_Data_Twin.ipynb)

Makes a fake copy of a table: same columns, same types, similar patterns, no real records.
Give the fake copy to Claude to write your analysis code; run that code yourself on the real file.

Usage:
    pip install -r requirements.txt
    python synthetic_twin.py my_data.csv
    python synthetic_twin.py my_data.xlsx --sheet Sheet1 --structure-only

Run it on your own computer for confidential data. Output goes to a new folder next to your file.
"""
import argparse
_p = argparse.ArgumentParser(description="Make a synthetic twin of a CSV or Excel table.")
_p.add_argument("data_path", help="CSV, TSV or Excel file (or a web link to one)")
_p.add_argument("--sheet", default=0, help="Excel sheet name or number (default: first sheet)")
_p.add_argument("--rows", type=int, default=None, help="rows in the twin (default: same as real, max 1000)")
_p.add_argument("--coordinates", choices=["drop", "round", "keep"], default="drop", help="what to do with GPS columns")
_p.add_argument("--min-count", type=int, default=5, help="merge categories seen fewer times than this")
_p.add_argument("--drop", nargs="*", default=[], help="column names to always drop")
_p.add_argument("--keep", nargs="*", default=[], help="column names the automatic checks must not drop")
_p.add_argument("--not-personal", nargs="*", default=[], help="columns wrongly flagged as personal information")
_p.add_argument("--structure-only", action="store_true", help="fake every column on its own (for unpublished results)")
_args = _p.parse_args()


# ======================================================================
# Synthetic Data Twin
# ======================================================================

# ======================================================================
# ✏️ Settings (the only cell you need to edit)
# ======================================================================
DATA_PATH = _args.data_path
SHEET_NAME = int(_args.sheet) if str(_args.sheet).isdigit() else _args.sheet
N_ROWS = _args.rows
COORDINATES = _args.coordinates
MIN_COUNT = _args.min_count
ALWAYS_DROP = _args.drop
NEVER_DROP = _args.keep
NOT_PERSONAL = _args.not_personal
LOCALES = ["en_US"]
KEEP_PATTERNS = not _args.structure_only

# ======================================================================
# Setup (run, no need to read)
# ======================================================================
import os, re, json, warnings, datetime, zipfile
warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd
from sdv.metadata import Metadata
from sdv.single_table import GaussianCopulaSynthesizer
from sdv.cag import Inequality
from sdv.evaluation import evaluate_quality, run_diagnostic

try:
    from google.colab import files as colab_files
    IN_COLAB = True
except ImportError:
    IN_COLAB = False

pd.set_option("display.max_columns", 60)
pd.set_option("display.width", 200)
TABLE = "data"
LOG = []                                      # what the notebook did, for the report
def note(section, text):
    LOG.append((section, text)); print(f"[{section}] {text}")

def tokens(col):
    return set(t for t in re.split(r"[^a-z0-9]+", str(col).lower()) if t)

def name_has(col, words):
    tk = tokens(col); low = re.sub(r"[^a-z0-9]", "", str(col).lower())
    return any(w in tk or (len(w) > 4 and w in low) for w in words)

def looks_like_phone(series):
    s = series.dropna().astype(str).str.strip()
    s = s[s != ""]
    if s.empty or pd.to_datetime(s, errors="coerce", format="mixed").notna().mean() > 0.5:
        return False
    digits = s.str.count(r"\d")
    return (s.str.fullmatch(r"\+?[\d\s\-()]+") & digits.between(9, 13)).mean() > 0.6

def share(series, pattern):
    s = series.dropna().astype(str).str.strip()
    s = s[s != ""]
    return 0.0 if s.empty else s.str.fullmatch(pattern).mean()

EMAIL_RE = r"[^@\s]+@[^@\s]+\.[A-Za-z]{2,}"
MYKAD_RE = r"\d{6}-?\d{2}-?\d{4}"
PERSON_WORDS = ["student", "pelajar", "observer", "pemerhati", "respondent", "responden", "participant",
                "peserta", "owner", "pemilik", "staff", "pekerja", "supervisor", "penyelia", "guest",
                "customer", "pelanggan", "patient", "pesakit", "author", "penulis", "contact", "first",
                "last", "full", "surname", "given", "farmer", "petani", "guide", "ranger", "examiner", "lecturer", "pensyarah"]

def is_person_name_col(col):
    tk = tokens(col)
    if not (tk & {"name", "nama", "names", "fullname", "firstname", "lastname", "surname"}):
        return False
    return len(tk) == 1 or bool(tk & set(PERSON_WORDS)) or "fullname" in tk or "surname" in tk

# Columns named after a person's role (Analyst, Technician, Collected by) that hold people's names
ROLE_WORDS = ["analyst", "technician", "juruteknik", "collector", "pengumpul", "enumerator", "interviewer",
              "operator", "recorder", "observer", "pemerhati", "surveyor", "researcher", "penyelidik",
              "examiner", "supervisor", "penyelia", "reviewer", "lecturer", "pensyarah", "student", "pelajar",
              "collectedby", "recordedby", "measuredby", "preparedby", "checkedby", "enteredby", "by", "oleh"]
def looks_like_names(series):
    s = series.dropna().astype(str).str.strip()
    s = s[s != ""]
    if s.empty:
        return False
    alpha = s.str.fullmatch(r"[A-Za-z][A-Za-z .'@/-]{0,60}")
    return alpha.mean() > 0.8 and s.str.split().str.len().median() <= 4

# Numeric columns that also hold a few text codes, such as <LOD, ND, n.d., -, >100
def split_codes(series):
    s = series.dropna()
    if s.empty or pd.api.types.is_numeric_dtype(series):
        return None
    st = s.astype(str).str.strip()
    nums = pd.to_numeric(st, errors="coerce")
    text = st[nums.isna() & (st != "")]
    if nums.notna().mean() < 0.6 or text.empty or text.nunique() > 10:
        return None
    return text.value_counts() / len(series)

# ======================================================================
# 1. Load the data
# ======================================================================
if not DATA_PATH:
    if not IN_COLAB:
        raise ValueError("Set DATA_PATH in the settings cell to your file's location.")
    uploaded = colab_files.upload()
    DATA_PATH = next(iter(uploaded))

ext = os.path.splitext(DATA_PATH)[1].lower()
if ext in (".xlsx", ".xls"):
    real = pd.read_excel(DATA_PATH, sheet_name=SHEET_NAME)
elif ext in (".tsv", ".tab"):
    real = pd.read_csv(DATA_PATH, sep="\t")
else:
    real = pd.read_csv(DATA_PATH, sep=None, engine="python")   # detects , or ;

real.columns = [str(c).strip() for c in real.columns]
real = real.dropna(how="all").dropna(axis=1, how="all")
BASE = re.sub(r"[^A-Za-z0-9_-]+", "_", os.path.splitext(os.path.basename(DATA_PATH))[0])
OUT_DIR = os.path.join(os.getcwd() if re.match(r"https?://", DATA_PATH) else os.path.dirname(os.path.abspath(DATA_PATH)), f"{BASE}_synthetic_twin")
os.makedirs(OUT_DIR, exist_ok=True)

ORIGINAL_COLUMNS = list(real.columns)
note("Load", f"{len(real)} rows and {real.shape[1]} columns from {os.path.basename(DATA_PATH)}")
if len(real) < 50:
    note("Load", "Warning: fewer than 50 rows. The twin will be rough, and small tables are easier to trace back to people.")

# ======================================================================
# 2. Decide what to drop, fake or keep
# ======================================================================
plan = {}          # column -> (action, reason)
for col in real.columns:
    s = real[col]
    is_text = s.dtype == object or pd.api.types.is_string_dtype(s)
    if col in ALWAYS_DROP:
        plan[col] = ("drop", "listed in ALWAYS_DROP")
    elif name_has(col, ["ic", "nric", "mykad", "kp", "nokp", "kadpengenalan", "passport", "pasport"]) or (is_text and share(s, MYKAD_RE) > 0.5):
        plan[col] = ("drop", "identity document number")
    elif name_has(col, ["email", "emel", "mail"]) or (is_text and share(s, EMAIL_RE) > 0.5):
        plan[col] = ("fake", "email")
    elif name_has(col, ["phone", "tel", "telefon", "mobile", "handphone", "hp", "nohp", "notel", "whatsapp"]) or (is_text and looks_like_phone(s)):
        plan[col] = ("fake", "phone_number")
    elif is_person_name_col(col):
        plan[col] = ("fake", "name")
    elif name_has(col, ROLE_WORDS) and is_text and looks_like_names(s) and split_codes(s) is None:
        plan[col] = ("fake", "name")
    elif name_has(col, ["address", "alamat", "postcode", "poskod", "postal", "street"]):
        plan[col] = ("fake", "address")
    elif name_has(col, ["matric", "matrik", "nomatrik", "studentid", "staffid", "nopelajar", "nopekerja", "respondentid", "participantid", "employeeid", "username"]):
        plan[col] = ("fake", "id")
    elif name_has(col, ["lat", "latitude", "lon", "lng", "long", "longitude", "gps", "easting", "northing", "utm", "koordinat", "coordinate", "coordinates"]) and pd.api.types.is_numeric_dtype(s):
        plan[col] = ("drop", "GPS coordinate") if COORDINATES == "drop" else (("round", "GPS coordinate, rounded to 2 decimals") if COORDINATES == "round" else ("keep", "GPS coordinate, kept as set in COORDINATES"))
    elif is_text:
        v = s.dropna().astype(str)
        words = v.str.split().str.len().mean() if len(v) else 0
        text_name = name_has(col, ["note", "notes", "comment", "comments", "komen", "remark", "remarks", "catatan",
                                   "ulasan", "description", "keterangan", "feedback", "maklumbalas", "observation", "observations", "pemerhatian", "free"])
        if len(v) and (text_name and words >= 2 or v.str.len().median() >= 40 or (v.nunique() / len(v) > 0.5 and (v.str.len().median() >= 25 or words >= 4))):
            plan[col] = ("drop", "free text")
        else:
            plan[col] = ("keep", "")
    else:
        plan[col] = ("keep", "")
    if col in NEVER_DROP and plan[col][0] == "drop":
        plan[col] = ("keep", "kept because listed in NEVER_DROP")
    if col in NOT_PERSONAL and plan[col][0] == "fake":
        plan[col] = ("keep", "kept because listed in NOT_PERSONAL")
    if any(w in tokens(col) for w in ["dob", "birth", "lahir", "birthdate"]) and plan[col][0] == "keep":
        plan[col] = ("keep", "date of birth: kept, but it can help identify people; consider dropping")

for col, (action, why) in plan.items():
    if action == "round":
        real[col] = real[col].round(2)
real = real.drop(columns=[c for c, (a, _) in plan.items() if a == "drop"])

REAL_ORIGINAL = real.copy()      # kept only for the leak check
# Personal values that repeat (two analysts, ten observers): swap each real value for one consistent fake,
# so counts per person survive but no real name does.
from faker import Faker
fk = Faker(LOCALES); fk.seed_instance(0)
MAKERS = {"name": lambda: fk.unique.name(), "email": lambda: fk.unique.email(),
          "phone_number": lambda: fk.unique.phone_number(), "address": lambda: fk.unique.address().replace("\n", ", "),
          "id": lambda: fk.unique.bothify("ID-#####")}
MAPPED = set()
for col, (action, kind) in plan.items():
    if action == "fake" and col in real.columns:
        v = real[col].dropna()
        if len(v) and v.nunique() / len(v) < 0.5:
            mapping = {val: MAKERS[kind]() for val in v.unique()}
            real[col] = real[col].map(mapping)
            MAPPED.add(col)
            note("Columns", f"{col}: {len(mapping)} repeated value(s) swapped for consistent fakes")

# Numbers mixed with text codes: model the numbers, put the codes back into the twin later
CODES = {}
for col in real.columns:
    if plan[col][0] == "keep":
        codes = split_codes(real[col])
        if codes is not None:
            st = real[col].astype(str).str.strip()
            nums = pd.to_numeric(st, errors="coerce")
            lo, hi = nums.min(), nums.max()
            kinds = {c: ("below" if str(c).startswith("<") else "above" if str(c).startswith(">") else "other") for c in codes.index}
            # below-detection values become small numbers and above-range ones large numbers,
            # so the twin learns where they sit; other codes (ND, n.a.) are treated as missing
            for c_, kind in kinds.items():
                if kind == "below": nums[st == c_] = lo / 2 if lo > 0 else lo - abs(lo) * 0.5 - 1e-6
                if kind == "above": nums[st == c_] = hi * 1.5 if hi > 0 else hi + 1
            dec = st[nums.notna()].str.split(".").str[1].fillna("").str.len().max()
            CODES[col] = {"share": codes, "kinds": kinds, "lo": lo, "hi": hi, "decimals": int(dec),
                          "nan_share": real[col].isna().mean()}
            real[col] = nums
            note("Columns", f"{col}: numbers mixed with text codes {', '.join(map(str, codes.index))}; the twin keeps both")

plan_table = pd.DataFrame([{"column": c, "action": a, "reason": w} for c, (a, w) in plan.items()])
for c, (a, w) in plan.items():
    if a != "keep" or w:
        note("Columns", f"{c}: {a} ({w})")
_x = plan_table
print(_x.to_string() if hasattr(_x, 'to_string') else _x)


# ======================================================================
# 3. Describe the table and merge rare values
# ======================================================================
def build_metadata(df):
    meta = Metadata.detect_from_dataframes({TABLE: df})
    for col, (action, kind) in plan.items():
        if action == "fake" and col in df.columns:
            if col in MAPPED:
                meta.update_column(column_name=col, table_name=TABLE, sdtype="categorical")
            elif kind == "id":
                meta.update_column(column_name=col, table_name=TABLE, sdtype="id")
            else:
                meta.update_column(column_name=col, table_name=TABLE, sdtype=kind, pii=True)
    meta.validate()
    return meta

metadata = build_metadata(real)
cols_meta = metadata.to_dict()["tables"][TABLE]["columns"]

# Repeated codes (a sample measured in replicates, a student with several rows): find the grouping column,
# the columns that stay the same within a group, and a replicate counter, so the twin keeps that layout.
GROUP = None
best = -1
for col in real.columns:
    v = real[col].dropna()
    if v.empty or pd.api.types.is_float_dtype(real[col]) or cols_meta.get(col, {}).get("pii"):
        continue
    sizes = real.groupby(col).size()
    n_groups = len(sizes)
    if not (sizes.max() > 1 and 5 <= n_groups <= len(real) / 1.5):
        continue
    if cols_meta.get(col, {}).get("sdtype") != "id" and not (col in MAPPED and plan[col][1] == "id"):
        continue
    level = [c for c in real.columns if c != col and real.groupby(col)[c].nunique(dropna=False).max() == 1]
    rep = None
    for c in real.columns:
        if c != col and pd.api.types.is_integer_dtype(real[c]):
            ok = real.groupby(col)[c].apply(lambda s: sorted(s) == list(range(s.min(), s.min() + len(s))) and s.min() in (0, 1))
            if ok.mean() > 0.9:
                rep = c
                break
    score = len(level) + (2 if rep else 0)
    if score > best:
        best, GROUP = score, {"col": col, "sizes": sizes.values, "level": level, "rep": rep}
if GROUP:
    metadata.update_column(column_name=GROUP["col"], table_name=TABLE, sdtype="categorical")
    if GROUP["col"] in plan and plan[GROUP["col"]][0] == "fake":
        plan[GROUP["col"]] = ("fake", "group code")
    cols_meta = metadata.to_dict()["tables"][TABLE]["columns"]
    msg = f"{GROUP['col']} groups several rows (sizes {min(GROUP['sizes'])} to {max(GROUP['sizes'])})"
    if GROUP["level"]: msg += f"; same within each group: {', '.join(GROUP['level'])}"
    if GROUP["rep"]: msg += f"; replicate counter: {GROUP['rep']}"
    note("Structure", msg)

merged_any = False
for col, info in cols_meta.items():
    if info.get("sdtype") in ("categorical", "boolean") and not info.get("pii") and col not in MAPPED and not (GROUP and col == GROUP["col"]):
        counts = real[col].value_counts()
        rare = counts[counts < MIN_COUNT]
        if len(rare) and len(rare) < len(counts) and len(counts) <= 50:
            real[col] = real[col].astype(object).where(~real[col].isin(rare.index), "Other")
            note("Rare values", f"{col}: merged {len(rare)} rare value(s) into 'Other'")
            merged_any = True
if merged_any:
    metadata = build_metadata(real)
    if GROUP:
        metadata.update_column(column_name=GROUP["col"], table_name=TABLE, sdtype="categorical")
    cols_meta = metadata.to_dict()["tables"][TABLE]["columns"]

_x = pd.DataFrame([{"column": c, "type": v.get("sdtype"), "fake personal info": bool(v.get("pii"))} for c, v in cols_meta.items()])
print(_x.to_string() if hasattr(_x, 'to_string') else _x)


# ======================================================================
# 4. Find rules the data always obeys
# ======================================================================
def as_dates(col):
    fmt = cols_meta[col].get("datetime_format")
    return pd.to_datetime(real[col], format=fmt, errors="coerce") if fmt else pd.to_datetime(real[col], errors="coerce")

date_cols = [c for c, v in cols_meta.items() if v.get("sdtype") == "datetime"]
num_cols = [c for c, v in cols_meta.items() if v.get("sdtype") == "numerical"]
candidates = []
for group, getter in ((date_cols, as_dates), (num_cols, lambda c: real[c])):
    for a in group:
        for b in group:
            if a == b:
                continue
            x, y = getter(a), getter(b)
            ok = x.notna() & y.notna()
            if real[a].isna().any() or real[b].isna().any() or ok.sum() < 20:
                continue
            x, y = x[ok], y[ok]
            if (x <= y).all() and not (x == y).all() and x.max() > y.min():
                candidates.append((a, b))

# drop rules implied by others (a<=b and b<=c already give a<=c)
rules = []
for a, b in candidates:
    implied = any((a, m) in candidates and (m, b) in candidates for m in set(date_cols + num_cols))
    if not implied:
        rules.append((a, b))
rules = rules[:10]
for a, b in rules:
    note("Rules", f"{a} is never larger than {b}")
if not rules:
    note("Rules", "none found")

# ======================================================================
# 5. Make the twin
# ======================================================================
n_rows = N_ROWS or min(len(real), 1000)

def fit_and_sample(use_rules):
    synth = GaussianCopulaSynthesizer(metadata, locales=LOCALES)
    if use_rules and rules:
        synth.add_constraints([Inequality(low_column_name=a, high_column_name=b, table_name=TABLE) for a, b in rules])
    synth.fit({TABLE: real})
    out = synth.sample(num_rows=n_rows)
    return out[TABLE] if isinstance(out, dict) else out

try:
    twin = fit_and_sample(True)
except Exception as e:
    note("Twin", f"Could not apply the rules ({type(e).__name__}); made the twin without them. Check them below.")
    twin = fit_and_sample(False)
rng = np.random.default_rng(0)

# Structure only: fake each column on its own, so no real effect or correlation survives
if not KEEP_PATTERNS:
    for c in twin.columns:
        twin[c] = rng.permutation(twin[c].values)
    note("Twin", "structure only: columns shuffled independently, real effects and correlations removed")

# Rebuild the grouping layout (replicates within samples, several rows per person)
if GROUP:
    g = GROUP["col"]
    sizes, total = [], 0
    while total < len(twin):
        s = int(rng.choice(GROUP["sizes"])); sizes.append(s); total += s
    sizes[-1] -= total - len(twin)
    real_codes = set(real[g].astype(str))
    pool = [c for c in dict.fromkeys(twin[g].astype(str)) if c not in real_codes]
    prefix = os.path.commonprefix(list(real_codes)) if len(real_codes) > 1 else "G"
    prefix = re.sub(r"\d+$", "", prefix) or "G"
    width = max(len(str(len(sizes))), max(len(re.sub(r"\D", "", c)) for c in real_codes) or 3)
    i = 0
    while len(pool) < len(sizes):
        i += 1
        code_ = f"{prefix}{str(i).zfill(width + 1)}"
        if code_ not in real_codes:
            pool.append(code_)
    # Rows that already share their category values (e.g. the same treatment) are grouped together,
    # so measurements stay linked to their own treatment. Dates and numbers are then copied from the
    # first row of each group.
    cat_level = [c for c in GROUP["level"] if cols_meta.get(c, {}).get("sdtype") in ("categorical", "boolean")]
    other_level = [c for c in GROUP["level"] if c not in cat_level]
    twin = twin.sort_values(cat_level, kind="stable").reset_index(drop=True) if cat_level else twin.reset_index(drop=True)
    keys = twin[cat_level].astype(str).agg("|".join, axis=1) if cat_level else pd.Series("all", index=twin.index)
    labels = pd.Series(index=twin.index, dtype=object)
    k = 0
    for _, idx in keys.groupby(keys, sort=False).groups.items():
        idx = list(idx)
        while idx:
            size = int(rng.choice(GROUP["sizes"]))
            if k >= len(pool):
                pool.append(f"{prefix}{str(len(pool) + 1).zfill(width + 2)}")
            labels.loc[idx[:size]] = pool[k]; idx = idx[size:]; k += 1
    twin[g] = labels.values
    first = twin.groupby(g, sort=False).head(1).set_index(g)
    for c in other_level:
        twin[c] = twin[g].map(first[c])
    twin = twin.sample(frac=1, random_state=1).sort_values(g, kind="stable", key=lambda s: s.map({c: i for i, c in enumerate(pool)})).reset_index(drop=True)
    if GROUP["rep"]:
        start = int(real[GROUP["rep"]].min())
        twin[GROUP["rep"]] = twin.groupby(g, sort=False).cumcount() + start

# Make sure every rule holds (swap the pair where it does not)
def parsed(df, col):
    if col in date_cols:
        return pd.to_datetime(df[col], format=cols_meta[col].get("datetime_format"), errors="coerce")
    return df[col]
for a, b in rules:
    bad = (parsed(twin, a) > parsed(twin, b)).fillna(False)
    if bad.any():
        twin.loc[bad, [a, b]] = twin.loc[bad, [b, a]].values

twin_model = twin.copy()          # numeric version, used for the quality checks

# Put text codes such as <LOD back, at the same rate as in the real data
for col, info in CODES.items():
    num = pd.to_numeric(twin[col], errors="coerce").round(info["decimals"])
    out = num.astype(object)
    below = [c for c, k in info["kinds"].items() if k == "below"]
    above = [c for c, k in info["kinds"].items() if k == "above"]
    other = [c for c, k in info["kinds"].items() if k == "other"]
    if below: out[num < info["lo"]] = below[0]
    if above: out[num > info["hi"]] = above[0]
    if other:
        miss = num.isna()
        o_share = info["share"][other].sum()
        p = o_share / (o_share + info["nan_share"]) if (o_share + info["nan_share"]) else 0
        chosen = miss & (rng.random(len(twin)) < p)
        out[chosen] = rng.choice(other, chosen.sum(), p=(info["share"][other] / o_share).values)
    twin[col] = out

twin = twin[[c for c in ORIGINAL_COLUMNS if c in twin.columns]]
twin_model = twin_model[[c for c in ORIGINAL_COLUMNS if c in twin_model.columns]]
note("Twin", f"{len(twin)} synthetic rows made")
_x = twin.head(10)
print(_x.to_string() if hasattr(_x, 'to_string') else _x)


# ======================================================================
# 6. Check the twin before sharing
# ======================================================================
checks = {}

broken = 0
for a, b in rules:
    if a in date_cols:
        fa = cols_meta[a].get("datetime_format"); fb = cols_meta[b].get("datetime_format")
        x = pd.to_datetime(twin_model[a], format=fa, errors="coerce"); y = pd.to_datetime(twin_model[b], format=fb, errors="coerce")
    else:
        x, y = twin_model[a], twin_model[b]
    broken += int((x > y).sum())
checks["Rows breaking a rule"] = broken

try:
    # the group codes are new on purpose, so leave them out of the scores
    eval_cols = [c for c in twin_model.columns if not (GROUP and c == GROUP["col"])]
    md_dict = metadata.to_dict()
    md_dict["tables"][TABLE]["columns"] = {c: v for c, v in md_dict["tables"][TABLE]["columns"].items() if c in eval_cols}
    md_dict["tables"][TABLE].pop("primary_key", None) if md_dict["tables"][TABLE].get("primary_key") not in eval_cols else None
    eval_md = Metadata.load_from_dict(md_dict)
    r_eval, t_eval = {TABLE: real[eval_cols]}, {TABLE: twin_model[eval_cols]}
    checks["Quality score (0 to 1, higher is closer to real)"] = round(evaluate_quality(r_eval, t_eval, eval_md, verbose=False).get_score(), 2)
    checks["Validity score (0 to 1, should be 1)"] = round(run_diagnostic(r_eval, t_eval, eval_md, verbose=False).get_score(), 2)
except Exception as e:
    checks["Quality score"] = f"not available ({type(e).__name__})"

skip = [c for c, v in cols_meta.items() if v.get("sdtype") == "id" or v.get("pii")]
compare = [c for c in twin.columns if c not in skip]
copies = twin_model[compare].astype(str).merge(real[compare].astype(str).drop_duplicates(), how="inner") if compare else []
checks["Twin rows identical to a real row"] = len(copies)

leaked = 0
check_cols = [c for c, v in cols_meta.items() if v.get("pii")] + [c for c, (a, _) in plan.items() if a == "fake" and c in twin.columns]
if GROUP: check_cols.append(GROUP["col"])
for c in dict.fromkeys(check_cols):
    leaked += len(set(REAL_ORIGINAL[c].dropna().astype(str)) & set(twin[c].dropna().astype(str)))
checks["Real personal values or IDs found in the twin"] = leaked

for k, v in checks.items():
    note("Checks", f"{k}: {v}")

problems = []
if broken: problems.append("some rows break a rule")
if len(copies): problems.append("some twin rows copy a real row: drop or coarsen a column and run again")
if leaked: problems.append("real personal values appear in the twin: add that column to ALWAYS_DROP and run again")
q = checks.get("Quality score (0 to 1, higher is closer to real)")
if isinstance(q, float) and q < 0.6 and KEEP_PATTERNS: problems.append("low quality score: the twin may be too rough to test code on")
note("Verdict", "Checks passed. Still look at the twin yourself before sharing." if not problems else "Fix before sharing: " + "; ".join(problems))

# ======================================================================
# 7. Save the twin, the data brief and the report
# ======================================================================
twin_file = os.path.join(OUT_DIR, f"{BASE}_synthetic.csv")
brief_file = os.path.join(OUT_DIR, f"{BASE}_data_brief.md")
report_file = os.path.join(OUT_DIR, f"{BASE}_twin_report.md")
twin.to_csv(twin_file, index=False)

# Data brief: for Claude. Built from the twin only, never from real values.
b = [f"# Data brief: {BASE}", "",
     f"The attached CSV is a SYNTHETIC twin. The real table has {len(real)} rows and the same columns.",
     "Values are fake. Write code that works on the real file with the same columns.", "",
     "| column | type | notes |", "|---|---|---|"]
for c in twin.columns:
    v = cols_meta.get(c, {}); t = v.get("sdtype", "")
    n = ""
    if v.get("pii") or c in MAPPED: n = "personal information, faked"
    elif t in ("categorical", "boolean"):
        vals = sorted(map(str, twin[c].dropna().unique()))
        n = "values: " + ", ".join(vals[:20]) + (" ..." if len(vals) > 20 else "")
    elif t == "datetime": n = f"date, format {v['datetime_format']}" if v.get("datetime_format") else "date"
    if real[c].isna().any(): n += ("; " if n else "") + "has missing values"
    b.append(f"| {c} | {t} | {n} |")
if rules:
    b += ["", "Rules in the real data: " + "; ".join(f"{x} <= {y}" for x, y in rules)]
if CODES:
    b += ["", "Columns with numbers mixed with text codes: " + "; ".join(f"{c} ({', '.join(map(str, v['share'].index))})" for c, v in CODES.items())]
if GROUP:
    line = f"Several rows share one {GROUP['col']}."
    if GROUP["level"]: line += f" These stay the same within each {GROUP['col']}: {', '.join(GROUP['level'])}."
    if GROUP["rep"]: line += f" {GROUP['rep']} numbers the rows within each {GROUP['col']}."
    b += ["", line]
if not KEEP_PATTERNS:
    b += ["", "STRUCTURE ONLY: columns were faked independently. Relationships between columns are not real. Use this file to make code run, never to read results."]
dropped = [c for c, (a, _) in plan.items() if a == "drop"]
if dropped:
    b += ["", f"{len(dropped)} column(s) were removed before making the twin."]
open(brief_file, "w").write("\n".join(b) + "\n")

# Report: for you. Do not share it; it names the dropped columns.
r = [f"# Twin report: {BASE}", "", f"Made {datetime.datetime.now():%Y-%m-%d %H:%M} from {os.path.basename(DATA_PATH)}", ""]
for section in dict.fromkeys(s for s, _ in LOG):
    r += [f"## {section}"] + [f"- {t}" for s, t in LOG if s == section] + [""]
open(report_file, "w").write("\n".join(r))

print("Saved in", OUT_DIR)
for f in (twin_file, brief_file, report_file):
    print("  ", os.path.basename(f))

if IN_COLAB:
    zip_path = f"{BASE}_synthetic_twin.zip"
    with zipfile.ZipFile(zip_path, "w") as z:
        for f in (twin_file, brief_file):
            z.write(f, os.path.basename(f))
    colab_files.download(zip_path)

# ======================================================================
# Next: give the twin to Claude
# ======================================================================
