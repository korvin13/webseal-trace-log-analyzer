# 🔍 IBM WebSEAL Log Parser & Viewer

Production-grade tools for parsing and visualizing IBM WebSEAL pdweb.debug logs.

## 📋 Table of Contents

- [Overview](#overview)
- [Components](#components)
- [Quick Start](#quick-start)
- [Parser](#parser)
- [Visualizer](#visualizer)
- [Flow Types](#flow-types)
- [Usage Examples](#usage-examples)

## 🎯 Overview

This project provides two tools:

1. **Python Parser** - converts raw WebSEAL logs into structured JSON
2. **HTML Visualizer** - interactive web interface for log analysis

### Key Features

✅ **HTTP Request Reconstruction** from multiple log entries  
✅ **Request Boundary Detection** accounting for thread ID reuse  
✅ **Support for All Flow Types** (2-part, 4-part, backend-only, partial)  
✅ **Complete Data Extraction** (headers, cookies, timestamps, response codes)  
✅ **Powerful Filters** (IP, URL, method, response code, flow type)  
✅ **High Performance** with pagination for large files  
✅ **Offline Operation** - no server required

## 📦 Components

### 1. webseal_parser.py

Python script for parsing WebSEAL logs.

**Requirements:**
- Python 3.7+
- Standard library (no external dependencies)

**Features:**
- Parse large files (100k+ lines)
- Group entries by thread ID
- Detect request flow type
- Extract headers and cookies
- Calculate request duration
- Statistics by flow types and response codes

### 2. webseal_viewer.html

Single-page web application for visualization.

**Features:**
- Drag & drop JSON loading
- Filter by 5 parameters
- Color-coded flow type indicators
- Expandable request details
- Separate cookie display
- Pagination (50/100/150/200 items per page or all)
- Responsive design

## 🚀 Quick Start

### Step 1: Parse Log

```bash
python3 webseal_parser.py files/pdweb.debug.log output.json
```

**Output:**
```
Parsing file: files/pdweb.debug.log
  Processed lines: 10000
  Processed lines: 20000
  ...
Parsing complete. Found requests: 1817

=== Statistics ===
Total requests: 1817

Flow types:
  full_proxy_4part: 1489
  backend_only: 14
  partial_no_backend_response: 300
  simple_2part: 14

Response codes:
  200: 1502
  302: 1
  400: 2
  403: 6
  404: 2

✅ Parsing completed successfully!
📄 Result saved to: output.json
```

### Step 2: Visualization

1. Open `webseal_viewer.html` in browser
2. Drag & drop `output.json` into upload zone
3. Use filters for analysis

## 🔧 Parser

### Usage

```bash
python3 webseal_parser.py <input_log_file> [output_json_file]
```

**Parameters:**
- `input_log_file` - path to pdweb.debug.log file
- `output_json_file` - path to save JSON (default: webseal_parsed.json)

### Output JSON Structure

```json
{
  "total_requests": 1817,
  "parsed_at": "2026-06-17T21:25:34.770608",
  "requests": [
    {
      "request_id": "641ebbc9ec97ecd6",
      "start_time": "2026-01-01-11:56:33.864+02:00",
      "end_time": "2026-01-01-11:56:33.919+02:00",
      "thread_id": 5,
      "source_ip": "5.5.1.34",
      "http_method": "GET",
      "url": "/Titan/gatewayAPI/contactUs/subjects/0004261633",
      "response_code": 200,
      "flow_type": "full_proxy_4part",
      "total_duration_ms": 55.0,
      "parts": [
        {
          "type": "browser_to_webseal",
          "timestamp": "2026-01-01-11:56:33.864+02:00",
          "thread_id": 5,
          "fd": 303,
          "local_addr": "5.5.1.51:443",
          "remote_addr": "5.5.1.34:10536",
          "http_method": "GET",
          "url": "/Titan/gatewayAPI/contactUs/subjects/0004261633",
          "http_version": "1.1",
          "headers": {
            "host": "uata.test.org",
            "user-agent": "Mozilla/5.0...",
            ...
          },
          "cookies": {
            "CSID": "685c955e-72f3-4f9a-b2d2-5a0e54e04be5",
            "language": "HEBREW",
            ...
          }
        },
        ...
      ]
    }
  ]
}
```

### Algorithm

1. **Line-by-line reading** of log file
2. **Separator detection** (Browser ===> PD, PD ===> BackEnd, etc.)
3. **Data extraction** (timestamp, thread ID, headers, cookies)
4. **Grouping by thread ID** accounting for reuse
5. **Pattern detection** of request (2-part, 4-part, partial)
6. **Request object creation** with complete data
7. **JSON export** with metadata

## 🎨 Visualizer

### Interface

#### Upload Zone
- Drag & drop support
- File selection button
- Loading indicator

#### Filter Panel
- **Source IP** - filter by client IP address
- **URL** - substring search in URL
- **HTTP Method** - select method (GET, POST, etc.)
- **Response Code** - filter by response code
- **Flow Type** - select flow type
- **Page Size** - 50/100/150/200 or No Pagination (All)

#### Request List
- Compact display with key information
- Color indicators for flow type and status
- Expandable details on click
- Pagination for large lists

#### Request Details
- All request parts (browser→webseal→backend→webseal→browser)
- HTTP request/response lines
- Header tables
- Separate cookie table
- Metadata (thread ID, FD, addresses)

### Color Scheme

#### Flow Types
- 🟢 **Green** - Full Proxy (4-part) - complete successful flow
- 🔵 **Blue** - Simple (2-part) - direct response (cache/static)
- 🟡 **Yellow** - Backend Only - backend request only
- 🔴 **Red** - Partial - incomplete flow (error)

#### Response Codes
- 🟢 **2xx** - Success
- 🔵 **3xx** - Redirect
- 🟡 **4xx** - Client Error
- 🔴 **5xx** - Server Error

#### Request Parts
- 🟢 **Browser → WebSEAL** - incoming request
- 🔵 **WebSEAL → Backend** - proxying to backend
- 🟡 **Backend → WebSEAL** - response from backend
- 🔴 **WebSEAL → Browser** - response to client

## 📊 Flow Types

### 1. Full Proxy (4-part) ✅
Complete successful flow through proxy:
```
Browser → WebSEAL → Backend → WebSEAL → Browser
```

### 2. Simple (2-part) 🔵
Direct response without backend (cache, static):
```
Browser → WebSEAL → Browser
```

### 3. Backend Only 🟡
Internal request (health check):
```
WebSEAL → Backend → WebSEAL
```

### 4. Partial - No Backend Response 🔴
Backend did not respond:
```
Browser → WebSEAL → Backend (timeout/error)
```

### 5. Partial - No Browser Response 🔴
Response to client not sent:
```
Browser → WebSEAL → Backend → WebSEAL (connection lost)
```

## 💡 Usage Examples

### Example 1: Find Slow Requests

1. Open visualizer
2. Load JSON
3. Sort by duration (visually)
4. Expand details for analysis

### Example 2: Analyze 4xx/5xx Errors

1. In Response Code filter enter `400` or `500`
2. Check Flow Type - often partial flows
3. Study headers for diagnostics

### Example 3: Trace Specific User

1. Find user's Source IP
2. Enter in Source IP filter
3. Follow request sequence
4. Check cookies (session ID, tokens)

### Example 4: Analyze Backend Issues

1. Filter Flow Type: "Partial (No Backend Response)"
2. Check URL patterns
3. Study timing between parts
4. Identify problematic backend server

## 🔍 Implementation Details

### Parser

**Key Features:**
- Uses regular expressions for parsing
- Buffers request parts by thread ID
- Detects request completion by patterns
- Handles thread ID reuse
- Ignores incomplete requests at file start/end

**Performance:**
- ~140k lines in ~60 seconds
- Memory: O(n) where n = number of active threads
- No external dependencies

### Visualizer

**Technologies:**
- Vanilla JavaScript (ES6+)
- CSS Grid & Flexbox
- No frameworks
- Works offline

**Optimizations:**
- Pagination (50/100/150/200 items/page or all)
- Lazy rendering of details
- Debounce for filters (can be added)
- Virtual scrolling (for future versions)

## 📝 Known Limitations

1. **Thread ID Reuse** - parser detects completion by patterns, but may err in rare cases
2. **Incomplete Requests** - requests at file start/end may be skipped
3. **Large Files** - visualizer uses pagination, but loading JSON into memory can be slow for very large files (>100MB)
4. **Time Zones** - timestamps saved as-is, without conversion

## 🚀 Future Improvements

- [ ] Virtual scrolling for large lists
- [ ] Export filtered results
- [ ] Charts and statistics
- [ ] Search in headers/cookies content
- [ ] Compare two requests
- [ ] Timeline visualization
- [ ] Support for other WebSEAL log formats

## 📄 License

MIT License - free to use

## 👨‍💻 Author

Created as a production-grade solution for IBM WebSEAL log analysis.

---

**Version:** 1.0.0  
**Date:** 2026-06-17