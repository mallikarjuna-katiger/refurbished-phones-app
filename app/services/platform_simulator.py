from typing import Tuple
from ..models import Phone, InternalCondition

# Platform-specific condition categories:
# X: New, Good, Scrap
# Y: 3 stars (Excellent), 2 stars (Good), 1 star (Usable)
# Z: New, As New, Good

PLATFORM_CONDITION_SUPPORT = {
    "X": {InternalCondition.NEW, InternalCondition.GOOD, InternalCondition.SCRAP},
    "Y": {InternalCondition.NEW, InternalCondition.AS_NEW, InternalCondition.GOOD, InternalCondition.SCRAP},
    "Z": {InternalCondition.NEW, InternalCondition.AS_NEW, InternalCondition.GOOD},  # SCRAP not supported on Z
}

def map_condition(platform: str, cond: InternalCondition) -> str:
    if platform == "X":
        mapping = {
            InternalCondition.NEW: "New",
            InternalCondition.AS_NEW: "Good",   # No 'As New' on X; we degrade to 'Good'
            InternalCondition.GOOD: "Good",
            InternalCondition.SCRAP: "Scrap",
        }
    elif platform == "Y":
        mapping = {
            InternalCondition.NEW: "3 stars (Excellent)",
            InternalCondition.AS_NEW: "3 stars (Excellent)",
            InternalCondition.GOOD: "2 stars (Good)",
            InternalCondition.SCRAP: "1 star (Usable)",
        }
    elif platform == "Z":
        mapping = {
            InternalCondition.NEW: "New",
            InternalCondition.AS_NEW: "As New",
            InternalCondition.GOOD: "Good",
        }
    else:
        raise ValueError("Unknown platform")
    return mapping[cond]

def can_list_on_platform(phone: Phone, platform: str) -> Tuple[bool, str]:
    if platform not in PLATFORM_CONDITION_SUPPORT:
        return False, "Unknown platform"
    if phone.stock <= 0:
        return False, "Out of stock"
    if phone.discontinued:
        return False, "Discontinued"
    if phone.condition not in PLATFORM_CONDITION_SUPPORT[platform]:
        return False, f"Condition '{phone.condition.value}' not supported on {platform}"
    return True, "OK"
