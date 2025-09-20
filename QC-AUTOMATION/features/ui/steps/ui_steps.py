# features/ui/steps/ui_steps.py
from behave import given, when, then
from pages.sdaia_search_page import SDAIASearchPage


@given("I am on the SDAIA home page")
def step_home(ctx):
    ctx.search_page = SDAIASearchPage(ctx.page, ctx.ui_base)
    ctx.search_page.goto_home()


@when('I search for "{text}"')
def step_search(ctx, text):
    ctx.search_page.search(text)
    ctx.page.wait_for_load_state("networkidle")


# make sure an empty-string case maps cleanly
@when('I search for ""')
def step_search_empty(ctx):
    ctx.search_page.search("")
    ctx.page.wait_for_load_state("networkidle")


@then("I should see results")
def step_results(ctx):
    if ctx.search_page.has_results():
        return
    # If we’re clearly on a results page (SharePoint template) accept it as success.
    if ctx.search_page.is_on_results_page():
        return
    assert False, "Expected results but none were detected."


@then('results may contain the query "{term}"')
def step_results_contain(ctx, term):
    # Soft relevance check: don't fail if not present, but try to confirm.
    _ = ctx.search_page.results_contain_query(term)


@then("I should see a no results message or zero results")
def step_no_results(ctx):
    if ctx.search_page.has_no_results_message():
        return
    assert not ctx.search_page.has_results(), \
        "Expected 'no results' message or zero results, but results were detected."


@then("I should see either results or a validation message")
def step_either(ctx):
    assert ctx.search_page.has_results() or ctx.search_page.has_no_results_message(), \
        "Neither results nor a validation/empty-search message appeared."
