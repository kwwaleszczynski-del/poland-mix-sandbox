import pandas as pd

from mix_sandbox import simulate
from mix_sandbox.paths import RESULTS_DIR


def test_committed_preset_tables_match_the_model(tmp_path, monkeypatch):
    """results/presets*.csv (the README tables) are what `simulate --presets` computes from the page data."""
    monkeypatch.setattr(simulate, "RESULTS_DIR", tmp_path)
    ref, era5, sensitivity = simulate.presets(weather_years=[2018])
    pd.testing.assert_frame_equal(ref.reset_index(drop=True), pd.read_csv(RESULTS_DIR / "presets.csv"),
                                  check_dtype=False)
    committed = pd.read_csv(RESULTS_DIR / "presets_weather_years.csv")
    pd.testing.assert_frame_equal(era5.reset_index(drop=True),
                                  committed[committed["weather"] == "ERA5 2018"].reset_index(drop=True),
                                  check_dtype=False)
    committed = pd.read_csv(RESULTS_DIR / "presets_sensitivity.csv")
    committed = committed[committed["weather"].isin(["PSE 2025", "ERA5 2018"])].reset_index(drop=True)
    pd.testing.assert_frame_equal(sensitivity, committed, check_dtype=False)


def test_sensitivity_variants_change_only_what_they_name():
    cases = simulate.sensitivity_cases("kpeik2030")
    base = simulate.scenario_values("kpeik2030", {})
    assert set(cases) == {"import_100", "gas_at_2025_share", "mustrun_existing_units"}
    assert cases["import_100"][0] == base and cases["import_100"][1]["import"]["availability"] == 1.0
    assert {k for k in base if cases["gas_at_2025_share"][0][k] != base[k]} == {"gas"}
    assert {k for k in base if cases["mustrun_existing_units"][0][k] != base[k]} == {"mustrun_gw"}
