import pytest

from calculations.aggregate_impact import calculate_aggregate_impact
from calculations.bitumen_ductility import calculate_ductility
from calculations.bitumen_penetration import calculate_penetration
from calculations.bitumen_softening_point import calculate_softening_point
from calculations.cbr import calculate_cbr
from calculations.sieve_analysis import calculate_sieve_analysis
from utils.export import results_to_csv
from utils.validation import evaluate_specification, parse_number_list


def test_sieve_analysis_normal_and_mass_check():
    result = calculate_sieve_analysis([4.75, 2.36, 0.6], [200, 300, 400], 1000)
    assert result["retained_total"] == 900
    assert result["table"]["% passing"].iloc[-1] == pytest.approx(10)


def test_sieve_rejects_excess_mass():
    with pytest.raises(ValueError): calculate_sieve_analysis([4.75], [101], 100)


def test_aggregate_impact():
    assert calculate_aggregate_impact(500, 125)["impact_value"] == pytest.approx(25)
    with pytest.raises(ValueError): calculate_aggregate_impact(0, 1)


def test_cbr_interpolation_and_invalid_lengths():
    result = calculate_cbr([0, 2.5, 5], [0, 70, 105], {2.5: 70, 5: 105})
    assert result["cbr"][2.5] == pytest.approx(100)
    with pytest.raises(ValueError): calculate_cbr([0], [0])


def test_bitumen_modules():
    assert calculate_penetration([60, 62, 58])["mean"] == pytest.approx(60)
    assert calculate_ductility([75, 80])["range"] == pytest.approx(5)
    assert calculate_softening_point([48, 50])["mean"] == pytest.approx(49)
    with pytest.raises(ValueError): calculate_softening_point([50])


def test_validation_and_export():
    assert parse_number_list("1, 2 3", "x") == [1, 2, 3]
    with pytest.raises(ValueError): parse_number_list("", "x")
    assert evaluate_specification(5, {"min": 4, "max": 6}) == "PASS"
    assert evaluate_specification(5, {"min": None, "max": None}) == "NOT CONFIGURED"
    payload = results_to_csv([{"test_name": "CBR", "observations": {"x": 1}, "calculated": {"y": 2}, "specification": {}, "status": "PASS"}])
    assert b"CBR" in payload and b"observations" in payload
