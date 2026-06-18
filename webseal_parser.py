#!/usr/bin/env python3
"""
IBM WebSEAL pdweb.debug Log Parser
Production-grade parser for WebSEAL trace logs with request reconstruction
"""

import re
import json
import sys
from datetime import datetime
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field, asdict
from collections import defaultdict
import hashlib


@dataclass
class RequestPart:
    """Represents one part of an HTTP transaction"""
    type: str  # browser_to_webseal, webseal_to_backend, backend_to_webseal, webseal_to_browser
    timestamp: str
    thread_id: int
    fd: int
    local_addr: str
    remote_addr: str
    http_method: Optional[str] = None
    url: Optional[str] = None
    http_version: Optional[str] = None
    status_code: Optional[int] = None
    status_text: Optional[str] = None
    headers: Dict[str, str] = field(default_factory=dict)
    cookies: Dict[str, str] = field(default_factory=dict)
    raw_headers: str = ""
    body_size: Optional[int] = None
    processing_time_usec: Optional[int] = None


@dataclass
class HTTPRequest:
    """Represents a complete HTTP request with all its parts"""
    request_id: str
    start_time: str
    end_time: Optional[str] = None
    thread_id: int = 0
    source_ip: Optional[str] = None
    http_method: Optional[str] = None
    url: Optional[str] = None
    response_code: Optional[int] = None
    flow_type: str = "unknown"
    total_duration_ms: Optional[float] = None
    parts: List[RequestPart] = field(default_factory=list)
    
    def to_dict(self):
        """Convert to dictionary for JSON serialization"""
        result = asdict(self)
        # Convert parts to list of dicts
        result['parts'] = [asdict(part) for part in self.parts]
        return result


class WebSEALLogParser:
    """Parser for IBM WebSEAL pdweb.debug logs"""
    
    # Regex patterns
    TIMESTAMP_PATTERN = re.compile(r'^(\d{4}-\d{2}-\d{2}-\d{2}:\d{2}:\d{2}\.\d{3}\+\d{2}:\d{2})')
    THREAD_FD_PATTERN = re.compile(r'^Thread (\d+); fd (\d+); local ([^;]+); remote (.+)$')
    HTTP_REQUEST_PATTERN = re.compile(r'^(GET|POST|PUT|DELETE|PATCH|HEAD|OPTIONS) (.+) HTTP/(\d\.\d)$')
    HTTP_RESPONSE_PATTERN = re.compile(r'^HTTP/(\d\.\d) (\d+)\s*(.*)$')
    PROCESSING_TIME_PATTERN = re.compile(r'Processing time of the junction request: (\d+) usec')
    COOKIE_PATTERN = re.compile(r'Cookie:\s*(.+)$', re.IGNORECASE)
    SET_COOKIE_PATTERN = re.compile(r'Set-Cookie:\s*(.+)$', re.IGNORECASE)
    
    def __init__(self):
        self.requests: List[HTTPRequest] = []
        self.active_threads: Dict[int, List[RequestPart]] = defaultdict(list)
        self.current_part: Optional[RequestPart] = None
        self.in_headers = False
        self.header_lines: List[str] = []
        
    def parse_file(self, filepath: str) -> List[HTTPRequest]:
        """Parse the entire log file"""
        print(f"Парсинг файла: {filepath}")
        
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            line_num = 0
            for line in f:
                line_num += 1
                if line_num % 10000 == 0:
                    print(f"  Обработано строк: {line_num}")
                
                self._process_line(line.rstrip('\n\r'))
        
        # Finalize any remaining parts
        self._finalize_all_threads()
        
        print(f"Парсинг завершен. Найдено запросов: {len(self.requests)}")
        return self.requests
    
    def _process_line(self, line: str):
        """Process a single log line"""
        # Check for separator (start of new part) - it's in the timestamp line
        if '----------------- Browser' in line or '----------------- PD' in line:
            # Extract timestamp and separator info
            timestamp = self._extract_timestamp_from_line(line)
            
            # Determine separator type
            if 'Browser ===> PD' in line:
                part_type = "browser_to_webseal"
            elif 'PD ===> BackEnd' in line:
                part_type = "webseal_to_backend"
            elif 'PD <=== BackEnd' in line:
                part_type = "backend_to_webseal"
            elif 'Browser <=== PD' in line:
                part_type = "webseal_to_browser"
            else:
                return
            
            self._finalize_current_part()
            
            self.current_part = RequestPart(
                type=part_type,
                timestamp=timestamp or "",
                thread_id=0,
                fd=0,
                local_addr="",
                remote_addr=""
            )
            self.in_headers = True
            self.header_lines = []
            return
        
        if not self.current_part:
            return
        
        # Extract timestamp if at start of line
        ts_match = self.TIMESTAMP_PATTERN.match(line)
        if ts_match and not self.current_part.timestamp:
            self.current_part.timestamp = ts_match.group(1)
            # Check for processing time in same line
            proc_match = self.PROCESSING_TIME_PATTERN.search(line)
            if proc_match:
                self.current_part.processing_time_usec = int(proc_match.group(1))
            return
        
        # Thread and FD info
        thread_match = self.THREAD_FD_PATTERN.match(line)
        if thread_match:
            self.current_part.thread_id = int(thread_match.group(1))
            self.current_part.fd = int(thread_match.group(2))
            self.current_part.local_addr = thread_match.group(3)
            self.current_part.remote_addr = thread_match.group(4)
            return
        
        # HTTP request line
        req_match = self.HTTP_REQUEST_PATTERN.match(line)
        if req_match:
            self.current_part.http_method = req_match.group(1)
            self.current_part.url = req_match.group(2)
            self.current_part.http_version = req_match.group(3)
            self.header_lines.append(line)
            return
        
        # HTTP response line
        resp_match = self.HTTP_RESPONSE_PATTERN.match(line)
        if resp_match:
            self.current_part.http_version = resp_match.group(1)
            self.current_part.status_code = int(resp_match.group(2))
            self.current_part.status_text = resp_match.group(3).strip()
            self.header_lines.append(line)
            return
        
        # End of headers (empty line or separator)
        if line.strip() == '' or line.startswith('---'):
            if self.in_headers and self.header_lines:
                self._parse_headers()
                self.in_headers = False
            return
        
        # Header line
        if self.in_headers and ':' in line:
            self.header_lines.append(line)
    
    def _extract_timestamp_from_line(self, line: str) -> Optional[str]:
        """Extract timestamp from a line"""
        match = self.TIMESTAMP_PATTERN.search(line)
        return match.group(1) if match else None
    
    def _parse_headers(self):
        """Parse collected header lines"""
        if not self.current_part:
            return
        
        self.current_part.raw_headers = '\n'.join(self.header_lines)
        
        for line in self.header_lines:
            # Skip request/response line
            if self.HTTP_REQUEST_PATTERN.match(line) or self.HTTP_RESPONSE_PATTERN.match(line):
                continue
            
            # Parse header
            if ':' in line:
                key, value = line.split(':', 1)
                key = key.strip()
                value = value.strip()
                
                # Handle cookies specially
                if key.lower() == 'cookie':
                    self._parse_cookies(value)
                elif key.lower() == 'set-cookie':
                    self._parse_set_cookie(value)
                else:
                    self.current_part.headers[key] = value
                    
                    # Extract content-length
                    if key.lower() == 'content-length':
                        try:
                            self.current_part.body_size = int(value)
                        except ValueError:
                            pass
    
    def _parse_cookies(self, cookie_string: str):
        """Parse Cookie header"""
        if not self.current_part:
            return
        
        # Split by semicolon
        for cookie in cookie_string.split(';'):
            cookie = cookie.strip()
            if '=' in cookie:
                name, value = cookie.split('=', 1)
                self.current_part.cookies[name.strip()] = value.strip()
    
    def _parse_set_cookie(self, cookie_string: str):
        """Parse Set-Cookie header"""
        if not self.current_part:
            return
        
        # Extract cookie name and value (before first semicolon)
        parts = cookie_string.split(';')
        if parts and '=' in parts[0]:
            name, value = parts[0].split('=', 1)
            self.current_part.cookies[name.strip()] = value.strip()
    
    def _finalize_current_part(self):
        """Finalize the current part and add to active thread"""
        if not self.current_part or self.current_part.thread_id == 0:
            return
        
        thread_id = self.current_part.thread_id
        part_type = self.current_part.type
        
        # КЛЮЧЕВАЯ ЛОГИКА: Если thread начинает новый запрос (Browser→WebSEAL),
        # то предыдущий запрос на этом thread завершается
        if part_type == "browser_to_webseal" and self.active_threads[thread_id]:
            # Завершаем предыдущий запрос
            self._try_complete_request(thread_id)
        
        # Добавляем текущую часть
        self.active_threads[thread_id].append(self.current_part)
        
        # Проверяем, можно ли завершить запрос
        # Запрос завершается, когда мы видим WebSEAL→Browser
        if part_type == "webseal_to_browser":
            self._try_complete_request(thread_id)
        
        self.current_part = None
        self.header_lines = []
    
    def _try_complete_request(self, thread_id: int):
        """Try to complete a request for the given thread"""
        parts = self.active_threads[thread_id]
        
        if not parts:
            return
        
        # Detect request patterns
        request = self._detect_request_pattern(parts)
        
        if request:
            self.requests.append(request)
        
        # Очищаем части (запрос завершен или не может быть завершен)
        self.active_threads[thread_id] = []
    
    def _detect_request_pattern(self, parts: List[RequestPart]) -> Optional[HTTPRequest]:
        """Detect and construct complete request from parts"""
        if not parts:
            return None
        
        # Pattern detection
        part_types = [p.type for p in parts]
        
        # 4-part flow: browser->webseal->backend->webseal->browser
        if len(parts) >= 4:
            if (part_types[0] == "browser_to_webseal" and
                part_types[1] == "webseal_to_backend" and
                part_types[2] == "backend_to_webseal" and
                part_types[3] == "webseal_to_browser"):
                return self._create_request(parts[:4], "full_proxy_4part")
        
        # 2-part flow: browser->webseal->browser (cached or static)
        if len(parts) >= 2:
            if (part_types[0] == "browser_to_webseal" and
                part_types[1] == "webseal_to_browser"):
                return self._create_request(parts[:2], "simple_2part")
        
        # 2-part backend flow: webseal->backend->webseal
        if len(parts) >= 2:
            if (part_types[0] == "webseal_to_backend" and
                part_types[1] == "backend_to_webseal"):
                return self._create_request(parts[:2], "backend_only")
        
        # Partial flows (missing response)
        if len(parts) >= 3:
            if (part_types[0] == "browser_to_webseal" and
                part_types[1] == "webseal_to_backend" and
                part_types[2] == "backend_to_webseal"):
                return self._create_request(parts[:3], "partial_no_browser_response")
        
        if len(parts) >= 2:
            if (part_types[0] == "browser_to_webseal" and
                part_types[1] == "webseal_to_backend"):
                return self._create_request(parts[:2], "partial_no_backend_response")
        
        # Single part (incomplete)
        if len(parts) == 1:
            return self._create_request(parts, "incomplete_single_part")
        
        return None
    
    def _create_request(self, parts: List[RequestPart], flow_type: str) -> HTTPRequest:
        """Create HTTPRequest from parts"""
        first_part = parts[0]
        last_part = parts[-1]
        
        # Generate unique request ID
        request_id = self._generate_request_id(first_part)
        
        # Extract source IP
        source_ip = None
        for part in parts:
            if part.type == "browser_to_webseal":
                source_ip = part.remote_addr.split(':')[0] if ':' in part.remote_addr else part.remote_addr
                break
        
        # Extract HTTP method and URL
        http_method = None
        url = None
        for part in parts:
            if part.http_method:
                http_method = part.http_method
                url = part.url
                break
        
        # Extract response code
        response_code = None
        for part in reversed(parts):
            if part.status_code:
                response_code = part.status_code
                break
        
        # Calculate duration
        total_duration_ms = self._calculate_duration(first_part.timestamp, last_part.timestamp)
        
        return HTTPRequest(
            request_id=request_id,
            start_time=first_part.timestamp,
            end_time=last_part.timestamp,
            thread_id=first_part.thread_id,
            source_ip=source_ip,
            http_method=http_method,
            url=url,
            response_code=response_code,
            flow_type=flow_type,
            total_duration_ms=total_duration_ms,
            parts=parts
        )
    
    def _generate_request_id(self, part: RequestPart) -> str:
        """Generate unique request ID"""
        data = f"{part.timestamp}_{part.thread_id}_{part.fd}_{part.remote_addr}"
        return hashlib.md5(data.encode()).hexdigest()[:16]
    
    def _calculate_duration(self, start_time: str, end_time: str) -> Optional[float]:
        """Calculate duration in milliseconds"""
        try:
            # Parse timestamps: 2026-01-01-11:56:33.845+02:00
            fmt = "%Y-%m-%d-%H:%M:%S.%f"
            
            # Remove timezone for parsing
            start_clean = start_time.rsplit('+', 1)[0] if '+' in start_time else start_time.rsplit('-', 1)[0]
            end_clean = end_time.rsplit('+', 1)[0] if '+' in end_time else end_time.rsplit('-', 1)[0]
            
            start_dt = datetime.strptime(start_clean, fmt)
            end_dt = datetime.strptime(end_clean, fmt)
            
            delta = end_dt - start_dt
            return delta.total_seconds() * 1000
        except Exception:
            return None
    
    def _finalize_all_threads(self):
        """Finalize all remaining active threads"""
        for thread_id in list(self.active_threads.keys()):
            parts = self.active_threads[thread_id]
            if parts:
                # Try to create partial request
                request = self._detect_request_pattern(parts)
                if request:
                    self.requests.append(request)
    
    def save_to_json(self, output_file: str):
        """Save parsed requests to JSON file"""
        print(f"Сохранение в JSON: {output_file}")
        
        data = {
            "total_requests": len(self.requests),
            "parsed_at": datetime.now().isoformat(),
            "requests": [req.to_dict() for req in self.requests]
        }
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        print(f"Сохранено запросов: {len(self.requests)}")
        
        # Print statistics
        self._print_statistics()
    
    def _print_statistics(self):
        """Print parsing statistics"""
        flow_types = defaultdict(int)
        status_codes = defaultdict(int)
        
        for req in self.requests:
            flow_types[req.flow_type] += 1
            if req.response_code:
                status_codes[req.response_code] += 1
        
        print("\n=== Статистика ===")
        print(f"Всего запросов: {len(self.requests)}")
        print("\nТипы потоков:")
        for flow_type, count in sorted(flow_types.items()):
            print(f"  {flow_type}: {count}")
        
        print("\nКоды ответов:")
        for code, count in sorted(status_codes.items()):
            print(f"  {code}: {count}")


def main():
    """Main entry point"""
    if len(sys.argv) < 2:
        print("Использование: python webseal_parser.py <input_log_file> [output_json_file]")
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else "webseal_parsed.json"
    
    parser = WebSEALLogParser()
    parser.parse_file(input_file)
    parser.save_to_json(output_file)
    
    print(f"\n✅ Парсинг завершен успешно!")
    print(f"📄 Результат сохранен в: {output_file}")


if __name__ == "__main__":
    main()

# Made with Bob
