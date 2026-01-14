from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import random
import time

# STORAGE(In-Memory) 
otp_store = {}
sessions = {}

#CONFIG
BLOCK_DURATION = 600  # 10 minutes= 600 seconds
MAX_RETRIES = 3
OTP_EXPIRY = 300      # 5 minutes= 300 sec
PORT = 5000

class SimpleAuthHandler(BaseHTTPRequestHandler):

    # 1.HELPER: Send Standard Headers + CORS
    def _send_response(self, data, status=200):
        self.send_response(status)
        self.send_header('Content-type', 'application/json')
        # CORS Headers (Critical for local HTML files to talk to this server)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, Authorization')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode('utf-8'))

    # 2.HANDLE OPTIONS (Browser "Pre-flight" check)
    def do_OPTIONS(self):
        self.send_response(200, "ok")
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, Authorization')
        self.end_headers()

    # 3.HANDLE GET REQUESTS (Only for/auth/me)
    def do_GET(self):
        if self.path == '/auth/me':
            token = self.headers.get('Authorization')
            if token in sessions:
                self._send_response({"user": sessions[token], "status": "authenticated"}, 200)
            else:
                self._send_response({"error": "Unauthorized"}, 401)
        else:
            self._send_response({"error": "Not Found"}, 404)

    # 4.HANDLE POST REQUESTS (Login & Verify)
    def do_POST(self):
        # Read the body of the request
        content_length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(content_length)
        
        try:
            data = json.loads(post_data)
        except:
            self._send_response({"error": "Invalid JSON"}, 400)
            return

        # ROUTE:Request OTP
        if self.path == '/auth/request-otp':
            identifier = data.get('identifier')
            if not identifier:
                self._send_response({"error": "Identifier required"}, 400)
                return

            # Init user
            if identifier not in otp_store:
                otp_store[identifier] = {"attempts": 0, "blocked_until": 0}
            
            user = otp_store[identifier]

            # Check Block
            if user["blocked_until"] > time.time():
                wait = int(user["blocked_until"] - time.time())
                self._send_response({"error": f"Blocked. Wait {wait}s"}, 403)
                return

            # Generate OTP
            otp = str(random.randint(1000, 9999))
            user["otp"] = otp
            user["expiry"] = time.time() + OTP_EXPIRY
            
            # MOCK SENDING
            print(f"\n[SERVER] >>> OTP for {identifier}: {otp} <<<\n")
            self._send_response({"message": "OTP sent"}, 200)

        # ROUTE:Verify OTP
        elif self.path == '/auth/verify-otp':
            identifier = data.get('identifier')
            otp_input = data.get('otp')

            if identifier not in otp_store:
                self._send_response({"error": "User unknown"}, 404)
                return

            user = otp_store[identifier]

            # Blocked users checking
            if user["blocked_until"] > time.time():
                self._send_response({"error": "Account blocked"}, 403)
                return

            # OTP checking
            if user["otp"] == otp_input:
                if time.time() > user["expiry"]:
                    self._send_response({"error": "OTP Expired"}, 400)
                    return
                
                # Success
                user["attempts"] = 0
                token = f"token_{int(time.time())}_{random.randint(100,999)}"
                sessions[token] = identifier
                self._send_response({"message": "Login Success", "token": token}, 200)
            else:
                # Fail
                user["attempts"] += 1
                if user["attempts"] >= MAX_RETRIES:
                    user["blocked_until"] = time.time() + BLOCK_DURATION
                    self._send_response({"error": "Max retries reached. Blocked 10 mins."}, 403)
                else:
                    self._send_response({"error": "Invalid OTP"}, 401)

        else:
            self._send_response({"error": "Not Found"}, 404)

def run(server_class=HTTPServer, handler_class=SimpleAuthHandler, port=5000):
    server_address = ('', port)
    httpd = server_class(server_address, handler_class)
    print(f"Starting pure Python server on port {port}...")
    print("Ready for 'hand-crafted' authentication!")
    httpd.serve_forever()

if __name__ == "__main__":
    run()