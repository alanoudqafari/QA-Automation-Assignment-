import requests
from behave import given, when, then
from config.settings import API_BASE, API_LOGIN, API_ME, API_USERNAME, API_PASSWORD

# --- Helpers ---
def json_field_present(resp, field):
    data = resp.json()
    return field in data and data[field]

# --- Given ---
@given("I have valid API credentials")
def step_valid_creds(ctx):
    ctx.username = API_USERNAME
    ctx.password = API_PASSWORD

@given("I have invalid API credentials")
def step_invalid_creds(ctx):
    ctx.username = "wronguser"
    ctx.password = "wrongpass"

@given("I am authenticated with valid credentials")
def step_authenticated(ctx):
    payload = {"username": API_USERNAME, "password": API_PASSWORD, "expiresInMins": 30}
    ctx.resp = requests.post(f"{API_BASE}{API_LOGIN}", json=payload)
    data = ctx.resp.json()
    ctx.access_token = data.get("accessToken")
    ctx.refresh_token = data.get("refreshToken")

@given("I am not authenticated")
def step_not_authenticated(ctx):
    ctx.access_token = None
    ctx.refresh_token = None

# --- When ---
@when('I send a POST request to "/auth/login" with the credentials')
def step_login(ctx):
    payload = {"username": ctx.username, "password": ctx.password, "expiresInMins": 30}
    ctx.resp = requests.post(f"{API_BASE}{API_LOGIN}", json=payload)

@when('I send a GET request to "/auth/me"')
def step_me(ctx):
    headers = {"Authorization": f"Bearer {ctx.access_token}"} if ctx.access_token else {}
    ctx.resp = requests.get(f"{API_BASE}{API_ME}", headers=headers)

@when('I send a POST request to "/auth/refresh" with the refresh token')
def step_refresh(ctx):
    payload = {"refreshToken": ctx.refresh_token, "expiresInMins": 30}
    ctx.resp = requests.post(f"{API_BASE}/auth/refresh", json=payload)

# --- Then ---
@then("the response status code should be 200")
def step_status_200(ctx):
    assert ctx.resp.status_code == 200, ctx.resp.text

@then("the response status code should be 400")
def step_status_400(ctx):
    assert ctx.resp.status_code == 400, ctx.resp.text

@then("the response status code should be 401 or 403")
def step_status_unauth(ctx):
    assert ctx.resp.status_code in (401, 403), ctx.resp.text

@then('the response should contain an "{field}"')
def step_contains_field(ctx, field):
    assert json_field_present(ctx.resp, field), f"'{field}' not found in {ctx.resp.json()}"

@then('the response should contain "{field1}" and "{field2}"')
def step_contains_two_fields(ctx, field1, field2):
    data = ctx.resp.json()
    assert field1 in data and field2 in data, f"Missing fields in {data}"

@then('the response should contain a new "accessToken"')
def step_contains_new_access(ctx):
    assert json_field_present(ctx.resp, "accessToken"), ctx.resp.json()

@then('the response should contain a "refreshToken"')
def step_contains_refresh(ctx):
    data = ctx.resp.json()
    assert "refreshToken" in data and data["refreshToken"], f"No refreshToken found. Got: {data}"

@then('the response should contain "message"')
def step_contains_message(ctx):
    data = ctx.resp.json()
    assert "message" in data and data["message"], f"No message in response. Got: {data}"
