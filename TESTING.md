# Testing Guide for Risk Portal

## Overview

Comprehensive testing suite for the Risk Portal application, including:
- **Unit Tests** (Backend API + Frontend Components)
- **Integration Tests** (API + Database)
- **E2E Tests** (Complete user workflows)

## Test Coverage Goals

| Layer | Target Coverage | Current |
|-------|----------------|---------|
| Backend API | 80% | TBD |
| Frontend Components | 70% | TBD |
| Integration | 70% | TBD |
| E2E Critical Paths | 100% | TBD |

## Quick Start

### Run All Tests

```bash
# Backend tests
pip install -r requirements-test.txt
pytest

# Frontend tests
cd frontend
npm test

# E2E tests
npx playwright test
```

### Run Specific Test Suites

```bash
# Backend unit tests only
pytest backend/tests/unit -v

# Backend integration tests only
pytest backend/tests/integration -v

# Frontend component tests
cd frontend && npm test -- --testPathPattern=components

# E2E tests for specific page
npx playwright test home.spec.ts
```

## Backend Testing

### Unit Tests

Located in `backend/tests/unit/`

**Test Structure:**
```python
# test_home_api.py
class TestHomeAPI:
    """Test suite for Home API"""

    def test_get_home_summary_success(self, client, sample_data):
        """Test successful home summary retrieval"""
        response = client.get("/api/home/summary")
        assert response.status_code == 200
        # ... assertions
```

**Running:**
```bash
# All unit tests
pytest backend/tests/unit

# Specific test file
pytest backend/tests/unit/test_home_api.py

# Specific test function
pytest backend/tests/unit/test_home_api.py::TestHomeAPI::test_get_home_summary_success

# With coverage
pytest backend/tests/unit --cov=backend --cov-report=html
```

**Available Fixtures:**
- `client` - FastAPI TestClient
- `mock_lakebase` - Mocked Lakebase connection
- `mock_unity_catalog` - Mocked Unity Catalog connection
- `sample_desk_summary` - Sample desk risk data
- `sample_var_summary` - Sample VaR data
- `sample_approval_requests` - Sample workflow data

### Integration Tests

Located in `backend/tests/integration/`

**Purpose:** Test complete API workflows with mocked database

**Running:**
```bash
# All integration tests
pytest backend/tests/integration -v

# Mark-based selection
pytest -m "integration and not slow"

# Parallel execution
pytest backend/tests/integration -n 4
```

**Key Test Scenarios:**
1. Home → Desk Detail → Governance (user navigation flow)
2. Approval workflow (list → approve → verify)
3. Real-time monitoring data flow
4. Scenario analysis execution
5. Error handling (DB failures, timeouts)
6. Concurrent requests
7. Performance benchmarks

### Test Markers

```python
@pytest.mark.unit  # Unit test
@pytest.mark.integration  # Integration test
@pytest.mark.slow  # Slow-running test
@pytest.mark.api  # API endpoint test
@pytest.mark.db  # Database test
@pytest.mark.governance  # Governance feature test
```

**Running by marker:**
```bash
pytest -m "unit"
pytest -m "integration and not slow"
pytest -m "governance"
```

## Frontend Testing

### Component Tests

Located in `frontend/src/__tests__/`

**Framework:** Jest + React Testing Library

**Running:**
```bash
cd frontend

# Watch mode (default)
npm test

# Coverage mode
npm run test:coverage

# Specific file
npm test -- Home.test.tsx

# Update snapshots
npm test -- -u
```

**Test Structure:**
```typescript
describe('Home Page', () => {
  it('renders summary data after loading', async () => {
    render(<BrowserRouter><Home /></BrowserRouter>);

    await waitFor(() => {
      expect(screen.getByText('Risk Summary')).toBeInTheDocument();
    });
  });
});
```

**Testing Best Practices:**
1. ✅ Test user behavior, not implementation
2. ✅ Use accessible queries (getByRole, getByLabelText)
3. ✅ Mock API calls with realistic data
4. ✅ Test loading, success, and error states
5. ❌ Don't test internal component state
6. ❌ Don't test style/CSS

### Testing User Interactions

```typescript
// Click button
fireEvent.click(screen.getByText('承認'));

// Type in input
fireEvent.change(input, { target: { value: '2026-03-25' } });

// Navigate
fireEvent.click(screen.getByText('Governance'));
expect(window.location.pathname).toBe('/governance');
```

## E2E Testing

### Playwright Tests

Located in `tests/e2e/`

**Running:**
```bash
# All E2E tests
npx playwright test

# Headed mode (see browser)
npx playwright test --headed

# Specific browser
npx playwright test --project=chromium

# Specific file
npx playwright test governance.spec.ts

# Debug mode
npx playwright test --debug

# UI mode (recommended)
npx playwright test --ui

# Show report
npx playwright show-report
```

**Test Structure:**
```typescript
test.describe('Home Page E2E', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('/');
  });

  test('should display KPI cards', async ({ page }) => {
    await expect(page.locator('text=Total PnL')).toBeVisible();
  });
});
```

**Key E2E Test Suites:**

#### home.spec.ts
- KPI card display
- Desk summary table
- Approval requests
- Scenario triggers
- Navigation
- Responsive design

#### governance.spec.ts (SHOWTIME)
- Data Lineage tab
- Audit Log tab
- Time Travel tab
- Table History tab
- Complete governance workflow
- SHOWTIME messaging

**Testing Across Devices:**
```bash
# Mobile
npx playwright test --project="Mobile Chrome"

# Tablet
npx playwright test --project="Mobile Safari"

# Desktop browsers
npx playwright test --project=chromium
npx playwright test --project=firefox
npx playwright test --project=webkit
```

## Test Data

### Fixtures

**Backend fixtures** (`backend/tests/conftest.py`):
```python
@pytest.fixture
def sample_desk_summary():
    return [
        {
            "desk": "IR Trading",
            "total_pnl_usd": 12300000,
            "var_utilization_pct": 81,
            ...
        }
    ]
```

**Frontend mocks**:
```typescript
const mockSummaryData = {
  total_pnl: 45200000,
  max_var_utilization: 91,
  ...
};

global.fetch = jest.fn().mockResolvedValue({
  json: async () => mockSummaryData,
});
```

### Creating Test Data

For **new features**, add fixtures in `conftest.py`:

```python
@pytest.fixture
def sample_new_feature_data():
    """Sample data for new feature"""
    return [
        {
            "field1": "value1",
            "field2": 12345,
            ...
        }
    ]
```

## Testing New Features

### Workflow for Adding Tests

1. **Write Test First** (TDD approach)
   ```bash
   # Create test file
   touch backend/tests/unit/test_new_feature_api.py

   # Write failing test
   def test_new_feature_returns_data(client):
       response = client.get("/api/new-feature")
       assert response.status_code == 200
   ```

2. **Implement Feature**
   ```python
   # backend/api/routes/new_feature.py
   @router.get("/data")
   async def get_new_feature_data():
       return {"data": []}
   ```

3. **Verify Test Passes**
   ```bash
   pytest backend/tests/unit/test_new_feature_api.py -v
   ```

4. **Add Integration Test**
   ```python
   # backend/tests/integration/test_new_feature_integration.py
   def test_new_feature_workflow(client, mock_db):
       # Test complete workflow
       ...
   ```

5. **Add E2E Test**
   ```typescript
   // tests/e2e/new-feature.spec.ts
   test('should display new feature', async ({ page }) => {
       await page.goto('/new-feature');
       await expect(page.locator('text=New Feature')).toBeVisible();
   });
   ```

### Example: Adding "Risk Alerts" Feature

```bash
# 1. Backend unit test
cat > backend/tests/unit/test_alerts_api.py << 'EOF'
def test_get_alerts_success(client):
    response = client.get("/api/alerts")
    assert response.status_code == 200
    assert "alerts" in response.json()
EOF

# 2. Frontend component test
cat > frontend/src/__tests__/components/AlertsPanel.test.tsx << 'EOF'
test('renders alert list', () => {
    render(<AlertsPanel />);
    expect(screen.getByText('Risk Alerts')).toBeInTheDocument();
});
EOF

# 3. E2E test
cat > tests/e2e/alerts.spec.ts << 'EOF'
test('displays alert notifications', async ({ page }) => {
    await page.goto('/');
    await expect(page.locator('[data-testid="alert-icon"]')).toBeVisible();
});
EOF

# 4. Run all tests
pytest backend/tests/unit/test_alerts_api.py
cd frontend && npm test -- AlertsPanel.test.tsx
npx playwright test alerts.spec.ts
```

## Continuous Integration

### GitHub Actions Workflow

```yaml
# .github/workflows/test.yml
name: Tests

on: [push, pull_request]

jobs:
  backend-tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.10'
      - name: Install dependencies
        run: |
          pip install -r requirements.txt
          pip install -r requirements-test.txt
      - name: Run tests
        run: pytest --cov=backend --cov-report=xml
      - name: Upload coverage
        uses: codecov/codecov-action@v3

  frontend-tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Set up Node
        uses: actions/setup-node@v3
        with:
          node-version: '18'
      - name: Install dependencies
        run: cd frontend && npm ci
      - name: Run tests
        run: cd frontend && npm run test:coverage

  e2e-tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Install Playwright
        run: npx playwright install --with-deps
      - name: Run E2E tests
        run: npx playwright test
      - name: Upload report
        if: always()
        uses: actions/upload-artifact@v3
        with:
          name: playwright-report
          path: playwright-report/
```

## Test Maintenance

### Keeping Tests Updated

1. **Run tests before commits**
   ```bash
   # Add to .git/hooks/pre-commit
   pytest && cd frontend && npm test --watchAll=false
   ```

2. **Update fixtures when API changes**
   - Modify `conftest.py` fixtures
   - Update mock data in frontend tests

3. **Review coverage regularly**
   ```bash
   pytest --cov=backend --cov-report=html
   open htmlcov/index.html
   ```

4. **Clean up obsolete tests**
   - Remove tests for removed features
   - Update tests for refactored code

## Troubleshooting

### Common Issues

**Issue: Tests fail with "Connection refused"**
```bash
# Ensure mock is properly configured
@patch('backend.db.lakebase.lakebase')
def test_function(mock_lb):
    mock_lb.execute_query.return_value = []
```

**Issue: Frontend tests timeout**
```typescript
// Increase timeout
await waitFor(() => {
    expect(screen.getByText('Data')).toBeInTheDocument();
}, { timeout: 10000 });
```

**Issue: E2E tests flaky**
```typescript
// Add explicit waits
await page.waitForLoadState('networkidle');
await page.waitForSelector('text=Data', { timeout: 10000 });
```

## Test Metrics

Track these metrics:
- **Coverage**: Target 70%+ for all layers
- **Test Count**: Growing with features
- **Execution Time**: Keep under 5 minutes
- **Flakiness**: < 1% failure rate

## Resources

- [pytest documentation](https://docs.pytest.org/)
- [Testing Library](https://testing-library.com/react)
- [Playwright docs](https://playwright.dev/)
- [FastAPI testing](https://fastapi.tiangolo.com/tutorial/testing/)

---

**Last Updated**: 2026-03-25
**Test Suite Version**: 1.0.0
