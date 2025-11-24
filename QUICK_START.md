# Quick Start Guide

## 🚀 Get Started in 3 Steps

### 1. Start Backend
```powershell
cd backend
.\env\Scripts\activate
flask --app app run
```
✅ Backend running on http://localhost:5000

### 2. Start Frontend (New Terminal)
```powershell
cd frontend
npm install  # First time only
npm run dev
```
✅ Frontend running on http://localhost:5173

### 3. Run Demo

**Option A: Easy way (PowerShell script)**
```powershell
cd scripts
.\run_demo.ps1
```

**Option B: Manual way**
```powershell
cd backend
.\env\Scripts\activate
cd ..\scripts
python demo.py
```

✅ Creates test company, employees, and issues automatically

---

## 📋 Manual Testing Flow

```
1. Register Owner
   └─> Creates company + service groups
   └─> Get Company Code (save it!)

2. Register Employee
   └─> Enter Company Code
   └─> Select Service Group
   └─> Create account

3. Login
   └─> Owner: Sees all issues
   └─> Employee: Sees only their group's issues

4. Submit Customer Issue
   └─> Customer enters issue
   └─> System classifies automatically
   └─> Assigned to service group

5. Resolve Issue
   └─> Employee resolves
   └─> Customer gets email notification
```

---

## 🎯 Test It Now!

1. **Open**: http://localhost:5173
2. **Click**: "Register as Owner"
3. **Create**: Company with 3 service groups
4. **Save**: The Company Code shown
5. **Register**: An employee using that code
6. **Submit**: A test issue from customer portal
7. **View**: Issues in employee dashboard
8. **Resolve**: An issue and see the notification

---

## 💡 Pro Tips

- **Company Code**: Case-insensitive (works with uppercase/lowercase)
- **Ollama Down?**: System uses keyword fallback automatically
- **No Training Data?**: System uses Ollama or keyword matching
- **200+ Issues?**: ML model trains automatically!

---

## 🐛 Common Issues

| Problem | Solution |
|---------|----------|
| Port 5000 in use | Change port in `app.py` or kill process |
| Ollama CUDA error | System uses fallback, no action needed |
| Company code not found | Check you saved it correctly |
| Frontend can't connect | Check backend is running |

---

**Ready? Open http://localhost:5173 and start testing!** 🎉

