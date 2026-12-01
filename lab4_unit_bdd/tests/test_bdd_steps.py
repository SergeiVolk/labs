"""Step definitions для features/date_range.feature (pytest-bdd)."""
import pytest
from pytest_bdd import given, parsers, scenarios, then, when

import main

scenarios("../features/date_range.feature")


@pytest.fixture
def ctx():
    """Общий контекст сценария: сюда шаги кладут входные данные и результат."""
    return {}


# ---------- Given ----------

@given(parsers.parse('the date string "{value}"'))
def given_date_string(ctx, value):
    ctx["value"] = value


@given("the empty date string")
def given_empty_date_string(ctx):
    ctx["value"] = ""


@given(parsers.parse('the range from "{start}" to "{end}"'))
def given_range(ctx, start, end):
    ctx["start"], ctx["end"] = start, end


# ---------- When ----------

@when("I validate the date string")
def when_validate(ctx):
    ctx["result"] = main.is_valid_date(ctx["value"])


@when("I count the days between the range boundaries")
def when_count_days(ctx):
    try:
        ctx["result"] = main.days_between(ctx["start"], ctx["end"])
    except ValueError as exc:
        ctx["error"] = exc


@when(parsers.parse('I check whether "{value}" is in the range'))
def when_in_range(ctx, value):
    ctx["result"] = main.in_range(value, ctx["start"], ctx["end"])


# ---------- Then ----------

@then("the date string is valid")
def then_valid(ctx):
    assert ctx["result"] is True


@then("the date string is not valid")
def then_not_valid(ctx):
    assert ctx["result"] is False


@then(parsers.parse("the result is {days:d} days"))
def then_days(ctx, days):
    assert "error" not in ctx
    assert ctx["result"] == days


@then("a value error is raised")
def then_value_error(ctx):
    assert isinstance(ctx.get("error"), ValueError)


@then("the date is in the range")
def then_in_range(ctx):
    assert ctx["result"] is True


@then("the date is not in the range")
def then_not_in_range(ctx):
    assert ctx["result"] is False
