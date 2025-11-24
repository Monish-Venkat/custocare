# Customer Care Service Command Center - Demo Guide

This guide will walk you through testing the complete system.

## Prerequisites

1. **Backend running**: Flask server on `http://localhost:5000`
2. **Frontend running**: React dev server (usually on `http://localhost:5173`)
3. **Ollama** (optional): If you want LLM classification, but the system will use keyword fallback if Ollama is unavailable

## Quick Demo Steps

### Option 1: Automated Demo Script

1. **Start the backend server**:
   ```powershell
   cd backend
   .\env\Scripts\activate
   flask --app app run
   ```

2. **In a new terminal, run the demo script**:
   ```powershell
   cd scripts
   python demo.py
   ```

   This will automatically:
   - Create a company with an owner
   - Register an employee
   - Submit test customer issues
   - Show classification results
   - Demonstrate issue resolution

### Option 2: Manual Testing via Frontend

#### Step 1: Create a Company (Owner Registration)

1. Open `http://localhost:5173` in your browser
2. Click "Register as Owner"
3. Fill in:
   - Company Name: `TechCorp Solutions`
   - Owner Name: `John Doe`
   - Email: `owner@techcorp.com`
   - Password: `owner123`
   - Service Groups:
     - `Technical Support` (Hardware and software issues)
     - `Billing` (Payment and subscription issues)
     - `Account Management` (Account settings and access)
4. Click "Register"
5. **Save the Company Code** that's displayed (e.g., `1bf949a0`)

#### Step 2: Register an Employee

1. Click "Register as Employee"
2. Enter:
   - Company Code: (the code from Step 1)
   - Service Group: Select "Technical Support"
   - Name: `Jane Smith`
   - Email: `jane@techcorp.com`
   - Password: `employee123`
3. Click "Register"

#### Step 3: Login as Owner

1. Click "Login"
2. Enter:
   - Email: `owner@techcorp.com`
   - Password: `owner123`
3. You'll see the dashboard with all issues across all service groups

#### Step 4: Login as Employee

1. Logout and login again with:
   - Email: `jane@techcorp.com`
   - Password: `employee123`
2. You'll see only issues assigned to "Technical Support"

#### Step 5: Submit Customer Issues

1. Go to the Customer Portal (or click "Submit Issue" from landing page)
2. Enter:
   - Company Code: (your company code)
   - Your Name: `Alice Johnson`
   - Email: `alice@example.com`
   - Issue: `My laptop won't turn on. The screen is black.`
3. Click "Submit Issue"
4. The system will classify it automatically and assign to the appropriate service group

#### Step 6: Resolve an Issue

1. In the employee dashboard, you'll see the submitted issues
2. Click on an issue to view details
3. Click "Resolve Issue"
4. Enter resolution notes: `Issue resolved. Battery was disconnected. Fixed and tested.`
5. Click "Resolve"
6. The customer will receive an email notification

## Test Scenarios

### Scenario 1: Technical Issue
**Message**: "My computer keeps crashing when I open Photoshop"
**Expected Classification**: Technical Support

### Scenario 2: Billing Issue
**Message**: "I was charged $99 but I only subscribed for $49. Please refund the difference"
**Expected Classification**: Billing

### Scenario 3: Account Issue
**Message**: "I can't log into my account. It says my password is wrong"
**Expected Classification**: Account Management

## Testing Classification Sources

The system uses different classification methods:

1. **Ollama (LLM)**: If Ollama is running and working
   - Source: `ollama`
   - Higher confidence scores

2. **Keyword Fallback**: If Ollama fails (CUDA errors, not running, etc.)
   - Source: `fallback-keywords` or `fallback-default`
   - Lower confidence scores
   - Still functional!

3. **ML Model**: After collecting 200+ training samples
   - Source: `ml-model`
   - Trained on your actual data

## API Testing with curl

You can also test directly via API:

### Register Owner
```bash
curl -X POST http://localhost:5000/api/auth/register-owner \
  -H "Content-Type: application/json" \
  -d '{
    "companyName": "Test Corp",
    "ownerName": "Test Owner",
    "email": "owner@test.com",
    "password": "test123",
    "serviceGroups": [
      {"name": "Support", "description": "Customer support"}
    ]
  }'
```

### Classify Issue
```bash
curl -X POST http://localhost:5000/api/issues/classify \
  -H "Content-Type: application/json" \
  -d '{
    "companyCode": "YOUR_CODE",
    "customerName": "Test Customer",
    "customerContact": "customer@test.com",
    "message": "I need help with my account",
    "channel": "web"
  }'
```

## Troubleshooting

### "Cannot connect to Ollama"
- The system will automatically use keyword fallback
- Issues will still be classified, just with lower confidence
- Check Ollama is running: `ollama list`

### "Company code not found"
- Make sure you're using the exact code (case-insensitive now)
- Check the code was saved correctly during owner registration

### "No service groups found"
- Make sure the company code is correct
- Verify service groups were created during owner registration

### Frontend not connecting to backend
- Check backend is running on port 5000
- Check frontend proxy settings in `vite.config.ts`
- Check browser console for CORS errors

## Next Steps

1. **Collect Training Data**: Submit more issues to build up training samples
2. **Train ML Model**: After 200+ samples, the system will automatically train
3. **Monitor Performance**: Check the Training Data page to see classification accuracy
4. **Set up Email**: Configure SMTP in `.env` to send resolution notifications

## Demo Credentials Summary

**Owner**:
- Email: `owner@techcorp.com`
- Password: `owner123`

**Employee**:
- Email: `jane@techcorp.com`
- Password: `employee123`

**Company Code**: (Generated during owner registration, save it!)

---

Enjoy testing the Customer Care Service Command Center! 🚀

