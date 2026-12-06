import requests
import streamlit as st


st.set_page_config(page_title="Student Manager", layout="wide")
st.title("Student Manager")
st.caption("Create, view, update, and delete students through the FastAPI service.")


with st.sidebar:
    st.header("API connection")
    api_base_url = st.text_input("FastAPI base URL", "http://127.0.0.1:8000").rstrip("/")
    if st.button("Check API"):
        health = None
        try:
            health = requests.get(f"{api_base_url}/", timeout=10)
            health.raise_for_status()
        except requests.RequestException as exc:
            st.error(f"Could not reach the API: {exc}")
        if health is not None:
            st.success("FastAPI is reachable.")


def api_request(method: str, path: str, **kwargs):
    try:
        response = requests.request(
            method,
            f"{api_base_url}{path}",
            timeout=10,
            **kwargs,
        )
    except requests.RequestException as exc:
        st.error(f"Could not reach the API: {exc}")
        return None

    if not response.ok:
        try:
            error = response.json()
        except requests.exceptions.JSONDecodeError:
            error = response.text
        st.error(f"API error ({response.status_code}): {error}")
        return None

    try:
        return response.json()
    except requests.exceptions.JSONDecodeError:
        st.error("The API returned a successful response that was not valid JSON.")
        return None


students = api_request("GET", "/student")
if students is not None and not isinstance(students, list):
    st.error("The GET /student endpoint did not return a list.")
    students = None

create_tab, view_tab, update_tab, delete_tab = st.tabs(
    ["Create", "View", "Update", "Delete"]
)

with create_tab:
    st.subheader("Add a student")
    with st.form("create_student_form"):
        name = st.text_input("Full name")
        age = st.number_input("Age", min_value=0, max_value=100, value=23, step=1)
        email = st.text_input("Email")
        course = st.text_input("Course (optional)")
        create_submitted = st.form_submit_button("Create student")

    if create_submitted:
        payload = {
            "name": name,
            "age": age,
            "email": email,
            "course": course or None,
        }
        result = api_request("POST", "/student", json=payload)
        if result is not None:
            st.success(result.get("message", "Student created."))
            st.rerun()

with view_tab:
    st.subheader("Students")
    if students is not None:
        if students:
            headers = st.columns([0.6, 2, 0.6, 2, 2])
            for column, label in zip(headers, ["ID", "Name", "Age", "Email", "Course"]):
                column.markdown(f"**{label}**")
            for student in students:
                row = st.columns([0.6, 2, 0.6, 2, 2])
                values = [
                    student.get("id", ""),
                    student.get("name", ""),
                    student.get("age", ""),
                    student.get("email", ""),
                    student.get("course") or "-",
                ]
                for column, value in zip(row, values):
                    column.write(value if value is not None else "-")
            selected_view_id = st.selectbox(
                "View one student",
                [student["id"] for student in students],
                format_func=lambda student_id: (
                    f"{student_id} - "
                    f"{next(student['name'] for student in students if student['id'] == student_id)}"
                ),
                key="view_student_id",
            )
            if st.button("Load student", key="load_student"):
                result = api_request("GET", f"/student/{selected_view_id}")
                if result is not None:
                    st.json(result)
        else:
            st.info("No students found.")

with update_tab:
    st.subheader("Update a student (PUT)")
    if students:
        student_by_id = {student["id"]: student for student in students}
        selected_id = st.selectbox(
            "Choose a student",
            list(student_by_id),
            format_func=lambda student_id: (
                f"{student_id} - {student_by_id[student_id].get('name', '')}"
            ),
            key="put_student_id",
        )
        selected_student = student_by_id[selected_id]
        with st.form(f"update_student_{selected_id}"):
            updated_name = st.text_input(
                "Full name",
                value=selected_student.get("name", ""),
                key=f"update_name_{selected_id}",
            )
            updated_age = st.number_input(
                "Age",
                min_value=1,
                max_value=100,
                value=max(1, min(100, int(selected_student.get("age", 23)))),
                step=1,
                key=f"update_age_{selected_id}",
            )
            updated_email = st.text_input(
                "Email",
                value=selected_student.get("email", ""),
                key=f"update_email_{selected_id}",
            )
            updated_course = st.text_input(
                "Course (optional)",
                value=selected_student.get("course") or "",
                key=f"update_course_{selected_id}",
            )
            update_submitted = st.form_submit_button("Save all fields")

        if update_submitted:
            payload = {
                "name": updated_name,
                "age": updated_age,
                "email": updated_email,
                "course": updated_course or None,
            }
            result = api_request(
                "PUT",
                f"/updatestudent/{selected_id}",
                json=payload,
            )
            if result is not None:
                st.success(result.get("message", "Student updated."))
                st.rerun()

        st.divider()
        st.subheader("Change email only (PATCH)")
        with st.form(f"patch_email_{selected_id}"):
            patched_email = st.text_input(
                "New email",
                value=selected_student.get("email", ""),
                key=f"patch_email_value_{selected_id}",
            )
            patch_submitted = st.form_submit_button("Update email")

        if patch_submitted:
            result = api_request(
                "PATCH",
                f"/updateStudentEmail/{selected_id}",
                json={"email": patched_email},
            )
            if result is not None:
                st.success(result.get("message", "Email updated."))
                st.rerun()
    elif students is not None:
        st.info("Add a student before trying to update one.")

with delete_tab:
    st.subheader("Delete a student")
    if students:
        student_by_id = {student["id"]: student for student in students}
        delete_id = st.selectbox(
            "Choose a student to delete",
            list(student_by_id),
            format_func=lambda student_id: (
                f"{student_id} - {student_by_id[student_id].get('name', '')}"
            ),
            key="delete_student_id",
        )
        confirmed = st.checkbox(
            f"Confirm permanent deletion of {student_by_id[delete_id].get('name', 'this student')}"
        )
        if st.button("Delete student", disabled=not confirmed):
            result = api_request("DELETE", f"/student/{delete_id}")
            if result is not None:
                st.success(result.get("message", "Student deleted."))
                st.rerun()
    elif students is not None:
        st.info("There are no students to delete.")
