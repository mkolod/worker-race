"""Paper 3 v3.2: descriptive counts for the S2/S3 reconciliation (no estimation).

Run from the repo root: P3_DATA_ROOT=<checkout with data/> python papers/p3_worker_race/analysis/v32_counts.py
Writes papers/p3_worker_race/analysis/v32_counts.yaml.
"""
from pathlib import Path

import yaml

from ailabor.analysis import p3_v2_postfreeze as v

v.use_data_root()
_, s, _ = v.real_sample()
emp = s.employed == 1
x = s[emp & s.log_repl.isna()]
never = s[s.never_reemp == 1]
out = {
    "log_repl_employed_missing": len(x),
    "of_which_lost_wage_missing": int(x.DWWEEKL.isna().sum()),
    "of_which_lost_wage_zero": int((x.DWWEEKL == 0).sum()),
    "of_which_current_wage_missing": int(x.DWWEEKC.isna().sum()),
    "of_which_current_wage_zero": int((x.DWWEEKC == 0).sum()),
    "never_reemployed": len(never),
    "never_reemployed_dwjobsince_zero": int((never.DWJOBSINCE == 0).sum()),
    "never_reemployed_dwjobsince_positive": int((never.DWJOBSINCE > 0).sum()),
    "never_reemployed_nonresponse_codes": {int(k): int(n) for k, n in
                                          never.DWJOBSINCE_special.value_counts().items()},
}
Path(__file__).with_name("v32_counts.yaml").write_text(yaml.safe_dump(out, sort_keys=False))
print(out)
