import pytest
from app.utils.normalization import normalize_mrn, normalize_patient_name

def test_normalize_mrn():
    """Test MRN normalization"""
    assert normalize_mrn("12 34 56") == "123456"
    assert normalize_mrn("MRN-123456") == "123456"
    assert normalize_mrn("123") is None

def test_normalize_patient_name():
    """Test name normalization"""
    assert normalize_patient_name("juan garcía") == "Juan García"
    assert normalize_patient_name("MARÍA") == "María"
