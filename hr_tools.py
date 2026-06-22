from langchain_core.tools import tool

# ---- Mock Database ----
EMPLOYEE_DB = {
    "E12345": {"name": "Ali Al-Zahrani", "department": "Engineering", "role": "ML Engineer"},
    "E67890": {"name": "Sara Ahmed", "department": "Marketing", "role": "Content Specialist"},
}

LEAVE_DB = {
    "E12345": {"remaining_leave_days": 12, "used_leave_days": 9},
    "E67890": {"remaining_leave_days": 5, "used_leave_days": 16},
}

POLICY_DB = {
    "remote work": "Employees may work remotely up to 3 days per week with manager approval.",
    "salary": "Salaries are reviewed annually every January based on performance.",
    "working hours": "Standard working hours are 9 AM to 5 PM, Sunday to Thursday.",
    "vacation": "Full-time employees are entitled to 21 paid vacation days per year.",
}


# ---- Tool 1: Employee details ----
@tool
def get_employee_details(employee_id: str) -> dict:
    """Retrieve an employee's details such as name, department, and role.
    Use this when the user asks who an employee is or about their job information.
    The employee_id looks like 'E12345'."""
    return EMPLOYEE_DB.get(
        employee_id, {"error": f"No employee found with id {employee_id}"}
    )


# ---- Tool 2: Leave balance ----
@tool
def check_leave_balance(employee_id: str) -> dict:
    """Return the remaining leave balance for an employee.
    Use this when the user asks about leave days, vacation balance, or days off remaining.
    The employee_id looks like 'E12345'."""
    return LEAVE_DB.get(
        employee_id, {"error": f"No leave record for id {employee_id}"}
    )


# ---- Tool 3: Generate interview questions ----
@tool
def generate_interview_questions(job_role: str) -> list:
    """Generate a list of interview questions for a given job role.
    Use this when the user asks to create or generate interview questions for any position."""
    bank = {
        "Data Scientist": [
            "Explain the bias-variance tradeoff.",
            "How do you handle missing data in a dataset?",
            "What is the difference between bagging and boosting?",
        ],
        "Software Engineer": [
            "What is OOP and what are its main principles?",
            "Explain the difference between REST and GraphQL.",
            "How would you optimize a slow database query?",
        ],
    }
    return bank.get(
        job_role,
        [
            f"Tell me about your experience as a {job_role}.",
            f"What are the key skills required for a {job_role}?",
            f"Describe a challenging project you handled as a {job_role}.",
        ],
    )


# ---- Tool 4: Company policy ----
@tool
def get_company_policy(topic: str) -> dict:
    """Return the company policy for a given topic such as 'remote work', 'salary',
    'working hours', or 'vacation'.
    Use this when the user asks about company rules, policies, or guidelines."""
    key = topic.lower().strip()
    for name, text in POLICY_DB.items():
        if name in key or key in name:
            return {"topic": name, "policy": text}
    return {"error": f"No policy found for '{topic}'"}


# ---- Quick test ----
if __name__ == "__main__":
    print(get_employee_details.invoke({"employee_id": "E12345"}))
    print(check_leave_balance.invoke({"employee_id": "E12345"}))
    print(generate_interview_questions.invoke({"job_role": "Software Engineer"}))
    print(get_company_policy.invoke({"topic": "remote"}))
