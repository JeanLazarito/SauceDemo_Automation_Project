# SauceDemo Automation Project

Browser tests for [SauceDemo](https://www.saucedemo.com/) written in Python with Selenium WebDriver and pytest. Page objects hold locators and browser actions. Test modules describe scenarios and assertions.

## Latest recorded run

The report `reports/all_2026-12-18_23-31-09.html` is the most recent run included with this project.

| Outcome | Count |
| --- | ---: |
| Passed | 96 |
| Failed | 3 |
| Expected failures (XFAIL) | 15 |
| Unexpected passes (XPASS) | 0 |
| Skipped or errors | 0 |
| Reruns | 0 |
| **Total cases** | **114** |

The run took about 6 minutes. Pass rate, counting expected failures in the total: 84.2 percent (96 of 114).

The three failures are the checkout cases TC-CHK-009, TC-CHK-010 and TC-CHK-011. They show that SauceDemo accepts first name, last name or postal code fields that contain only spaces. The 15 expected failures document known defects in the `problem_user`, `error_user` and `visual_user` accounts.

## Statement coverage

Statement coverage is the share of executable statements in `pages/` and `tests/` that the suite ran. It measures execution, not whether every assertion was meaningful. The figures below are from `SauceDemo_TestCases.csv`, which reports them for the latest run.

| Scope | Statements | Covered | Missing | Statement coverage |
| --- | ---: | ---: | ---: | ---: |
| Application pages (`pages/`) | 415 | 394 | 21 | 94.94% |
| Test scripts (`tests/`) | 410 | 399 | 11 | 97.32% |
| **Combined** | **825** | **793** | **32** | **96.12%** |

The coverage report itself (`reports/coverage/index.html`) is not included in this project, so these figures cannot be checked from the upload. Run `pytest` to generate a fresh report, which lists the missing line numbers for each file.

An earlier version of this README reported 801 statements at 97 percent. That figure does not match the CSV and has been removed.

## Project structure

```text
config/                 URLs, accounts, product data, timeouts
pages/                  Page objects: login, inventory, cart, checkout, overview
pages/components/       Header cart, side menu, footer
tests/                  Eight test modules, 114 cases
utilities/              Price arithmetic and screenshot file names
reports/                Generated HTML execution and coverage reports
screenshots/            Failure and expected-failure screenshots, by module
conftest.py             Browser fixtures, page fixtures and reporting hooks
pytest.ini              Default pytest options and markers
requirements.txt        Python dependencies
```

| Module | Covers | Cases |
| --- | --- | ---: |
| test_login.py | Sign-in, validation, locked account, special users | 14 |
| test_inventory.py | Product list, prices, add and remove, sorting, product details | 37 |
| test_navigation.py | Header cart, footer, side menu, Dynamic Catalog | 21 |
| test_cart.py | Shopping cart contents and actions | 13 |
| test_checkout.py | Checkout information form and overview totals | 15 |
| test_overview.py | Checkout overview page | 6 |
| test_order.py | Order completion | 3 |
| test_logout.py | Logout and protected pages | 5 |

## Setup

You need Python 3 and Google Chrome. Firefox is optional. The recorded run used Python 3.15.2 on Windows 11.

From the project folder in PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

On macOS or Linux, use `python3 -m venv .venv` and `source .venv/bin/activate`.

Selenium locates or obtains a driver that matches your installed browser. You do not need to download a driver manually.

## Running tests

```powershell
pytest                                              # full suite
pytest tests/test_cart.py                           # one module
pytest tests/test_cart.py::test_TC_CART_004_remove_product_from_cart
pytest -m regression                                # regression group
pytest -m refresh                                   # browser refresh tests
pytest --browser firefox                            # Firefox instead of Chrome
pytest tests/test_login.py --slow 0.5               # pause after each action
pytest --html=reports/custom.html                   # named report file
```

The suite runs two tests in parallel (`-n 2`). A test that fails with a timeout, stale element or intercepted click is rerun once. Assertion failures are not rerun.

Browsers run headless on every run because `pytest.ini` includes `--headless` in its default options. The command line cannot turn this off. To watch the browser, change `addopts` in `pytest.ini` or override it for one run (`pytest -o addopts=""`, then add back the options you need).

## Reports and screenshots

Each run writes:

- `reports/<name>_<timestamp>.html`: a self-contained HTML execution report. The name is `all` for a full run, or the module name for a single module.
- `reports/coverage/index.html`: a statement coverage report for `pages/` and `tests/`.
- `screenshots/<module>/`: a screenshot for each failure and each expected failure. These are also embedded in the execution report.

The coverage report is not included in this project. Run `pytest` to create it. Coverage shows which statements ran. It does not show whether the assertions were meaningful.

## Deliverables in this project

- `SauceDemo_Automation_Project.zip` contents (this folder): code, configuration and the latest execution report.
- Companion documents, prepared separately: Software Requirements Specification, Test Plan, Technical Documentation and User Manual.

## Configuration

Edit `config/config.py` to change URLs, accounts, product data, checkout test data or timeouts. Browser fixtures and reporting are in `conftest.py`. Default pytest options are in `pytest.ini`.

Accounts use the shared password `secret_sauce`. These are public demonstration accounts. Do not reuse this pattern for any system that is not a public demonstration. Consider reading the password from an environment variable.

## Known issues

- `requirements.txt` does not pin versions. Record the installed versions with each run.
- `__pycache__` folders are generated files. Exclude them from version control.
- `--headless` is enabled through `pytest.ini`, so a visible browser needs a configuration change (see Running tests).