"""Story 1 business-rule tests.

These describe the intended behavior and stay skipped until the
pipeline functions are implemented.
"""

import pytest

SKIP = pytest.mark.skip(reason="Story 1 business logic is not implemented yet")


@SKIP
def test_keeps_highest_sync_batch_for_duplicate_id() -> None:
    """Same id in more than one sync_batch yields one line from the latest batch."""
    raise NotImplementedError


@SKIP
def test_merchant_prefix_match_ignores_case_and_store_numbers() -> None:
    """Merchant matching uses startswith on the merchant list, ignoring case."""
    raise NotImplementedError


@SKIP
def test_unknown_merchant_is_uncategorized_and_needs_review() -> None:
    """A merchant not on the list is Uncategorized with needs_review true."""
    raise NotImplementedError


@SKIP
def test_card_payment_legs_are_transfers() -> None:
    """Both legs of a card payment are transfers, not expense or income."""
    raise NotImplementedError


@SKIP
def test_negative_card_amount_that_is_not_a_payment_is_a_refund() -> None:
    """Refunds keep the purchase category and are not income."""
    raise NotImplementedError


@SKIP
def test_negative_bank_amount_that_is_not_a_transfer_is_a_deposit() -> None:
    """Sales payouts on the bank account are deposits."""
    raise NotImplementedError


@SKIP
def test_expected_first_15_format() -> None:
    """First 15 feed rows match expected_first_15.csv once logic exists."""
    raise NotImplementedError
