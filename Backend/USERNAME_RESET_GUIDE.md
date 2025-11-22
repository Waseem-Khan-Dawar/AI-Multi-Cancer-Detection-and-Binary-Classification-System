# Username Reset Guide - OncoXpert

## 🎯 **Working Endpoint**

Your custom username reset endpoint is working correctly at:

```
POST http://127.0.0.1:8000/users/reset_username/
```

## ✅ **Supported Request Formats**

### **1. JSON Format (Recommended)**

```bash
curl -X POST http://127.0.0.1:8000/users/reset_username/ \
  -H "Content-Type: application/json" \
  -d '{"email": "ahmadowais1823@gmail.com"}'
```

### **2. Form Data Format**

```bash
curl -X POST http://127.0.0.1:8000/users/reset_username/ \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "email=ahmadowais1823@gmail.com"
```

## 📱 **Frontend Implementation**

### **JavaScript/Fetch API**

```javascript
// Method 1: JSON (Recommended)
async function resetUsername(email) {
  try {
    const response = await fetch(
      "http://127.0.0.1:8000/users/reset_username/",
      {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          email: email,
        }),
      }
    );

    const data = await response.json();

    if (response.ok) {
      console.log("Success:", data.detail);
      // Show success message to user
    } else {
      console.error("Error:", data);
      // Show error message to user
    }
  } catch (error) {
    console.error("Network error:", error);
  }
}

// Method 2: Form Data
async function resetUsernameForm(email) {
  try {
    const formData = new FormData();
    formData.append("email", email);

    const response = await fetch(
      "http://127.0.0.1:8000/users/reset_username/",
      {
        method: "POST",
        body: formData,
      }
    );

    const data = await response.json();

    if (response.ok) {
      console.log("Success:", data.detail);
    } else {
      console.error("Error:", data);
    }
  } catch (error) {
    console.error("Network error:", error);
  }
}
```

### **Axios**

```javascript
import axios from "axios";

// Method 1: JSON
const resetUsername = async (email) => {
  try {
    const response = await axios.post(
      "http://127.0.0.1:8000/users/reset_username/",
      {
        email: email,
      }
    );
    console.log("Success:", response.data.detail);
  } catch (error) {
    console.error("Error:", error.response?.data || error.message);
  }
};

// Method 2: Form Data
const resetUsernameForm = async (email) => {
  try {
    const formData = new FormData();
    formData.append("email", email);

    const response = await axios.post(
      "http://127.0.0.1:8000/users/reset_username/",
      formData
    );
    console.log("Success:", response.data.detail);
  } catch (error) {
    console.error("Error:", error.response?.data || error.message);
  }
};
```

## 🚫 **Common Issues & Solutions**

### **Issue 1: "Bad request syntax ('{')"**

**Cause:** Malformed JSON or incorrect Content-Type header
**Solution:**

- Ensure proper JSON formatting
- Set correct Content-Type header
- Use the working endpoint: `/users/reset_username/`

### **Issue 2: "Page not found (404)"**

**Cause:** Wrong endpoint URL
**Solution:**

- Use: `http://127.0.0.1:8000/users/reset_username/`
- NOT: `http://127.0.0.1:8000/auth/reset_username/`

### **Issue 3: "Email field is required"**

**Cause:** Email not being sent correctly
**Solution:**

- Check request body format
- Ensure email field is named "email"
- Verify Content-Type header

## 🔧 **Testing Your Implementation**

### **1. Test with curl (Command Line)**

```bash
# Test JSON format
curl -X POST http://127.0.0.1:8000/users/reset_username/ \
  -H "Content-Type: application/json" \
  -d '{"email": "ahmadowais1823@gmail.com"}'

# Test form data format
curl -X POST http://127.0.0.1:8000/users/reset_username/ \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "email=ahmadowais1823@gmail.com"
```

### **2. Test with Browser Developer Tools**

```javascript
// Paste this in browser console
fetch("http://127.0.0.1:8000/users/reset_username/", {
  method: "POST",
  headers: {
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    email: "ahmadowais1823@gmail.com",
  }),
})
  .then((response) => response.json())
  .then((data) => console.log(data))
  .catch((error) => console.error("Error:", error));
```

## 📋 **Expected Responses**

### **Success Response (200 OK)**

```json
{
  "detail": "Username reset email has been sent."
}
```

### **Error Responses**

**400 Bad Request - Missing Email:**

```json
{
  "detail": "Email field is required.",
  "help": "Send either JSON: {\"email\": \"user@example.com\"} or form data: email=user@example.com"
}
```

**400 Bad Request - Invalid JSON:**

```json
{
  "detail": "Invalid JSON format. Please check your request body."
}
```

**400 Bad Request - User Not Found:**

```json
{
  "email": ["User with this email address does not exist."]
}
```

## 🎨 **Frontend Form Example**

```html
<form id="usernameResetForm">
  <input
    type="email"
    id="email"
    name="email"
    required
    placeholder="Enter your email"
  />
  <button type="submit">Reset Username</button>
</form>

<script>
  document
    .getElementById("usernameResetForm")
    .addEventListener("submit", async (e) => {
      e.preventDefault();

      const email = document.getElementById("email").value;

      try {
        const response = await fetch(
          "http://127.0.0.1:8000/users/reset_username/",
          {
            method: "POST",
            headers: {
              "Content-Type": "application/json",
            },
            body: JSON.stringify({ email }),
          }
        );

        const data = await response.json();

        if (response.ok) {
          alert("Username reset email has been sent!");
        } else {
          alert(
            "Error: " + (data.detail || data.email?.[0] || "Unknown error")
          );
        }
      } catch (error) {
        alert("Network error: " + error.message);
      }
    });
</script>
```

## 🔍 **Debugging Tips**

1. **Check Network Tab:** Use browser developer tools to see the actual request being sent
2. **Verify Headers:** Ensure Content-Type is set correctly
3. **Check Request Body:** Make sure the email is being sent in the correct format
4. **Test with curl:** Use curl to verify the endpoint works
5. **Check Console Logs:** Look for any JavaScript errors

## 🚀 **Next Steps**

1. Update your frontend to use the correct endpoint: `/users/reset_username/`
2. Ensure proper JSON formatting in your request
3. Test with the provided examples
4. Implement proper error handling for user feedback

The endpoint is working correctly - the issue is likely in how your frontend is sending the request!
