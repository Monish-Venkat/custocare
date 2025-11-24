import streamlit as st
import requests

API_URL = "http://localhost:5000"

def login():
    st.title("Login")
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")
    if st.button("Login"):
        response = requests.post(f"{API_URL}/login", json={"username": username, "password": password})
        if response.ok:
            user_data = response.json()
            st.session_state['user'] = user_data
            st.success("Logged in!")
        else:
            st.error("Invalid credentials")

def register_owner():
    st.title("Owner Registration")
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")
    company_name = st.text_input("Company Name")
    groups = st.text_input("Service Groups (comma separated)").split(",")
    if st.button("Register"):
        data = {
            "username": username,
            "password": password,
            "company_name": company_name,
            "groups": [g.strip() for g in groups]
        }
        response = requests.post(f"{API_URL}/register_owner", json=data)
        if response.ok:
            st.success("Owner registered!")

def register_employee():
    st.title("Employee Registration")
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")
    company_name = st.text_input("Company Name")
    if st.button("Register"):
        data = {
            "username": username,
            "password": password,
            "company_name": company_name
        }
        response = requests.post(f"{API_URL}/register_employee", json=data)
        if response.ok:
            st.success("Employee registered!")

def classify_and_raise_issue(user):
    st.title("Raise Issue")
    issue_text = st.text_area("Describe your issue")
    if st.button("Submit Issue"):
        data = {
            "issue_text": issue_text,
            "company_name": user['company_name']
        }
        response = requests.post(f"{API_URL}/classify_issue", json=data)
        if response.ok:
            classification = response.json().get('classification')
            st.success(f"Issue classified to group: {classification}")

def view_issues(user):
    st.title("View Issues by Group")
    group = st.selectbox("Select your service group", options=user.get('groups', []))
    if st.button("Show Issues"):
        response = requests.get(f"{API_URL}/issues/{group}")
        if response.ok:
            issues = response.json()
            for i, issue in enumerate(issues):
                st.write(f"{i+1}. {issue}")

if "user" not in st.session_state:
    menu = st.sidebar.selectbox("Menu", ["Login", "Register Owner", "Register Employee"])
    if menu == "Login":
        login()
    elif menu == "Register Owner":
        register_owner()
    else:
        register_employee()
else:
    user = st.session_state['user']
    st.sidebar.write(f"Welcome, {user['username']} ({user['role']})")
    if user['role'] == "owner":
        # Owner can view issues for all groups in the company
        user['groups'] = companies[user['company_name']]['groups'] if user['company_name'] in companies else []
    else:
        # Employee restricted to their group, here assumed first group of the company
        user['groups'] = companies[user['company_name']]['groups'] if user['company_name'] in companies else []
    action = st.sidebar.selectbox("Actions", ["Raise Issue", "View Issues"])
    if action == "Raise Issue":
        classify_and_raise_issue(user)
    else:
        view_issues(user)
