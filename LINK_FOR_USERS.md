# 📱 Links for Users - Canada Rainfall Forecasting App

## 🎯 Which Link to Share?

Your Flask app runs on **port 5000** and the mobile app is served at `/mobile_app.html`

---

## 📌 For Class Presentation (On Your Computer Network)

### **Local Network Link** 
```
http://<YOUR_COMPUTER_IP>:5000/mobile_app.html
```

**How to find YOUR_COMPUTER_IP:**

1. **Windows Command Prompt:**
   ```cmd
   ipconfig
   ```
   Look for "IPv4 Address" under your network adapter (usually like `192.168.x.x`)

2. **Example:**
   - If your IP is `192.168.1.100`, share this link:
   ```
   http://192.168.1.100:5000/mobile_app.html
   ```

**Who can access:**
- ✅ Anyone on the **same WiFi network**
- ✅ Any device in the class (phones, tablets, laptops)
- ✅ No internet required (works offline if deployed locally)

---

## 🖥️ For Local Testing (On Your Own Computer)

```
http://localhost:5000/mobile_app.html
```
or
```
http://127.0.0.1:5000/mobile_app.html
```

**Who can access:**
- ✅ Only on your computer
- ⚠️ Doesn't work on other devices

---

## 🌐 For Public Access (After Deployment)

### **If you deploy to cloud (Heroku, AWS, Azure, etc.):**
```
https://your-app-name.herokuapp.com/mobile_app.html
```
or
```
https://your-domain.com/mobile_app.html
```

**You'll need to:**
1. Deploy the Flask app to a hosting service
2. Get a domain name or use their provided URL
3. Share that URL with anyone

---

## 📋 Complete List of All Links Available

| Purpose | Link | Access From |
|---------|------|-------------|
| **Class Presentation** | `http://YOUR_IP:5000/mobile_app.html` | Same WiFi network |
| **Your Computer** | `http://localhost:5000/mobile_app.html` | Only your PC |
| **Your Computer (IP)** | `http://127.0.0.1:5000/mobile_app.html` | Only your PC |
| **Public (After Deploy)** | `https://yourdomain.com/mobile_app.html` | Anyone worldwide |

---

## 🚀 Step-by-Step: How to Get Your IP for Class

### **Windows:**
1. Open Command Prompt (`Win + R`, type `cmd`)
2. Type: `ipconfig`
3. Find **"IPv4 Address"** (format: `192.168.x.x` or `10.x.x.x`)
4. Share that IP with the class

**Example Output:**
```
Ethernet adapter Ethernet:

   IPv4 Address. . . . . . . . . . : 192.168.1.100
   Subnet Mask . . . . . . . . . . : 255.255.255.0
   Default Gateway . . . . . . . . : 192.168.1.1
```
→ **Share this link:** `http://192.168.1.100:5000/mobile_app.html`

---

## 📱 QR Code for Sharing (Optional)

You can generate a QR code from your link using any QR generator:
- Google Charts: `https://chart.googleapis.com/chart?chs=300x300&chld=L|0&cht=qr&chl=YOUR_LINK_HERE`
- Replace `YOUR_LINK_HERE` with your actual link

**Example:**
```
https://chart.googleapis.com/chart?chs=300x300&chld=L|0&cht=qr&chl=http%3A%2F%2F192.168.1.100%3A5000%2Fmobile_app.html
```

---

## ✅ Testing Before Class

**Step 1: Start Your Flask Server**
```cmd
python app.py
```
You should see:
```
========================================================================
  AI-DRIVEN MONSOON FORECASTING API
     ADVANCED WEATHER SIMULATION ENGINE
========================================================================
 Starting Flask server...
 API: http://localhost:5000
 Dashboard: http://localhost:5000
======================================================================
```

**Step 2: Find Your IP**
```cmd
ipconfig
```

**Step 3: Test on Different Devices**
- On your laptop: `http://localhost:5000/mobile_app.html` ✅
- On another phone/tablet (same WiFi): `http://YOUR_IP:5000/mobile_app.html` ✅

**Step 4: Verify It Works**
- Select location (Canada city)
- Choose forecast days
- Click "Get Forecast" button
- See results on screen ✅

---

## 🎤 What to Tell Your Class

**Copy and Paste This:**

"Open your browser and go to this link:"

```
http://192.168.1.100:5000/mobile_app.html
```

(Replace `192.168.1.100` with your actual IP)

---

## 📲 What Users Will Experience

1. **Browser opens app**
   - No installation needed initially
   - Works on any browser

2. **Installation Banner Appears** (on mobile)
   - "📱 Install app for offline access..."
   - Tap "Install" if they want
   - App gets installed to home screen

3. **Use the App**
   - Select Canada location
   - Choose forecast days
   - Get AI-powered rainfall forecast
   - View crop recommendations
   - Share reports

---

## 🔧 Troubleshooting

### **Can't connect?**

1. **Is Flask running?**
   ```
   Python should be running app.py
   Check for "Starting Flask server..." message
   ```

2. **Are you on same WiFi?**
   ```
   Both devices must be on SAME network
   Can't connect from mobile data
   ```

3. **Firewall blocking?**
   ```
   Windows Defender might block port 5000
   Allow Flask through firewall:
   - Settings → Firewall → Allow an app through firewall
   - Find Python, enable it
   ```

4. **Wrong IP?**
   ```
   Run "ipconfig" again to get correct IPv4 address
   Don't use "IPv6 Address"
   ```

5. **Port 5000 already in use?**
   ```
   Find what's using port 5000:
   netstat -ano | findstr :5000
   
   Or change port in app.py:
   app.run(debug=True, host='0.0.0.0', port=8000)
   Then use: http://YOUR_IP:8000/mobile_app.html
   ```

---

## 📊 Summary

| Scenario | Link | Steps |
|----------|------|-------|
| **Class Demo (Recommended)** | `http://YOUR_IP:5000/mobile_app.html` | 1. Run `python app.py` <br> 2. Get IP from `ipconfig` <br> 3. Share link with class |
| **Your Computer Only** | `http://localhost:5000/mobile_app.html` | 1. Run `python app.py` <br> 2. Open in browser |
| **Future Deployment** | `https://yourdomain.com/mobile_app.html` | Deploy to cloud service |

---

**Status:** ✅ **READY FOR CLASS PRESENTATION**

Choose the **local network link** above and you're all set! 🎉
