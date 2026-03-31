# Secure Authentication System with Multi-Attack Detection and Prevention

## Abstract
In the modern digital era, user authentication systems are highly vulnerable to cyber attacks. Hackers continuously attempt to gain unauthorized access using techniques such as brute force attacks, credential stuffing, and automated bot attacks.

Ethical hacking plays a crucial role in identifying such vulnerabilities and building secure systems. This project is developed as an ethical hacking-based solution that not only detects attacks but also prevents them using multiple layers of security. The system ensures that only legitimate users can access the application while continuously monitoring suspicious activities.

This project focuses on developing a secure authentication system that detects and prevents multiple types of cyber attacks such as brute force, credential stuffing, and bot-based login attempts. The system is designed using the **Python Flask framework** and implements various ethical hacking concepts to ensure data security and user protection.

---

## Objectives
- Design a secure authentication system  
- Detect and prevent brute force attacks  
- Simulate real-world cyber attack scenarios  
- Provide a user-specific security dashboard  

---

## Modules of the System

1. **Registration Module**  
   - Allows users to create an account  
   - Stores data securely in the database  

2. **Login Module**  
   - Validates user credentials  
   - Implements CAPTCHA verification  

3. **CAPTCHA Module**  
   - Prevents automated bot attacks  

4. **Attack Detection Module**  
   - Tracks login attempts  
   - Detects brute force and suspicious behavior  

5. **Logging Module**  
   - Stores failed login attempts  
   - Records timestamps of attacks  

6. **Dashboard Module**  
   - Displays user profile  
   - Shows security status and logs  

---

## Data Flow (Security Flow)
1. User enters login details  
2. CAPTCHA is verified  
3. Credentials checked in database  
4. If invalid → attempt count increases  
5. Log entry created  
6. If valid → session created  
7. Dashboard displays user data  

---

## Attack Simulations

The system simulates the following attacks:  
- **Brute Force Attack:** Multiple incorrect password attempts  
- **Credential Stuffing:** Trying reused credentials  
- **Dictionary Attack:** Using common passwords  
- **Bot Attack:** Automated login attempts  

**Result:**  
- Attempts blocked  
- Account locked  
- Logs generated  

---

## Repository Structure
