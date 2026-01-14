assessment: OTP Authentication System 
--------------------------------------

1.OVERVIEW
   Web application implementing OTP-based login. 
   It includes a backend API and a frontend interface.

2.TECH STACK DECISIONS
   * Backend: Python 3 (Standard Library only).
     Reason: I used the 'http.server' module.
   * Frontend: HTML, CSS, Vanilla JavaScript (Fetch API).
   * Storage: In memory dictionaries (non persistent) as per the challenge scope.

3.ARCHITECTURE
   * The backend runs a custom HTTP server on Port 5000.
   * It handles CORS (Cross Origin Resource Sharing) manually to allow 
     local frontend files to communicate with the API.
   * Endpoints:
     * POST /auth/request-otp : Generates 4-digit code.
     * POST /auth/verify-otp  : Validates code & manages blocking logic.
     * GET  /auth/me          : Validates session token.

4.ASSUMPTIONS & LOGIC
   * OTP Expiry: 5 minutes.
   * Rate Limiting: "3 Strikes" rule. After 3 failed attempts, the user is 
     blocked for 10 minutes.
   * Token: A simple mock string token is generated upon success.
   * User Data: Users are created automatically upon the first OTP request.

5.HOW TO RUN LOCALLY
   Step 1: Open a terminal in the project folder.
   Step 2: Run the backend server:
           python CysecK_Bend.py (make sure CysecK_Bend.py is live or not)
   Step 3: Open 'login.html' in any modern web browser.
   Step 4: Check the terminal window to see the generated OTP codes.