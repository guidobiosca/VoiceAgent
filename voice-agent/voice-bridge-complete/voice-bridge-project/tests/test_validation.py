import pytest
from app.utils.validation import SlotValidator
from app.models.enums import Priority

def test_validate_priority():
    """Test priority validation"""
    is_valid, error = SlotValidator.validate_slot_value("priority", "STAT")
    assert is_valid is True
    assert error is None

def test_validate_mrn():
    """Test MRN validation"""
    is_valid, _ = SlotValidator.validate_slot_value("patient_mrn", "123456")
    assert is_valid is True
    
    is_valid, error = SlotValidator.validate_slot_value("patient_mrn", "ABC123")
    assert is_valid is False

def test_calculate_completeness():
    """Test completeness calculation"""
    slots = {
        "origin": "UCI",
        "destination": "RX",
        "priority": "STAT",
        "patient_mrn": "123456"
    }
    completeness = SlotValidator.calculate_completeness(slots)
    assert completeness > 0
