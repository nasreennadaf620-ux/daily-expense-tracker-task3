# Test Plan and Test Record

Use this checklist on the laptop where the application runs. Record the actual result and date after performing each test. Do not mark a test as passed until it has been performed.

| ID | Test | Expected result | Result to record |
|---|---|---|---|
| T01 | Open the home page | Dashboard loads without a server error | Pending local verification |
| T02 | Set a valid daily budget | Success message; budget appears in daily summary | Pending local verification |
| T03 | Set budget to zero, negative, text, NaN or Infinity through an API test | Request is rejected with a validation message | Automated test |
| T04 | Add an expense with category and positive amount | Expense is saved and today's total updates | Pending local verification |
| T05 | Add an expense with an empty category | Validation message; no record is added | Automated test |
| T06 | Add an expense with zero, negative, NaN or Infinity amount | Validation message; no record is added | Automated test |
| T07 | View all expenses | Saved expense records appear in newest-first order | Pending local verification |
| T08 | Search by category | Only matching categories are displayed | Pending local verification |
| T09 | Filter by date | Only expenses on the selected date appear | Pending local verification |
| T10 | Clear search filters | The complete expense list is restored | Pending local verification |
| T11 | Edit an expense | Updated category, amount and note are saved | Pending local verification |
| T12 | Delete an expense | Selected record is removed after confirmation | Pending local verification |
| T13 | Restart the app and reload the page | Previously saved records remain available | Pending local verification |
| T14 | Enter a long category or note | Input is rejected with a clear message | Automated test / local verification |
| T15 | View on a narrow/mobile-sized browser window | Sections fit the available width and remain usable | Pending local verification |

## Automated tests

Run:

```bash
python -m unittest discover -s tests -v
```

The test suite uses a temporary database and does not alter the user's project database.

## Manual verification evidence

Add actual screenshots to the final report for: (1) dashboard, (2) all expenses, (3) category search, and (4) date filter. Capture the latest version of the application after installing the improved files. The earlier screenshots show the previous version and should not be described as evidence for later code changes unless those same features are retested.
