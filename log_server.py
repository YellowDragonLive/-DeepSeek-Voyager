import json
import sys
from http.server import HTTPServer, BaseHTTPRequestHandler

class LogHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        # 抑制默认的 GET/POST 请求行日志，保持终端洁净，仅打印自定义 log
        return

    def do_OPTIONS(self):
        # 完美支持跨域请求 (CORS)，允许来自任何域的 content script 请求
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()

    def do_POST(self):
        content_length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(content_length)
        
        try:
            log_data = json.loads(post_data.decode('utf-8'))
            level = log_data.get('level', 'INFO')
            message = log_data.get('message', '')
            details = log_data.get('details', '')
            timestamp = log_data.get('timestamp', '')
            
            # 使用高亮色标识日志级别
            color_start = ""
            color_end = "\033[0m"
            if level == "ERROR":
                color_start = "\033[1;31m"  # 红色
            elif level == "WARN":
                color_start = "\033[1;33m"   # 黄色
            elif level == "SUCCESS":
                color_start = "\033[1;32m"  # 绿色
            else:
                color_start = "\033[1;36m"  # 青色
                
            time_str = timestamp.split('T')[-1].replace('Z', '') if timestamp else ''
            print(f"{color_start}[{level}] [{time_str}] {message}{color_end}")
            
            if details:
                if isinstance(details, dict) or isinstance(details, list):
                    print(f"Details:\n{json.dumps(details, indent=2, ensure_ascii=False)}")
                else:
                    print(f"Details: {details}")
                print("-" * 60)
        except Exception as e:
            print(f"\033[1;31m[ERROR] Failed to parse log: {e}. Raw: {post_data}\033[0m")
            
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps({"status": "ok"}).encode('utf-8'))

def run(port=9000):
    server_address = ('', port)
    httpd = HTTPServer(server_address, LogHandler)
    print(f"\033[1;32m🚀 DeepSeek Voyager Chrome Ext Log Server running on port {port}...\033[0m")
    print(f"Waiting for online logs from chat.deepseek.com...")
    print("=" * 60)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n\033[1;33mShutting down log server...\033[0m")
        httpd.server_close()

if __name__ == '__main__':
    run()
