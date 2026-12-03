"""Team tests for voltlab.data_pipeline."""



import pandas as pd
from voltlab.data_pipeline import clean_netlist


# Author: Grant Hambric
"""
Tests the clean_netlist method with a small dataframe

-Checks that invalid components are removed
-Verify that component values are implemented correctly
"""
def test_clean_netlist_invalid_and_duplicates():
    raw = pd.DataFrame({
        "circuit_id": ["T1", "T1", "T1", "T1"],
        "name": ["V1", "R1", "R1", "Rbad"],
        "type": ["v", " r ", " r ", "R"],
        "node_pos": ["1", "1", "1", "1"],
        "node_neg": ["0", "0", "0", "0"],
        "value": ["5V", "1k", "1k", "invalid"],
        "tolerance_pct": [None, None, None, None]
    })

    original = raw.copy(deep=True)

    cleaned = clean_netlist(raw)

    # Invalid resistor and duplicate removed
    assert len(cleaned) == 2

    # Verify electrical values
    assert cleaned["value"].tolist() == [5.0, 1000.0]

    # Verify standardized types
    assert cleaned["type"].tolist() == ["V", "R"]

    # Check default tolerances
    assert cleaned["tolerance_pct"].tolist() == [0.0, 5.0]

    # Ensure original DataFrame was not modified
    pd.testing.assert_frame_equal(raw, original)
