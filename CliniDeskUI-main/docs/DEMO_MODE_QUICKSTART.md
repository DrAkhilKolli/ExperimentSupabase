# 🚀 Quick Start Guide - Demo Mode

## Enable Demo Mode in 3 Steps

### 1️⃣ Copy Demo Environment Template
```bash
cp .env.local.demo .env.local
```

### 2️⃣ Start Development Server
```bash
npm run dev
```

### 3️⃣ Open Browser
```bash
http://localhost:5173
```

✅ **You're now in demo mode!** Auto-logged in as a Doctor.

---

## 🎭 Try These Features

### Switch Roles
Click the **Role Switcher** card at the top:
- 👨‍💼 Administrator (full access)
- 👨‍⚕️ Doctor (patient care)
- 👩‍⚕️ Nurse (limited access)
- 👨‍💻 Receptionist (billing, scheduling)

### Direct Navigation
Open these URLs in your browser:

**Tab Navigation:**
```
http://localhost:5173/tab/dashboard
http://localhost:5173/tab/patients
http://localhost:5173/tab/calendar
http://localhost:5173/tab/billing
http://localhost:5173/tab/workflows
```

**Patient Navigation:**
```
http://localhost:5173/patient/P12345
http://localhost:5173/patient/john-doe
```

---

## 🔄 Switch to Production Mode

### 1️⃣ Edit `.env.local`
```bash
# Change this:
VITE_DEMO_MODE=true

# To this:
VITE_DEMO_MODE=false

# And configure Keycloak:
VITE_KEYCLOAK_URL=https://devsecure.docsteth.com/
VITE_KEYCLOAK_REALM=DocSteth
VITE_KEYCLOAK_CLIENT_ID=CD
```

### 2️⃣ Restart Dev Server
```bash
npm run dev
```

### 3️⃣ Login with Keycloak
Now you'll see the login page and need Keycloak credentials.

---

## 📚 Full Documentation

- **Demo Mode Guide**: [docs/DEMO_MODE.md](DEMO_MODE.md)
- **Backend Integration**: [docs/BACKEND_INTEGRATION.md](BACKEND_INTEGRATION.md)
- **Security Practices**: [docs/SECURITY_PRACTICES.md](SECURITY_PRACTICES.md)

---

## 🐛 Troubleshooting

### Demo Mode Not Working?

**Solution 1: Check environment file**
```bash
cat .env.local | grep DEMO_MODE
# Should show: VITE_DEMO_MODE=true
```

**Solution 2: Restart server**
```bash
# Stop with Ctrl+C, then:
npm run dev
```

**Solution 3: Clear cache**
```bash
rm -rf node_modules/.vite
npm run dev
```

### Role Switcher Not Showing?

Make sure:
1. ✅ `VITE_DEMO_MODE=true` in `.env.local`
2. ✅ Development server restarted
3. ✅ Browser cache cleared (Cmd+Shift+R)

---

## 💡 Pro Tips

### Bookmark These URLs
```
http://localhost:5173/tab/patients     # Quick patient access
http://localhost:5173/tab/dashboard    # Dashboard view
```

### Test Workflow
1. **Start as Receptionist** → Schedule appointment
2. **Switch to Doctor** → View patient, add notes
3. **Switch to Admin** → Review all activities

### Development Workflow
1. Enable demo mode
2. Build your component
3. Test with different roles
4. Switch to production mode to test with real backend
5. Deploy with `VITE_DEMO_MODE=false`

---

## ✅ Quick Checklist

Before Development:
- [ ] `.env.local` exists with `VITE_DEMO_MODE=true`
- [ ] `npm run dev` is running
- [ ] Can access `http://localhost:5173`
- [ ] See role switcher at top of page

Before Production Deploy:
- [ ] `VITE_DEMO_MODE=false` in production `.env`
- [ ] Keycloak configuration set
- [ ] `npm run build` completes successfully
- [ ] No `.env.local` committed to git

---

**Need Help?** Check the [full documentation](DEMO_MODE.md) or contact the dev team.
