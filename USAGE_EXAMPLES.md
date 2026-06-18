# 📖 WebSEAL Log Parser & Viewer Usage Examples

## Quick Start

### 1. Basic Parsing

```bash
# Parse log with output to webseal_parsed.json
python3 webseal_parser.py files/pdweb.debug.log

# Parse with custom output file
python3 webseal_parser.py files/pdweb.debug.log my_output.json
```

### 2. Open Visualizer

```bash
# macOS
open webseal_viewer.html

# Linux
xdg-open webseal_viewer.html

# Windows
start webseal_viewer.html
```

## Usage Scenarios

### Scenario 1: Find Cause of 403 Error

**Task:** User receives 403 Forbidden, need to understand why.

**Steps:**
1. Parse log: `python3 webseal_parser.py production.log`
2. Open `webseal_viewer.html`
3. Load `webseal_parsed.json`
4. In "Response Code" filter enter `403`
5. Find user's requests by Source IP
6. Expand request details
7. Check:
   - Headers (especially authentication headers)
   - Cookies (session tokens)
   - Flow Type (if partial - backend issue)
   - URL (possibly wrong path)

**Result:** Discovered missing required cookie or expired session token.

---

### Scenario 2: Performance Analysis

**Task:** Some requests are slow, need to find bottleneck.

**Steps:**
1. Parse log: `python3 webseal_parser.py performance_test.log`
2. Open visualizer
3. Load JSON
4. Visually look for requests with high duration (displayed in ms)
5. Expand details
6. Look at timestamps of each part:
   - Browser → WebSEAL (network latency)
   - WebSEAL → Backend (proxying time)
   - Backend → WebSEAL (backend processing time)
   - WebSEAL → Browser (response time)

**Result:** Identified that backend responds slowly (large difference between WebSEAL→Backend and Backend→WebSEAL).

---

### Scenario 3: User Session Tracing

**Task:** User reported an issue, need to trace all their activity.

**Steps:**
1. Get user's IP: `5.5.1.34`
2. Parse log: `python3 webseal_parser.py user_session.log`
3. In visualizer filter by Source IP: `5.5.1.34`
4. See all user's requests in chronological order
5. Check sequence:
   - Login (POST /login)
   - Get data (GET /api/...)
   - Actions (POST /api/...)
6. Look for anomalies:
   - Partial flows (incomplete requests)
   - 4xx/5xx errors
   - Missing expected requests

**Result:** Discovered that after certain action session was reset (cookie changed).

---

### Scenario 4: Backend Issues Diagnosis

**Task:** Backend periodically doesn't respond, need to find pattern.

**Steps:**
1. Parse log: `python3 webseal_parser.py backend_issues.log`
2. In visualizer select Flow Type: "Partial (No Backend Response)"
3. Analyze:
   - Which URLs most often don't get response
   - What time issues occur (by timestamps)
   - Which backend server (look in WebSEAL→Backend part, remote_addr field)
4. Group by backend server
5. Check if there's correlation with specific request types

**Result:** Discovered that specific backend server (5.5.2.99:8444) doesn't respond to POST requests to /api/heavy-operation.

---

### Scenario 5: Verify Correct Proxying

**Task:** Ensure WebSEAL correctly passes headers to backend.

**Steps:**
1. Parse log: `python3 webseal_parser.py proxy_test.log`
2. Find test request by URL
3. Expand details
4. Compare parts:
   - **Browser → WebSEAL**: look at original headers
   - **WebSEAL → Backend**: verify added:
     - `iv-user` (authenticated user)
     - `iv-groups` (user groups)
     - `iv-remote-address` (original client IP)
     - `via` (proxy chain)
     - `x-forwarded-host` (original host)
5. Check cookies - should be passed through

**Result:** Confirmed WebSEAL correctly adds authentication headers and preserves cookies.

---

### Scenario 6: Cache Analysis

**Task:** Understand which requests are served from cache.

**Steps:**
1. Parse log: `python3 webseal_parser.py cache_analysis.log`
2. In visualizer filter Flow Type: "Simple (2-part)"
3. These requests are served without backend call
4. Analyze:
   - Which URLs are cached (usually static: .js, .css, .png)
   - Check headers in response:
     - `cache-control`
     - `expires`
     - `etag`
     - `age`
5. Compare with 4-part requests to same URLs

**Result:** Determined that static resources (/apollo/26.0.1.1.2/...) are correctly cached for 1 year (max-age=31536000).

---

### Scenario 7: Data Leak Detection

**Task:** Check if sensitive data is transmitted in URL or headers.

**Steps:**
1. Parse log: `python3 webseal_parser.py security_audit.log`
2. In visualizer use URL filter
3. Look for suspicious patterns:
   - Passwords in URL: `password=`, `pwd=`
   - Tokens in URL: `token=`, `auth=`
   - Personal data: `ssn=`, `credit_card=`
4. Check headers:
   - Authorization headers should be in correct format
   - Sensitive cookies should have Secure and HttpOnly flags
5. Expand details of suspicious requests

**Result:** Discovered some requests pass session token in URL instead of cookie (insecure).

---

### Scenario 8: CORS Issues Debug

**Task:** Frontend gets CORS errors, need to understand why.

**Steps:**
1. Parse log: `python3 webseal_parser.py cors_debug.log`
2. Look for OPTIONS requests (preflight)
3. Check headers in request:
   - `origin`
   - `access-control-request-method`
   - `access-control-request-headers`
4. Check headers in response:
   - `access-control-allow-origin`
   - `access-control-allow-credentials`
   - `access-control-allow-methods`
   - `access-control-allow-headers`
5. Compare with actual request (GET/POST after OPTIONS)

**Result:** Discovered backend doesn't return correct `access-control-allow-origin` header.

---

## Useful Commands

### Parsing with Output Redirect

```bash
# Save statistics to file
python3 webseal_parser.py input.log output.json > stats.txt 2>&1
```

### Parsing Large Files

```bash
# For very large files (>1GB) can filter first
grep "thread(5)" pdweb.debug.log > thread5.log
python3 webseal_parser.py thread5.log thread5.json
```

### Quick JSON Structure Check

```bash
# View first request
cat webseal_parsed.json | python3 -m json.tool | head -100

# Count requests
cat webseal_parsed.json | python3 -c "import json, sys; print(len(json.load(sys.stdin)['requests']))"
```

## Tips for Effective Use

### 1. Combine Filters

Use multiple filters simultaneously:
- Source IP: `5.5.1.34`
- URL: `/api/`
- Response Code: `500`

This helps quickly find specific problematic requests.

### 2. Analyze Time Patterns

Pay attention to timestamps:
- Group errors by time
- Look for periodic issues
- Compare with known events (deploy, load)

### 3. Study Cookies

Cookies often contain important information:
- Session IDs - for session tracing
- Authentication tokens - for authorization check
- Feature flags - for configuration understanding

### 4. Compare Successful and Failed Requests

Find successful request (200) and failed (4xx/5xx) to same URL:
- Compare headers
- Compare cookies
- Find differences

### 5. Use Browser DevTools

After loading JSON in visualizer:
- Open DevTools (F12)
- In Console available variables:
  - `allRequests` - all requests
  - `filteredRequests` - filtered requests
- Can execute JavaScript for additional analysis

Example:
```javascript
// Find all requests with specific cookie
allRequests.filter(r => 
  r.parts.some(p => p.cookies && p.cookies.CSID === 'specific-value')
)

// Calculate average response time
const times = allRequests
  .filter(r => r.total_duration_ms)
  .map(r => r.total_duration_ms);
const avg = times.reduce((a,b) => a+b, 0) / times.length;
console.log('Average:', avg, 'ms');
```

---

## Troubleshooting

### Issue: Parser doesn't find requests

**Solution:**
1. Check log format - should be pdweb.debug
2. Ensure log contains separators (Browser ===> PD, etc.)
3. Check file is not corrupted

### Issue: Visualizer doesn't load JSON

**Solution:**
1. Check file is valid JSON
2. Open DevTools and look at errors in Console
3. Try smaller file for test

### Issue: Slow loading in visualizer

**Solution:**
1. Use filters to reduce displayed requests
2. Split large log into several smaller ones
3. Use "No Pagination (All)" option to test performance with all items

---

**Last Updated:** 2026-06-17